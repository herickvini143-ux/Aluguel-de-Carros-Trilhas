from django.db.models import ProtectedError
from django.http import Http404
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from .models import Aluguel, Carro, Cliente, Filial
from .serializers import (
    AluguelSerializer,
    CarroSerializer,
    ClienteSerializer,
    FilialSerializer,
)


class NotFoundMessageMixin:
    """Retorna mensagem 404 em português quando o registro não é encontrado."""

    mensagem_nao_encontrado = "Registro não encontrado."

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise NotFound(self.mensagem_nao_encontrado)


class ProtectedDestroyMixin:
    """Converte ProtectedError em HTTP 409 Conflict ao tentar excluir registro em uso."""

    mensagem_conflito = (
        "Não é possível excluir este registro porque ele está vinculado a outros dados."
    )

    def destroy(self, request, *args, **kwargs):
        """Intercepta bloqueio por PROTECT na exclusão e retorna HTTP 409 Conflict."""
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": self.mensagem_conflito},
                status=status.HTTP_409_CONFLICT,
            )


class FilialViewSet(NotFoundMessageMixin, ProtectedDestroyMixin, viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de filiais."""

    queryset = Filial.objects.all().order_by("id")
    serializer_class = FilialSerializer
    mensagem_nao_encontrado = "Filial não encontrada."


class ClienteViewSet(NotFoundMessageMixin, ProtectedDestroyMixin, viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de clientes."""

    queryset = Cliente.objects.all().order_by("id")
    serializer_class = ClienteSerializer
    mensagem_nao_encontrado = "Cliente não encontrado."


class AluguelViewSet(NotFoundMessageMixin, viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de aluguéis."""

    queryset = Aluguel.objects.all().order_by("id")
    serializer_class = AluguelSerializer
    mensagem_nao_encontrado = "Aluguel não encontrado."


class CarroViewSet(NotFoundMessageMixin, ProtectedDestroyMixin, viewsets.ModelViewSet):
    """ViewSet base para operações CRUD de veículos."""

    queryset = Carro.objects.all().order_by("-criado_em")
    serializer_class = CarroSerializer
    mensagem_nao_encontrado = "Carro não encontrado."

    def get_queryset(self):
        """Retorna os carros filtrando opcionalmente por ?filial=, ?categoria= e ?disponivel= apenas na listagem."""
        queryset = super().get_queryset()
        if self.action != "list":
            return queryset

        filial_id = self.request.query_params.get("filial")
        categoria = self.request.query_params.get("categoria")
        disponivel = self.request.query_params.get("disponivel")

        if filial_id is not None:
            if not filial_id.isdigit():
                raise ValidationError(
                    {"filial": "O parâmetro 'filial' deve ser um ID numérico inteiro."}
                )
            queryset = queryset.filter(filial_id=int(filial_id))

        if categoria is not None:
            categorias_validas = [
                valor for valor, _ in Carro._meta.get_field("categoria").choices
            ]
            if categoria not in categorias_validas:
                opcoes = ", ".join(categorias_validas)
                raise ValidationError(
                    {"categoria": f"Categoria inválida. Opções aceitas: {opcoes}."}
                )
            queryset = queryset.filter(categoria=categoria)

        if disponivel is not None:
            valor_disponivel = disponivel.strip().lower()
            if valor_disponivel == "true":
                queryset = queryset.filter(disponivel=True)
            elif valor_disponivel == "false":
                queryset = queryset.filter(disponivel=False)
            else:
                raise ValidationError(
                    {
                        "disponivel": (
                            "Valor inválido para 'disponivel'. Use 'true' ou 'false'."
                        )
                    }
                )

        return queryset

    @action(detail=True, methods=["post"])
    def alugar(self, request, pk=None):
        """Marca o carro como indisponível, retornando 409 se já estiver alugado."""
        carro = self.get_object()
        if not carro.disponivel:
            return Response(
                {"erro": "Este carro já está alugado."},
                status=status.HTTP_409_CONFLICT,
            )
        carro.disponivel = False
        carro.save(update_fields=["disponivel"])
        return Response(
            {
                "mensagem": "Carro alugado com sucesso.",
                "carro": self.get_serializer(carro).data,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def devolver(self, request, pk=None):
        """Marca o carro como disponível, retornando 409 se já estiver disponível."""
        carro = self.get_object()
        if carro.disponivel:
            return Response(
                {"erro": "Este carro já está disponível."},
                status=status.HTTP_409_CONFLICT,
            )
        carro.disponivel = True
        carro.save(update_fields=["disponivel"])
        return Response(
            {
                "mensagem": "Carro devolvido com sucesso.",
                "carro": self.get_serializer(carro).data,
            },
            status=status.HTTP_200_OK,
        )


@api_view(["GET"])
def resumo(request):
    """Retorna o resumo quantitativo da frota de carros."""
    total = Carro.objects.count()
    disponiveis = Carro.objects.filter(disponivel=True).count()
    alugados = Carro.objects.filter(disponivel=False).count()
    return Response(
        {
            "total": total,
            "disponiveis": disponiveis,
            "alugados": alugados,
        }
    )