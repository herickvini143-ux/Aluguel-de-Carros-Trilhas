# 🚗 API de Aluguel de Carros — Grupo 21

## 1. Identificação do Projeto
* **Tema:** Sistema de Gerenciamento e Locação de Frota de Veículos (API REST)
* **Grupo:** Grupo 21 (Programa Trilhas)
* **Integrantes:**
  * Herick Vinícius (`@herickvini143-ux`)
  * João Gabriel Sousa Coelho
  * Isabelle Beckaman
  * Paulianny Moraes
  * Helen Joyce Trindade da Silva

---

## 2. Descrição do Problema
Locadoras de veículos de pequeno e médio porte enfrentam dificuldades para controlar a disponibilidade da frota, padronizar validações cadastrais (como placas e anos de fabricação) e evitar reservas duplicadas em tempo real. Esta API REST resolve esse problema centralizando o cadastro de veículos, filtros por categoria e status, controle transacional de locação e devolução (bloqueando conflitos de estado) e relatórios consolidados da frota.

---

## 3. Como Instalar e Rodar

### Pré-requisitos
* Python 3.10 ou superior instalado
* Git instalado

### Passo a Passo

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone https://github.com/herickvini143-ux/aluguel-de-carros-trilhas.git
   cd aluguel-de-carros-trilhas
   ```

2. **Crie e ative o ambiente virtual (`venv`):**
   * **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   * **Windows (PowerShell):**
     ```bash
     python -m venv venv
     venv\Scripts\Activate.ps1
     ```

3. **Instale as dependências do projeto:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Aplique as migrações do banco de dados SQLite:**
   ```bash
   python manage.py migrate
   ```

5. **Execute a suíte de testes automatizados (opcional, recomendado):**
   ```bash
   python manage.py test
   ```

6. **Inicie o servidor de desenvolvimento:**
   ```bash
   python manage.py runserver
   ```
   A API estará disponível em: `http://127.0.0.1:8000/api/`

---

## 4. Tabela de Endpoints

| Verbo | Rota | Descrição | Status de Sucesso | Erros Mapeados |
| :--- | :--- | :--- | :---: | :---: |
| `GET` | `/api/carros/` | Lista todos os carros (aceita `?categoria=` e `?disponivel=true\|false`). | `200 OK` | — |
| `POST` | `/api/carros/` | Cadastra um novo veículo na frota com validação de placa, ano e diária. | `201 Created` | `400 Bad Request` |
| `GET` | `/api/carros/{id}/` | Consulta os detalhes de um veículo específico pelo `id`. | `200 OK` | `404 Not Found` |
| `PUT` | `/api/carros/{id}/` | Atualiza todos os dados de um veículo existente. | `200 OK` | `400`, `404` |
| `PATCH` | `/api/carros/{id}/` | Atualiza parcialmente um ou mais campos de um veículo. | `200 OK` | `400`, `404` |
| `DELETE` | `/api/carros/{id}/` | Remove um veículo do cadastro. | `204 No Content` | `404 Not Found` |
| `POST` | `/api/carros/{id}/alugar/` | Marca um veículo disponível como alugado (`disponivel: false`). | `200 OK` | `404`, `405`, `409` |
| `POST` | `/api/carros/{id}/devolver/` | Marca um veículo alugado como disponível (`disponivel: true`). | `200 OK` | `404`, `405`, `409` |
| `GET` | `/api/carros/resumo/` | Retorna o total de veículos, quantos estão disponíveis e quantos estão alugados. | `200 OK` | — |

---

## 5. Exemplos Reais de Requisição e Resposta (JSON)

### `POST` — Cadastrar Veículo (`/api/carros/`)
* **Requisição (`201 Created`):**
  ```json
  {
      "modelo": "Onix Plus",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2024,
      "valor_diaria": "125.00",
      "categoria": "economico",
      "disponivel": true
  }
  ```
* **Resposta (`201 Created`):**
  ```json
  {
      "id": 1,
      "modelo": "Onix Plus",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2024,
      "valor_diaria": "125.00",
      "categoria": "economico",
      "disponivel": true,
      "criado_em": "2026-12-04T09:30:00.123456-03:00"
  }
  ```

### `GET` — Listar Veículos com Filtro (`/api/carros/?categoria=economico&disponivel=true`)
* **Requisição:** Sem corpo (`body` vazio)
* **Resposta (`200 OK`):**
  ```json
  [
      {
          "id": 1,
          "modelo": "Onix Plus",
          "marca": "Chevrolet",
          "placa": "ABC1D23",
          "ano": 2024,
          "valor_diaria": "125.00",
          "categoria": "economico",
          "disponivel": true,
          "criado_em": "2026-12-04T09:30:00.123456-03:00"
      }
  ]
  ```

### `GET` — Resumo da Frota (`/api/carros/resumo/`)
* **Requisição:** Sem corpo (`body` vazio)
* **Resposta (`200 OK`):**
  ```json
  {
      "total": 2,
      "disponiveis": 1,
      "alugados": 1
  }
  ```

### `PUT` — Atualização Completa (`/api/carros/1/`)
* **Requisição:**
  ```json
  {
      "modelo": "Onix Plus Premier",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2025,
      "valor_diaria": "145.00",
      "categoria": "sedan",
      "disponivel": true
  }
  ```
* **Resposta (`200 OK`):**
  ```json
  {
      "id": 1,
      "modelo": "Onix Plus Premier",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2025,
      "valor_diaria": "145.00",
      "categoria": "sedan",
      "disponivel": true,
      "criado_em": "2026-12-04T09:30:00.123456-03:00"
  }
  ```

### `PATCH` — Atualização Parcial (`/api/carros/1/`)
* **Requisição:**
  ```json
  {
      "valor_diaria": "139.90"
  }
  ```
* **Resposta (`200 OK`):**
  ```json
  {
      "id": 1,
      "modelo": "Onix Plus Premier",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2025,
      "valor_diaria": "139.90",
      "categoria": "sedan",
      "disponivel": true,
      "criado_em": "2026-12-04T09:30:00.123456-03:00"
  }
  ```

### `POST` — Ações de Locação e Devolução (`/api/carros/1/alugar/` e `/api/carros/1/devolver/`)
* **Resposta ao Alugar (`200 OK`):**
  ```json
  {
      "mensagem": "Carro alugado com sucesso."
  }
  ```
* **Resposta ao Devolver (`200 OK`):**
  ```json
  {
      "mensagem": "Carro devolvido com sucesso."
  }
  ```

### `DELETE` — Excluir Veículo (`/api/carros/1/`)
* **Requisição:** Sem corpo (`body` vazio)
* **Resposta (`204 No Content`):** Corpo vazio (`No Content`).

---

## 6. Testes e Evidências

A coleção completa de requisições (cobrindo todos os verbos HTTP, filtros, ações de aluguel/devolução, resumo e os cenários de erro `400`, `404`, `405` e `409`) está salva e versionada na pasta `docs/`:

* 📦 **Coleção de Testes (Postman / Thunder Client / Insomnia):** [`docs/colecao_testes_api_carros.json`](docs/colecao_testes_api_carros.json)
* 🧪 **Testes Automatizados Django REST Framework:** [`carros/tests.py`](carros/tests.py) (execute com `python manage.py test`)

### Resumo dos Cenários de Erro Validados
| Código HTTP | Cenário Testado | Endpoint | Resposta Esperada |
| :---: | :--- | :--- | :--- |
| **`400 Bad Request`** | Ano fora do intervalo (`1900` a `ano_atual + 1`) | `POST /api/carros/` | `{"ano": ["O ano do veículo deve estar entre 1990 e 2027."]}` |
| **`400 Bad Request`** | Cadastro de placa já existente no banco | `POST /api/carros/` | `{"placa": ["carro com este placa já existe."]}` |
| **`404 Not Found`** | Consulta, edição ou exclusão de ID inexistente | `GET /api/carros/99999/` | `{"detail": "No Carro matches the given query."}` |
| **`405 Method Not Allowed`** | Uso de verbo `GET` em rota exclusiva de `POST` | `GET /api/carros/1/alugar/` | `{"detail": "Método "GET" não permitido."}` |
| **`409 Conflict`** | Alugar veículo já alugado ou devolver veículo já disponível | `POST /api/carros/1/alugar/` | `{"erro": "Este carro já está alugado."}` / `{"erro": "Este carro já está disponível."}` |
