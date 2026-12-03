"""Rotas da API de veículos usando DefaultRouter do DRF."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CarroViewSet, resumo

router = DefaultRouter()
router.register(r"carros", CarroViewSet, basename="carro")

urlpatterns = [
    path("carros/resumo/", resumo),
    path("", include(router.urls)),
]