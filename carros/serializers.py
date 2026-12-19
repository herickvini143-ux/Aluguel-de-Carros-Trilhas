import re
from datetime import date
from django.utils import timezone
from rest_framework import serializers
from .models import Aluguel, Carro, Cliente, Filial


class FilialSerializer(serializers.ModelSerializer):
    """Serializer do model Filial com campos explícitos."""

    class Meta:
        model = Filial
        fields = ["id", "nome", "cidade", "endereco", "telefone"]
        read_only_fields = ["id"]


class ClienteSerializer(serializers.ModelSerializer):
    """Serializer do model Cliente com validação e normalização de CPF e CNH."""

    class Meta:
        model = Cliente
        fields = ["id", "nome", "cpf", "cnh", "telefone"]
        read_only_fields = ["id"]

    def _validar_11_digitos(self, valor, nome_campo):
        """Remove caracteres não numéricos e exige exatamente 11 dígitos."""
        digitos = re.sub(r"\D", "", valor or "")
        if len(digitos) != 11:
            raise serializers.ValidationError(
                f"{nome_campo} inválido. Informe exatamente 11 dígitos numéricos."
            )
        return digitos

    def _validar_unicidade(self, campo, valor, mensagem):
        """Garante unicidade após normalização, evitando erro 500 por IntegrityError."""
        qs = Cliente.objects.filter(**{campo: valor})
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(mensagem)

    def validate_cpf(self, value):
        """Normaliza e valida o CPF com 11 dígitos numéricos e unicidade."""
        cpf = self._validar_11_digitos(value, "CPF")
        self._validar_unicidade(
            "cpf", cpf, "Já existe um cliente cadastrado com este CPF."
        )
        return cpf

    def validate_cnh(self, value):
        """Normaliza e valida a CNH com 11 dígitos numéricos e unicidade."""
        cnh = self._validar_11_digitos(value, "CNH")
        self._validar_unicidade(
            "cnh", cnh, "Já existe um cliente cadastrado com esta CNH."
        )
        return cnh


class AluguelSerializer(serializers.ModelSerializer):
    """Serializer do model Aluguel com validação de datas e disponibilidade."""

    class Meta:
        model = Aluguel
        fields = [
            "id",
            "carro",
            "cliente",
            "data_retirada",
            "data_prevista_devolucao",
            "data_devolucao",
            "valor_total",
            "status",
        ]
        read_only_fields = ["id"]

    def validate_valor_total(self, value):
        """Exige valor total positivo para a locação."""
        if value <= 0:
            raise serializers.ValidationError(
                "O valor total deve ser maior que zero."
            )
        return value

    def validate(self, attrs):
        """Garante que a data prevista de devolução seja posterior à data de retirada."""
        data_retirada = attrs.get(
            "data_retirada", getattr(self.instance, "data_retirada", None)
        )
        data_prevista = attrs.get(
            "data_prevista_devolucao",
            getattr(self.instance, "data_prevista_devolucao", None),
        )
        carro = attrs.get(
            "carro",
            getattr(self.instance, "carro", None),
        )
        if data_retirada and data_prevista and data_prevista <= data_retirada:
            raise serializers.ValidationError(
                {
                    "data_prevista_devolucao": (
                        "A data prevista de devolução deve ser posterior à data de retirada."
                    )
                }
            )
        if self.instance is None and carro is not None and not carro.disponivel:
            raise serializers.ValidationError(
                {"carro": "Este carro não está disponível para aluguel no momento."}
            )
        return attrs

    def _sincronizar_disponibilidade(self, aluguel):
        carro = aluguel.carro
        if not carro:
            return

        status_str = (getattr(aluguel, "status", "") or "").strip().lower()
        encerrado = bool(getattr(aluguel, "data_devolucao", None)) or status_str in {
            "finalizado",
            "finalizada",
            "concluido",
            "concluído",
            "devolvido",
            "cancelado",
            "cancelada",
        }

        if encerrado:
            if not getattr(aluguel, "data_devolucao", None) and hasattr(aluguel, "data_devolucao"):
                aluguel.data_devolucao = timezone.now()
                aluguel.save(update_fields=["data_devolucao"])
            if carro.disponivel is not True:
                carro.disponivel = True
                carro.save(update_fields=["disponivel"])
        else:
            if carro.disponivel is not False:
                carro.disponivel = False
                carro.save(update_fields=["disponivel"])

    def create(self, validated_data):
        aluguel = super().create(validated_data)
        self._sincronizar_disponibilidade(aluguel)
        return aluguel

    def update(self, instance, validated_data):
        carro_anterior = instance.carro
        aluguel = super().update(instance, validated_data)
        carro_atual = aluguel.carro
        if carro_anterior and carro_atual and carro_anterior.pk != carro_atual.pk:
            carro_anterior.disponivel = True
            carro_anterior.save(update_fields=["disponivel"])
        self._sincronizar_disponibilidade(aluguel)
        return aluguel


class CarroSerializer(serializers.ModelSerializer):
    """Serializer principal do modelo Carro com validações de entrada."""

    class Meta:
        model = Carro
        fields = [
            "id",
            "modelo",
            "marca",
            "placa",
            "ano",
            "valor_diaria",
            "categoria",
            "filial",
            "disponivel",
            "criado_em",
        ]
        read_only_fields = ["id", "disponivel", "criado_em"]

    def validate_valor_diaria(self, value):
        """Garante que o valor da diária seja estritamente positivo."""
        if value <= 0:
            raise serializers.ValidationError(
                "O valor da diária deve ser maior que zero."
            )
        return value

    def validate_ano(self, value):
        """Valida se o ano do veículo está entre 2000 e o próximo ano."""
        ano_maximo = date.today().year + 1
        if value < 2000 or value > ano_maximo:
            raise serializers.ValidationError(
                f"O ano do veículo deve estar entre 2000 e {ano_maximo}."
            )
        return value

    def validate_placa(self, value):
        """Normaliza e valida a placa nos padrões antigo (ABC1234) ou Mercosul (ABC1D23)."""
        placa_formatada = value.strip().upper().replace("-", "")
        padrao_placa = r"^[A-Z]{3}[0-9][A-Z0-9][0-9]{2}$"
        if not re.match(padrao_placa, placa_formatada):
            raise serializers.ValidationError(
                "Placa inválida. Use o padrão antigo (ABC1234) ou Mercosul (ABC1D23)."
            )
        qs = Carro.objects.filter(placa=placa_formatada)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "Já existe um carro cadastrado com esta placa."
            )
        return placa_formatada