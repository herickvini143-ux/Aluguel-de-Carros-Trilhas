from django.contrib import admin
from .models import Aluguel, Carro, Cliente, Filial


@admin.register(Filial)
class FilialAdmin(admin.ModelAdmin):
    list_display = ("nome", "cidade", "telefone", "endereco")
    list_filter = ("cidade",)
    search_fields = ("nome", "cidade", "endereco")


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "cpf", "cnh", "telefone")
    list_filter = ("nome",)
    search_fields = ("nome", "cpf", "cnh")


@admin.register(Carro)
class CarroAdmin(admin.ModelAdmin):
    # Colunas exibidas na tabela de listagem de carros no painel administrativo
    list_display = (
        "modelo",
        "marca",
        "placa",
        "ano",
        "categoria",
        "filial",
        "valor_diaria",
        "disponivel",
        "criado_em",
    )
    # Filtros laterais rápidos para consulta da frota
    list_filter = ("categoria", "disponivel", "marca", "filial")
    # Campos habilitados na barra de pesquisa do admin
    search_fields = ("modelo", "marca", "placa", "filial__nome")


@admin.register(Aluguel)
class AluguelAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "carro",
        "cliente",
        "data_retirada",
        "data_prevista_devolucao",
        "data_devolucao",
        "valor_total",
        "status",
    )
    list_filter = ("status", "data_retirada")
    search_fields = ("carro__placa", "carro__modelo", "cliente__nome", "cliente__cpf")