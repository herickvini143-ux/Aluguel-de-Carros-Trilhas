from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Aluguel, Carro, Cliente, Filial


class RelacionamentosAPITests(APITestCase):
    """Filtro por filial, chave estrangeira invalida e protecao no DELETE."""

    def setUp(self):
        self.filial = Filial.objects.create(
            nome="Filial Centro",
            cidade="Sao Paulo",
            endereco="Rua A, 100",
            telefone="11999990000",
        )
        self.outra_filial = Filial.objects.create(
            nome="Filial Sul",
            cidade="Curitiba",
            endereco="Rua B, 200",
            telefone="41999990000",
        )
        self.cliente = Cliente.objects.create(
            nome="Maria Silva",
            cpf="12345678901",
            cnh="98765432100",
            telefone="11999990000",
        )
        self.carro = Carro.objects.create(
            modelo="Onix Plus",
            marca="Chevrolet",
            placa="ABC1D23",
            ano=2024,
            valor_diaria="125.00",
            categoria="economico",
            disponivel=True,
            filial=self.filial,
        )
        self.carro_outra_filial = Carro.objects.create(
            modelo="Corolla",
            marca="Toyota",
            placa="DEF4G56",
            ano=2025,
            valor_diaria="210.00",
            categoria="sedan",
            disponivel=True,
            filial=self.outra_filial,
        )
        self.aluguel = Aluguel.objects.create(
            carro=self.carro,
            cliente=self.cliente,
            data_retirada=timezone.now(),
            data_prevista_devolucao=timezone.now() + timedelta(days=3),
            valor_total="375.00",
            status="ativo",
        )

    def test_get_filtrar_carros_por_filial_200(self):
        response = self.client.get(f"/api/carros/?filial={self.filial.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["placa"], "ABC1D23")

    def test_post_carro_filial_inexistente_400(self):
        payload = {
            "modelo": "Compass",
            "marca": "Jeep",
            "placa": "XYZ9K88",
            "ano": 2025,
            "valor_diaria": "260.00",
            "categoria": "suv",
            "disponivel": True,
            "filial": 99999,
        }
        response = self.client.post("/api/carros/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("filial", response.data)

    def test_delete_filial_com_carros_409(self):
        response = self.client.delete(f"/api/filiais/{self.filial.id}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", response.data)

    def test_delete_cliente_com_aluguel_409(self):
        response = self.client.delete(f"/api/clientes/{self.cliente.id}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_delete_carro_com_aluguel_409(self):
        response = self.client.delete(f"/api/carros/{self.carro.id}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_delete_aluguel_204(self):
        response = self.client.delete(f"/api/alugueis/{self.aluguel.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)