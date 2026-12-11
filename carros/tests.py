from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Carro, Filial


class CarroAPITests(APITestCase):
    """Suíte de testes automatizados para a API de Aluguel de Carros (Grupo 21)."""

    def setUp(self):
        self.filial = Filial.objects.create(
            nome="Filial Central",
            cidade="São Paulo",
            endereco="Av. Paulista, 1000",
            telefone="(11) 1234-5678",
        )
        self.carro_disponivel = Carro.objects.create(
            modelo="Onix Plus",
            marca="Chevrolet",
            placa="ABC1D23",
            ano=2024,
            valor_diaria="125.00",
            categoria="economico",
            disponivel=True,
            filial=self.filial,
        )
        self.carro_alugado = Carro.objects.create(
            modelo="Corolla",
            marca="Toyota",
            placa="DEF4G56",
            ano=2025,
            valor_diaria="210.00",
            categoria="sedan",
            disponivel=False,
            filial=self.filial,
        )
        self.url_lista = "/api/carros/"
        self.url_resumo = "/api/carros/resumo/"

    def test_post_criar_carro_sucesso_201(self):
        payload = {
            "modelo": "Compass",
            "marca": "Jeep",
            "placa": "XYZ9K88",
            "ano": 2025,
            "valor_diaria": "260.00",
            "categoria": "suv",
            "disponivel": True,
            "filial": self.filial.id,
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["placa"], "XYZ9K88")

    def test_get_listar_e_filtrar_carros_200(self):
        # Listagem geral
        res_all = self.client.get(self.url_lista)
        self.assertEqual(res_all.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_all.data), 2)

        # Filtro por categoria e disponibilidade
        res_filtro = self.client.get(
            f"{self.url_lista}?categoria=economico&disponivel=true"
        )
        self.assertEqual(res_filtro.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_filtro.data), 1)
        self.assertEqual(res_filtro.data[0]["placa"], "ABC1D23")

    def test_get_resumo_frota_200(self):
        response = self.client.get(self.url_resumo)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {"total": 2, "disponiveis": 1, "alugados": 1},
        )

    def test_put_atualizar_carro_completo_200(self):
        url_detalhe = f"{self.url_lista}{self.carro_disponivel.id}/"
        payload = {
            "modelo": "Onix Plus Premier",
            "marca": "Chevrolet",
            "placa": "ABC1D23",
            "ano": 2025,
            "valor_diaria": "145.00",
            "categoria": "sedan",
            "disponivel": True,
            "filial": self.filial.id,
        }
        response = self.client.put(url_detalhe, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["modelo"], "Onix Plus Premier")

    def test_patch_atualizar_carro_parcial_200(self):
        url_detalhe = f"{self.url_lista}{self.carro_disponivel.id}/"
        response = self.client.patch(
            url_detalhe, {"valor_diaria": "139.90"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["valor_diaria"], "139.90")

    def test_post_alugar_e_devolver_sucesso_200(self):
        url_alugar = f"{self.url_lista}{self.carro_disponivel.id}/alugar/"
        url_devolver = f"{self.url_lista}{self.carro_disponivel.id}/devolver/"

        res_alugar = self.client.post(url_alugar)
        self.assertEqual(res_alugar.status_code, status.HTTP_200_OK)
        self.assertEqual(res_alugar.data["mensagem"], "Carro alugado com sucesso.")

        res_devolver = self.client.post(url_devolver)
        self.assertEqual(res_devolver.status_code, status.HTTP_200_OK)
        self.assertEqual(res_devolver.data["mensagem"], "Carro devolvido com sucesso.")

    def test_delete_remover_carro_204(self):
        url_detalhe = f"{self.url_lista}{self.carro_disponivel.id}/"
        response = self.client.delete(url_detalhe)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_erro_400_ano_invalido_e_placa_repetida(self):
        # Ano inválido (< 1900)
        res_ano = self.client.post(
            self.url_lista,
            {
                "modelo": "Fusca",
                "marca": "Volkswagen",
                "placa": "OLD1985",
                "ano": 1985,
                "valor_diaria": "80.00",
                "categoria": "economico",
                "filial": self.filial.id,
            },
            format="json",
        )
        self.assertEqual(res_ano.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("ano", res_ano.data)

        # Placa repetida
        res_placa = self.client.post(
            self.url_lista,
            {
                "modelo": "Onix",
                "marca": "Chevrolet",
                "placa": "ABC1D23",
                "ano": 2024,
                "valor_diaria": "120.00",
                "categoria": "economico",
                "filial": self.filial.id,
            },
            format="json",
        )
        self.assertEqual(res_placa.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("placa", res_placa.data)

    def test_erro_404_id_inexistente(self):
        response = self.client.get(f"{self.url_lista}99999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_erro_405_metodo_nao_permitido(self):
        url_alugar = f"{self.url_lista}{self.carro_disponivel.id}/alugar/"
        response = self.client.get(url_alugar)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_erro_409_conflito_alugar_ou_devolver(self):
        # Tentar alugar carro já alugado
        url_alugar = f"{self.url_lista}{self.carro_alugado.id}/alugar/"
        res_alugar = self.client.post(url_alugar)
        self.assertEqual(res_alugar.status_code, status.HTTP_409_CONFLICT)

        # Tentar devolver carro já disponível
        url_devolver = f"{self.url_lista}{self.carro_disponivel.id}/devolver/"
        res_devolver = self.client.post(url_devolver)
        self.assertEqual(res_devolver.status_code, status.HTTP_409_CONFLICT)
