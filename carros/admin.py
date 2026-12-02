from django.contrib import admin
from .models import Carro


@admin.register(Carro)
class CarroAdmin(admin.ModelAdmin):
    # Colunas exibidas na tabela de listagem de carros no painel administrativo
    list_display = (
        "modelo",
        "marca",
        "placa",
        "ano",
        "categoria",
        "valor_diaria",
        "disponivel",
        "criado_em",
    )
    # Filtros laterais rápidos para consulta da frota
    list_filter = ("categoria", "disponivel", "marca")
    # Campos habilitados na barra de pesquisa do admin
    search_fields = ("modelo", "marca", "placa")