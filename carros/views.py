from django.db.models import ProtectedError
from rest_framework import viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Aluguel, Carro, Cliente, Filial
from .serializers import (
    AluguelSerializer,
    CarroSerializer,
    ClienteSerializer,
    FilialSerializer,
)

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

class FilialViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de filiais."""

    queryset = Filial.objects.all()
    serializer_class = FilialSerializer

class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de clientes."""

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer

class AluguelViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD para gerenciamento de aluguéis."""

    queryset = Aluguel.objects.all()
    serializer_class = AluguelSerializer

class CarroViewSet(viewsets.ModelViewSet):
    """ViewSet base para operações CRUD de veículos."""
    queryset = Carro.objects.all().order_by("-criado_em")
    serializer_class = CarroSerializer
#Filtra os carros com base na categoria e disponibilidade
    def get_queryset(self)
        "Retorna os carros filtrando opicionalmente por ?filial=, ?categoria= e ?disponivel="
        queryset = super().get_queryset()
        filial_id = self.request.query_params.get("filial")
        categoria = self.request.query_params.get("categoria")
        disponivel = self.request.query_params.get("disponivel")

        if filial_id:
            queryset = queryset.filter(filial_id=filial_id)
        if categoria:
            queryset = queryset.filter(categoria=categoria)
        if disponivel is not None:
            if disponivel.lower() == "true":
                queryset = queryset.filter(disponivel=True)
            elif disponivel.lower() == "false":
                queryset = queryset.filter(disponivel=False)
        return queryset
#Ação para alugar um carro   
    @action(detail=True, methods=["post"])
    def alugar(self, request, pk=None):
        carro = self.get_object()
#Verifica se o carro está disponível para aluguel
        if not carro.disponivel:
            return Response(
                {"erro": "Este carro já está alugado."},
                status=status.HTTP_409_CONFLICT,
            )
        carro.disponivel = False
        carro.save()
        return Response(
            {"mensagem": "Carro alugado com sucesso."},
            status=status.HTTP_200_OK,
        )
#Ação para devolver um carro
@action(detail=True, methods=["post"])
def devolver(self, request, pk=None):
    carro = self.get_object()
    #Verifica se o carro já está disponível
    if carro.disponivel:
        return Response(
            {"erro": "Este carro já está disponível."},
                status=status.HTTP_409_CONFLICT,
        )
    carro.disponivel = True
    carro.save()
    return Response(
        {"mensagem": "Carro devolvido com sucesso."},
        status=status.HTTP_200_OK,
    )
#Resumo da frota de carros
@api_view(["GET"])
def resumo(request):
    total = Carro.objects.count()
    disponiveis = Carro.objects.filter(disponivel=True).count()
    alugados = Carro.objects.filter(disponivel=False).count()
    return Response({
        "total": total,
        "disponiveis": disponiveis,
        "alugados": alugados,
    })
 