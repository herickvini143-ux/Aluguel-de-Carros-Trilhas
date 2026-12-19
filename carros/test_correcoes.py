from rest_framework import status
from rest_framework.test import APITestCase
from .models import Carro, Cliente, Filial
from .serializers import ClienteSerializer


class CorrecoesAvaliacaoTests(APITestCase):
    """Testes automatizados cobrindo as correções da avaliação da Entrega 1."""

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

    def test_placa_duplicada_apos_normalizacao_retorna_400(self):
        """Placa já existente em minúsculas e com hífen deve retornar 400 (e não 500)."""
        payload = {
            "modelo": "Onix",
            "marca": "Chevrolet",
            "placa": "abc-1d23",
            "ano": 2024,
            "valor_diaria": "130.00",
            "categoria": "economico",
            "filial": self.filial.id,
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("placa", response.data)

        # Atualizar o próprio carro mantendo a placa formatada deve continuar funcionando
        url_detalhe = f"{self.url_lista}{self.carro_disponivel.id}/"
        res_put = self.client.put(url_detalhe, payload, format="json")
        self.assertEqual(res_put.status_code, status.HTTP_200_OK)
        self.assertEqual(res_put.data["placa"], "ABC1D23")

    def test_ano_minimo_2000(self):
        """Deve rejeitar veículos anteriores a 2000 e aceitar a partir de 2000."""
        payload_1999 = {
            "modelo": "Gol",
            "marca": "Volkswagen",
            "placa": "ANO1999",
            "ano": 1999,
            "valor_diaria": "90.00",
            "categoria": "economico",
            "filial": self.filial.id,
        }
        res_1999 = self.client.post(self.url_lista, payload_1999, format="json")
        self.assertEqual(res_1999.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("ano", res_1999.data)

        payload_2000 = {**payload_1999, "placa": "ANO2000", "ano": 2000}
        res_2000 = self.client.post(self.url_lista, payload_2000, format="json")
        self.assertEqual(res_2000.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_2000.data["ano"], 2000)

    def test_disponivel_somente_leitura_no_patch(self):
        """PATCH direto em disponivel deve ser ignorado para proteger o fluxo de locação."""
        url_disp = f"{self.url_lista}{self.carro_disponivel.id}/"
        res_disp = self.client.patch(url_disp, {"disponivel": False}, format="json")
        self.assertEqual(res_disp.status_code, status.HTTP_200_OK)
        self.assertTrue(res_disp.data["disponivel"])
        self.carro_disponivel.refresh_from_db()
        self.assertTrue(self.carro_disponivel.disponivel)

        url_alug = f"{self.url_lista}{self.carro_alugado.id}/"
        res_alug = self.client.patch(url_alug, {"disponivel": True}, format="json")
        self.assertEqual(res_alug.status_code, status.HTTP_200_OK)
        self.assertFalse(res_alug.data["disponivel"])
        self.carro_alugado.refresh_from_db()
        self.assertFalse(self.carro_alugado.disponivel)

    def test_filtros_invalidos_retornam_400(self):
        """Parâmetros de filtro inválidos na listagem devem retornar 400."""
        res_cat = self.client.get(f"{self.url_lista}?categoria=invalida")
        self.assertEqual(res_cat.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("categoria", res_cat.data)

        res_disp = self.client.get(f"{self.url_lista}?disponivel=talvez")
        self.assertEqual(res_disp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("disponivel", res_disp.data)

        res_filial = self.client.get(f"{self.url_lista}?filial=abc")
        self.assertEqual(res_filial.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("filial", res_filial.data)

    def test_filtros_nao_quebram_detalhe_nem_acoes(self):
        """Query params de filtro não devem afetar detalhe nem ações alugar/devolver."""
        url_detalhe = f"{self.url_lista}{self.carro_disponivel.id}/?categoria=suv"
        res_detalhe = self.client.get(url_detalhe)
        self.assertEqual(res_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(res_detalhe.data["id"], self.carro_disponivel.id)

        url_alugar = f"{self.url_lista}{self.carro_disponivel.id}/alugar/?categoria=suv"
        res_alugar = self.client.post(url_alugar)
        self.assertEqual(res_alugar.status_code, status.HTTP_200_OK)

        url_devolver = (
            f"{self.url_lista}{self.carro_disponivel.id}/devolver/?categoria=suv"
        )
        res_devolver = self.client.post(url_devolver)
        self.assertEqual(res_devolver.status_code, status.HTTP_200_OK)

    def test_alugar_e_devolver_retornam_dados_do_carro(self):
        """Ações alugar e devolver devem devolver a mensagem e o objeto atualizado do carro."""
        url_alugar = f"{self.url_lista}{self.carro_disponivel.id}/alugar/"
        res_alugar = self.client.post(url_alugar)
        self.assertEqual(res_alugar.status_code, status.HTTP_200_OK)
        self.assertIn("carro", res_alugar.data)
        self.assertEqual(res_alugar.data["carro"]["id"], self.carro_disponivel.id)
        self.assertFalse(res_alugar.data["carro"]["disponivel"])

        url_devolver = f"{self.url_lista}{self.carro_disponivel.id}/devolver/"
        res_devolver = self.client.post(url_devolver)
        self.assertEqual(res_devolver.status_code, status.HTTP_200_OK)
        self.assertIn("carro", res_devolver.data)
        self.assertTrue(res_devolver.data["carro"]["disponivel"])

    def test_erro_404_mensagem_em_portugues(self):
        """Busca por ID inexistente deve retornar mensagem 404 em português."""
        response = self.client.get(f"{self.url_lista}99999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["detail"], "Carro não encontrado.")

    def test_cliente_cpf_e_cnh_duplicados_com_pontuacao_retornam_erro_validacao(self):
        """CPF e CNH repetidos enviados com pontuação devem falhar na validação (400)."""
        Cliente.objects.create(
            nome="Ana Silva",
            cpf="12345678901",
            cnh="98765432100",
            telefone="(11) 99999-9999",
        )

        ser_cpf = ClienteSerializer(
            data={
                "nome": "Outro Cliente",
                "cpf": "123.456.789-01",
                "cnh": "111.222.333-44",
                "telefone": "(11) 98888-8888",
            }
        )
        self.assertFalse(ser_cpf.is_valid())
        self.assertIn("cpf", ser_cpf.errors)

        ser_cnh = ClienteSerializer(
            data={
                "nome": "Mais Um Cliente",
                "cpf": "555.666.777-88",
                "cnh": "987.654.321-00",
                "telefone": "(11) 97777-7777",
            }
        )
        self.assertFalse(ser_cnh.is_valid())
        self.assertIn("cnh", ser_cnh.errors)