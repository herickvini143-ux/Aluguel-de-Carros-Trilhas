from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from .models import Carro
from .serializers import CarroSerializer


class CarroViewSet(viewsets.ModelViewSet):
    """ViewSet base para operações CRUD de veículos."""
    queryset = Carro.objects.all().order_by("-criado_em")
    serializer_class = CarroSerializer