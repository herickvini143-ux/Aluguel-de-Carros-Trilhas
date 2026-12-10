"""Rotas da API de veículos usando DefaultRouter do DRF."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AluguelViewSet,
    CarroViewSet,
    ClienteViewSet,
    FilialViewSet,
    resumo,
)

router = DefaultRouter()
router.register(r"filiais", FilialViewSet, basename="filial")
router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"alugueis", AluguelViewSet, basename="aluguel")
router.register(r"carros", CarroViewSet, basename="carro")

urlpatterns = [
    path("carros/resumo/", resumo),
    path("", include(router.urls)),
]