from rest_framework import viewsets
from .models import Carro
from .serializers import CarroSerializer


class CarroViewSet(viewsets.ModelViewSet):
    """ViewSet base para operações CRUD de veículos."""
    queryset = Carro.objects.all().order_by("-criado_em")
    serializer_class = CarroSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        categoria = self.request.query_params.get("categoria")
        disponivel = self.request.query_params.get("disponivel")

        if categoria:
            queryset = queryset.filter(categoria=categoria)
        if disponivel is not None:
            if disponivel.lower() == "true":
                queryset = queryset.filter(disponivel=True)
            elif disponivel.lower() == "false":
                queryset = queryset.filter(disponivel=False)
        return queryset