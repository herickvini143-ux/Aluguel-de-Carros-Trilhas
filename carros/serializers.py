import re
from datetime import date
from rest_framework import serializers
from .models import Carro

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
        if value < 1900 or value > ano_maximo:
            raise serializers.ValidationError(
                f"O ano do veículo deve estar entre 1990 e {ano_maximo}."
            )
        return value

    def validate_placa(self, value):
        """Normaliza e valida a placa nos padrões antigo (ABC1234) ou Mercosul (ABC1D23)."""
        placa_formatada = value.strip().upper().replace("-", "")
        padrao_placa = r"^[A-Z]{3}-[0-9][A-Z0-9][0-9]{2}$"
        if not re.match(padrao_placa, placa_formatada):
            raise serializers.ValidationError(
                "Placa inválida. Use o padrão antigo (ABC1234) ou Mercosul (ABC1D23)."
            )
        return placa_formatada