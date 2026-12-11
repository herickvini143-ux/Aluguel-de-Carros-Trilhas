from rest_framework import status
from rest_framework.test import APITestCase

from .models import Carro, Cliente, Filial


class FilialAPITests(APITestCase):
    """CRUD e validacoes da entidade Filial."""

    def setUp(self):
        self.url_lista = "/api/filiais/"
        self.filial = Filial.objects.create(
            nome="Filial Centro",
            cidade="Sao Paulo",
            endereco="Rua A, 100",
            telefone="11999990000",
        )

    def test_post_criar_filial_201(self):
        payload = {
            "nome": "Filial Norte",
            "cidade": "Sao Paulo",
            "endereco": "Rua B, 200",
            "telefone": "11988880000",
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["nome"], "Filial Norte")

    def test_get_listar_e_detalhar_filial_200(self):
        res_lista = self.client.get(self.url_lista)
        self.assertEqual(res_lista.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_lista.data), 1)
        res_detalhe = self.client.get(f"{self.url_lista}{self.filial.id}/")
        self.assertEqual(res_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(res_detalhe.data["cidade"], "Sao Paulo")

    def test_patch_atualizar_filial_200(self):
        response = self.client.patch(
            f"{self.url_lista}{self.filial.id}/",
            {"telefone": "11977770000"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["telefone"], "11977770000")

    def test_delete_filial_sem_carros_204(self):
        response = self.client.delete(f"{self.url_lista}{self.filial.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_post_filial_duplicada_400(self):
        payload = {
            "nome": "Filial Centro",
            "cidade": "Sao Paulo",
            "endereco": "Outra rua, 300",
            "telefone": "11966660000",
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ClienteAPITests(APITestCase):
    """CRUD e validacoes da entidade Cliente."""

    def setUp(self):
        self.url_lista = "/api/clientes/"
        self.cliente = Cliente.objects.create(
            nome="Maria Silva",
            cpf="12345678901",
            cnh="98765432100",
            telefone="11999990000",
        )
        self.payload = {
            "nome": "Joao Souza",
            "cpf": "10987654321",
            "cnh": "11223344556",
            "telefone": "11988880000",
        }

    def test_post_criar_cliente_201(self):
        response = self.client.post(self.url_lista, self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["cpf"], "10987654321")

    def test_post_cpf_invalido_400(self):
        payload = {**self.payload, "cpf": "123"}
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", response.data)

    def test_post_cnh_invalida_400(self):
        payload = {**self.payload, "cnh": "abc"}
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cnh", response.data)

    def test_post_cpf_duplicado_400(self):
        payload = {**self.payload, "cpf": "12345678901"}
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", response.data)


class AluguelAPITests(APITestCase):
    """CRUD e regras da entidade Aluguel."""

    def setUp(self):
        self.url_lista = "/api/alugueis/"
        self.filial = Filial.objects.create(
            nome="Filial Centro",
            cidade="Sao Paulo",
            endereco="Rua A, 100",
            telefone="11999990000",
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
        self.payload = {
            "carro": self.carro.id,
            "cliente": self.cliente.id,
            "data_retirada": "2026-12-10T10:00:00",
            "data_prevista_devolucao": "2026-12-15T10:00:00",
            "valor_total": "625.00",
            "status": "ativo",
        }

    def test_post_criar_aluguel_201_e_carro_indisponivel(self):
        response = self.client.post(self.url_lista, self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.carro.refresh_from_db()
        self.assertFalse(self.carro.disponivel)

    def test_post_aluguel_carro_indisponivel_400(self):
        self.carro.disponivel = False
        self.carro.save()
        response = self.client.post(self.url_lista, self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("carro", response.data)

    def test_post_aluguel_datas_invalidas_400(self):
        payload = {**self.payload, "data_prevista_devolucao": "2026-12-09T10:00:00"}
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_aluguel_valor_total_invalido_400(self):
        payload = {**self.payload, "valor_total": "0.00"}
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_finalizar_aluguel_libera_carro_200(self):
        criado = self.client.post(self.url_lista, self.payload, format="json")
        url_detalhe = f"{self.url_lista}{criado.data['id']}/"
        response = self.client.patch(url_detalhe, {"status": "finalizado"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.carro.refresh_from_db()
        self.assertTrue(self.carro.disponivel)