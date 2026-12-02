from rest_framework import serializers
from .models import Carro

class CarroSerializer(serializers.ModelSerializer):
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