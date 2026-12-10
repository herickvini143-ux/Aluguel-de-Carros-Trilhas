import re
from datetime import date
from rest_framework import serializers
from .models import Aluguel, Carro, Cliente, Filial

class FilialSerializer(serializers.ModelSerializer):
    """Serializer do model Filial com campos explícitos."""

    class Meta:
        model = Filial
        fields = ["id", "nome", "cidade", "endereço", "telefone"]
        read_only_fields = ["id"]

class ClienteSerializer(serializers.ModelSerializer):
    """Serializer do model Cliente com validção e normalização de CPF e CNH."""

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

    def validate_cpf(self, value):
        """Normaliza e valida o CPF com 11 dígitos numéricos."""
        return self._validar_11_digitos(value, "CPF")

    def validate_cnh(self, value):
        """Normaliza e valida a CNH com 11 dígitos numéricos."""
        return self._validar_11_digitos(value, "CNH")

class AluguelSerializer(serializers.ModelSerializer):
   """Serializer do model Aluguel com validação de datas e valor total."""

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

    def validate(self, data):
        """Garante que a data prevista de devolução seja posterior à data de retirada."""
        data_retirada = attr.get(
            "data_retirada", getattr(self.instance, "data_retirada", None)
        )
        data_prevista = attr.get(
            "data_prevista_devolucao",
            getattr(self.instance, "data_prevista_devolucao", None),
        )
        if data_retirada and data_prevista and data_prevista <= data_retirada:
            raise serializers.ValidationError(
                {
                    "data_prevista_devolucao": (
                        "A data prevista de devolução deve ser posterior à data de retirada."
                    )
                }  
            )
        return attrs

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
            "disponivel",
            "criado_em",
        ]
        read_only_fields = ["id", "criado_em"]

    def validate_valor_diaria(self, value):
        """Garante que o valor da diária seja estritamente positivo."""
        if value <= 0:
            raise serializers.ValidationError(
                "O valor da diária deve ser maior que zero."
            )
        return value

    def validate_ano(self, value):
        """Valida se o ano do veículo está entre 1990 e o próximo ano."""
        ano_maximo = date.today().year + 1
        if value < 1990 or value > ano_maximo:
            raise serializers.ValidationError(
                f"O ano do veículo deve estar entre 1990 e {ano_maximo}."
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
        return placa_formatada