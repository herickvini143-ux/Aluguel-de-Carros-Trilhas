# 🚗 API de Aluguel de Carros — Grupo 21

## 1. Identificação do Projeto
- **Tema:** Sistema de Gerenciamento e Locação de Frota de Veículos (API REST)
- **Grupo:** Grupo 21 (Programa Trilhas)
- **Integrantes:**
  - Herick Vinícius Pinheiro Da Conceição
  - João Gabriel Sousa Coelho
  - Isabelle Cristine Beckman Moraes Barbosa
  - Paulianny Da Silva Moraes
  - Helen Joyce Trindade da Silva

## Papéis

| Integrante | Papel — Entrega 1 | Papel — Entrega 2 |
| :--- | :--- | :--- |
| **Herick Vinicius** | Líder | Líder |
| **Isabelle Beckman** | Modelagem | Modelagem |
| **Helen Joyce** | API Base | API |
| **Paulianny Moraes** | API Regras | Qualidade |
| **João Gabriel** | Qualidade/Docs | Docs |

---

## 2. Descrição do Problema
Locadoras de veículos de pequeno e médio porte enfrentam dificuldades para controlar a disponibilidade da frota entre diferentes unidades, padronizar validações cadastrais (como placas, CPF, CNH e anos de fabricação) e evitar reservas duplicadas em tempo real. Esta API REST resolve esse problema com persistência em **MySQL 8.4 LTS**, centralizando o cadastro de filiais, clientes, veículos e contratos de aluguel, além de filtros por categoria, filial e status, controle automático de disponibilidade na locação/devolução e relatórios consolidados da frota.

### Nota Técnica — Escolha do MySQL 8.4 LTS (em vez do MySQL 8.0)
Embora o escopo original mencione o MySQL 8.0, o projeto utiliza a imagem oficial **MySQL 8.4 LTS** no Docker Compose por uma exigência técnica de compatibilidade:
- **Incompatibilidade com Django 6.1.3:** O **Django 6.1.3** deixou de oferecer suporte ao MySQL 8.0 (que atingiu o fim de suporte oficial / *End of Life* em abril de 2026). Caso o container utilizasse o MySQL 8.0, o sistema não funcionaria e o Django recusaria a conexão ao executar migrations ou iniciar o servidor.
- **Estabilidade e Suporte:** O **MySQL 8.4** é a versão *Long-Term Support* (LTS) vigente, totalmente compatível com Django 6.1.3 e com o conector `mysqlclient`, garantindo reprodutibilidade e segurança para todos os integrantes do grupo.

---

## 3. Como Instalar e Rodar do Zero

### Pré-requisitos
- [Git](https://git-scm.com/) instalado
- [Python 3.12+](https://www.python.org/) instalado
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e em execução

### Passo a Passo

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone [https://github.com/herickvini143-ux/Aluguel-de-Carros-Trilhas.git](https://github.com/herickvini143-ux/Aluguel-de-Carros-Trilhas.git)
   cd Aluguel-de-Carros-Trilhas
   ```
   *O que acontece:* baixa o código-fonte do projeto e posiciona o terminal na raiz do repositório.

2. **Copie o arquivo de variáveis de ambiente (`.env.example` para `.env`):**
   - **Windows (PowerShell):**
     ```powershell
     Copy-Item .env.example .env
     ```
   - **Linux / macOS:**
     ```bash
     cp .env.example .env
     ```
   *O que fazer:* abra o `.env` recém-criado e confirme se a chave do Django (`SECRET_KEY`) e as credenciais do banco (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_ROOT_PASSWORD`, `DB_HOST=127.0.0.1`, `DB_PORT=3306`) estão preenchidas.
   > **Dica:** após ativar o `venv` (passo 4), você pode gerar uma `SECRET_KEY` aleatória com:
   > ```bash
   > python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   > ```
   > Se a chave contiver `#` ou `$`, coloque o valor entre aspas simples no `.env` (ex.: `SECRET_KEY='sua-chave-aqui'`).

3. **Suba o banco de dados MySQL 8.4 com Docker Compose:**
   ```bash
   docker compose up -d
   ```
   Verifique se o container está ativo e saudável na porta `3306`:
   ```bash
   docker compose ps
   ```
   *O que deve acontecer:* o Docker baixa a imagem `mysql:8.4` (na primeira execução) e inicia o serviço em segundo plano com status `Up` / `healthy`.

4. **Crie e ative o ambiente virtual (`venv`):**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   *O que deve acontecer:* o prefixo `(venv)` aparece no início da linha do terminal, isolando as bibliotecas Python do projeto.

5. **Instale as dependências do projeto:**
   ```bash
   pip install -r requirements.txt
   ```
   *O que deve acontecer:* instala o Django 6.1.3, Django REST Framework, `mysqlclient`, `python-dotenv` e demais pacotes necessários.

6. **Aplique as migrations no banco de dados MySQL:**
   ```bash
   python manage.py migrate
   ```
   *O que deve acontecer:* cria todas as tabelas do Django e da aplicação (`carros_filial`, `carros_cliente`, `carros_carro` e `carros_aluguel`) no banco `desafio_db`, exibindo `OK` para cada migration aplicada.

   **Verifique se não há migrations pendentes ou não aplicadas:**
   ```bash
   python manage.py makemigrations --check --dry-run
   python manage.py showmigrations
   ```
   *O que deve acontecer:* o primeiro comando deve retornar `No changes detected` e o segundo deve listar todas as migrations marcadas com `[X]`.

7. **Crie o superusuário para acesso ao Django Admin:**
   ```bash
   python manage.py createsuperuser
   ```
   *O que fazer:* informe o nome de usuário, e-mail (opcional) e senha solicitados no terminal até aparecer `Superuser created successfully`.

8. **Execute a suíte de testes automatizados (recomendado):**
   ```bash
   python manage.py test
   ```
   *O que deve acontecer:* o Django cria um banco de testes temporário no MySQL, executa os **39 testes automatizados** e exibe `OK` ao final.

9. **Inicie o servidor de desenvolvimento:**
   ```bash
   python manage.py runserver
   ```
   *O que deve acontecer:* o servidor local sobe sem erros e fica disponível em:
   - **API REST:** `http://127.0.0.1:8000/api/`
   - **Painel Admin:** `http://127.0.0.1:8000/admin/`

---

## 4. Modelagem do Banco de Dados

### Diagrama ER (Mermaid)

```mermaid
erDiagram
    FILIAL ||--o{ CARRO : "possui"
    CARRO ||--o{ ALUGUEL : "e_alugado_em"
    CLIENTE ||--o{ ALUGUEL : "realiza"

    FILIAL {
        bigint id PK
        varchar nome UK "Unique com cidade"
        varchar cidade UK "Unique com nome"
        varchar endereco
        varchar telefone
    }

    CLIENTE {
        bigint id PK
        varchar nome
        varchar cpf UK "11 digitos"
        varchar cnh UK "11 digitos"
        varchar telefone
    }

    CARRO {
        bigint id PK
        varchar modelo
        varchar marca
        varchar placa UK "Antiga ou Mercosul"
        int ano
        decimal valor_diaria
        varchar categoria "economico | sedan | suv"
        boolean disponivel
        datetime criado_em
        bigint filial_id FK "Nullable (PROTECT)"
    }

    ALUGUEL {
        bigint id PK
        datetime data_retirada
        datetime data_prevista_devolucao
        datetime data_devolucao "Nullable"
        decimal valor_total
        varchar status "ativo | finalizado | cancelado"
        bigint carro_id FK "PROTECT"
        bigint cliente_id FK "PROTECT"
    }
```

### Tabela das Entidades

| Entidade (Tabela) | Campos e Restrições | Relacionamentos (`ForeignKey` / `related_name`) | `on_delete` Escolhido e Motivo |
| :--- | :--- | :--- | :--- |
| **Filial** (`carros_filial`) | `id` (PK), `nome` (Char 100), `cidade` (Char 80), `endereco` (Char 200), `telefone` (Char 15). Constraint: `UniqueConstraint(fields=["nome", "cidade"])`. | Pai `1:N` de **Carro** (acesso reverso: `filial.carros`). | Não possui FK. É protegida pelo `PROTECT` definido em `Carro.filial`. |
| **Cliente** (`carros_cliente`) | `id` (PK), `nome` (Char 120), `cpf` (Char 11, `unique=True`), `cnh` (Char 11, `unique=True`), `telefone` (Char 15). | Pai `1:N` de **Aluguel** (acesso reverso: `cliente.alugueis`). | Não possui FK. É protegido pelo `PROTECT` definido em `Aluguel.cliente`. |
| **Carro** (`carros_carro`) | `id` (PK), `modelo` (Char 100), `marca` (Char 100), `placa` (Char 10, `unique=True`), `ano` (Int, `>= 2000`), `valor_diaria` (Decimal 8,2), `categoria` (`economico`, `sedan`, `suv`), `disponivel` (Bool, default `True`, somente leitura na API), `criado_em` (DateTime), `filial` (FK opcional: `null=True, blank=True`). | `filial` → **Filial** (`related_name="carros"`).<br>Pai `1:N` de **Aluguel** (acesso reverso: `carro.alugueis`). | **`models.PROTECT`** em `filial`: impede excluir uma filial que ainda possua veículos vinculados, evitando exclusões em cascata e perda de rastreabilidade da frota. O campo aceita `null=True` para manter compatibilidade com veículos cadastrados antes da introdução das filiais. |
| **Aluguel** (`carros_aluguel`) | `id` (PK), `data_retirada` (DateTime), `data_prevista_devolucao` (DateTime), `data_devolucao` (DateTime, opcional), `valor_total` (Decimal 10,2), `status` (`ativo`, `finalizado`, `cancelado`), `carro` (FK), `cliente` (FK). | `carro` → **Carro** (`related_name="alugueis"`).<br>`cliente` → **Cliente** (`related_name="alugueis"`). | **`models.PROTECT`** em `carro` e `cliente`: impede remover veículos ou clientes que possuam contratos de aluguel registrados, preservando o histórico operacional e financeiro no banco (lança `ProtectedError`). |

### Evidências no DBeaver (MySQL 8.4)

> **Dica de conexão no DBeaver:** ao conectar no MySQL 8.4, adicione a propriedade `allowPublicKeyRetrieval=TRUE` na aba *Propriedades do driver*.

#### Tabelas criadas no banco `desafio_db`
![Tabelas criadas no DBeaver](docs/dbeaver-tabelas.png)

#### Diagrama ER (View Diagram)
![Diagrama ER gerado no DBeaver](docs/dbeaver-diagrama-er.png)

---

## 5. Tabela de Endpoints Atualizada

| Recurso | Verbo | Rota | Descrição | Status de Sucesso | Erros Mapeados |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Filiais** | `GET` | `/api/filiais/` | Lista todas as filiais cadastradas. | `200 OK` | — |
| **Filiais** | `POST` | `/api/filiais/` | Cadastra uma nova filial (`nome` + `cidade` únicos). | `201 Created` | `400 Bad Request` |
| **Filiais** | `GET` / `PUT` / `PATCH` / `DELETE` | `/api/filiais/{id}/` | Detalha, atualiza ou remove uma filial (bloqueado se houver carros vinculados). | `200` / `204` | `400`, `404`, `409` |
| **Clientes** | `GET` | `/api/clientes/` | Lista todos os clientes cadastrados. | `200 OK` | — |
| **Clientes** | `POST` | `/api/clientes/` | Cadastra um cliente validando e normalizando CPF e CNH (11 dígitos). | `201 Created` | `400 Bad Request` |
| **Clientes** | `GET` / `PUT` / `PATCH` / `DELETE` | `/api/clientes/{id}/` | Detalha, atualiza ou remove um cliente (bloqueado se houver aluguéis vinculados). | `200` / `204` | `400`, `404`, `409` |
| **Carros** | `GET` | `/api/carros/` | Lista todos os carros (aceita `?categoria=`, `?disponivel=true\|false` e `?filial={id}` apenas na listagem). | `200 OK` | `400 Bad Request` |
| **Carros** | `POST` | `/api/carros/` | Cadastra um novo veículo na frota (com vínculo opcional à `filial`; `disponivel` é somente leitura). | `201 Created` | `400 Bad Request` |
| **Carros** | `GET` / `PUT` / `PATCH` / `DELETE` | `/api/carros/{id}/` | Consulta, atualiza ou remove um veículo específico pelo `id`. | `200` / `204` | `400`, `404`, `409` |
| **Carros** | `POST` | `/api/carros/{id}/alugar/` | Marca um veículo disponível como alugado (`disponivel: false`) e retorna os dados atualizados do carro. | `200 OK` | `404`, `405`, `409` |
| **Carros** | `POST` | `/api/carros/{id}/devolver/` | Marca um veículo alugado como disponível (`disponivel: true`) e retorna os dados atualizados do carro. | `200 OK` | `404`, `405`, `409` |
| **Carros** | `GET` | `/api/carros/resumo/` | Retorna o total de veículos, quantos estão disponíveis e quantos estão alugados. | `200 OK` | — |
| **Aluguéis** | `GET` | `/api/alugueis/` | Lista todos os contratos de aluguel registrados. | `200 OK` | — |
| **Aluguéis** | `POST` | `/api/alugueis/` | Cria um aluguel vinculando `carro` e `cliente`, validando datas e atualizando a disponibilidade do veículo. | `201 Created` | `400 Bad Request` |
| **Aluguéis** | `GET` / `PUT` / `PATCH` / `DELETE` | `/api/alugueis/{id}/` | Detalha, atualiza/finaliza (liberando o carro) ou exclui um aluguel. | `200` / `204` | `400`, `404` |

---

## 6. Exemplos Reais de Requisição e Resposta (JSON)

### `POST` — Cadastrar Filial (`/api/filiais/`)
- **Requisição:**
  ```json
  {
      "nome": "Unidade Centro",
      "cidade": "São Luís",
      "endereco": "Av. Pedro II, 250",
      "telefone": "98999990001"
  }
  ```
- **Resposta (`201 Created`):**
  ```json
  {
      "id": 1,
      "nome": "Unidade Centro",
      "cidade": "São Luís",
      "endereco": "Av. Pedro II, 250",
      "telefone": "98999990001"
  }
  ```

### `POST` — Cadastrar Cliente (`/api/clientes/`)
- **Requisição:**
  ```json
  {
      "nome": "Maria Silva",
      "cpf": "12345678901",
      "cnh": "98765432100",
      "telefone": "98988881111"
  }
  ```
- **Resposta (`201 Created`):**
  ```json
  {
      "id": 1,
      "nome": "Maria Silva",
      "cpf": "12345678901",
      "cnh": "98765432100",
      "telefone": "98988881111"
  }
  ```

### `POST` — Cadastrar Veículo com Chave Estrangeira (`/api/carros/`)
> O campo `disponivel` é somente leitura (`read_only`): novos veículos iniciam como `true` e só têm a disponibilidade alterada pelas rotas `/alugar/`, `/devolver/` ou pela entidade `Aluguel`.

- **Requisição:**
  ```json
  {
      "modelo": "Onix Plus",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2024,
      "valor_diaria": "125.00",
      "categoria": "economico",
      "filial": 1
  }
  ```
- **Resposta (`201 Created`):**
  ```json
  {
      "id": 1,
      "modelo": "Onix Plus",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2024,
      "valor_diaria": "125.00",
      "categoria": "economico",
      "filial": 1,
      "disponivel": true,
      "criado_em": "2026-12-11T19:30:00.123456-03:00"
  }
  ```

### `POST` — Registrar Aluguel (`/api/alugueis/`)
> Ao criar um aluguel com `status: "ativo"`, o serializer valida se o veículo está disponível e atualiza automaticamente `carro.disponivel = false`. Ao encerrar (`status: "finalizado"` ou `"cancelado"`), o carro volta a ficar disponível.

- **Requisição:**
  ```json
  {
      "carro": 1,
      "cliente": 1,
      "data_retirada": "2026-12-12T10:00:00-03:00",
      "data_prevista_devolucao": "2026-12-15T10:00:00-03:00",
      "data_devolucao": null,
      "valor_total": "375.00",
      "status": "ativo"
  }
  ```
- **Resposta (`201 Created`):**
  ```json
  {
      "id": 1,
      "carro": 1,
      "cliente": 1,
      "data_retirada": "2026-12-12T10:00:00-03:00",
      "data_prevista_devolucao": "2026-12-15T10:00:00-03:00",
      "data_devolucao": null,
      "valor_total": "375.00",
      "status": "ativo"
  }
  ```

### `GET` — Listar Veículos com Filtro (`/api/carros/?categoria=economico&disponivel=true&filial=1`)
- **Resposta (`200 OK`):**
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
          "filial": 1,
          "disponivel": true,
          "criado_em": "2026-12-11T19:30:00.123456-03:00"
      }
  ]
  ```

### `GET` — Resumo da Frota (`/api/carros/resumo/`)
- **Resposta (`200 OK`):**
  ```json
  {
      "total": 2,
      "disponiveis": 1,
      "alugados": 1
  }
  ```

### `PATCH` — Atualização Parcial (`/api/carros/1/`)
- **Requisição:**
  ```json
  {
      "valor_diaria": "139.90"
  }
  ```
- **Resposta (`200 OK`):**
  ```json
  {
      "id": 1,
      "modelo": "Onix Plus",
      "marca": "Chevrolet",
      "placa": "ABC1D23",
      "ano": 2024,
      "valor_diaria": "139.90",
      "categoria": "economico",
      "filial": 1,
      "disponivel": true,
      "criado_em": "2026-12-11T19:30:00.123456-03:00"
  }
  ```

### `POST` — Ações de Locação e Devolução (`/api/carros/1/alugar/` e `/api/carros/1/devolver/`)
- **Resposta ao Alugar (`200 OK`):**
  ```json
  {
      "mensagem": "Carro alugado com sucesso.",
      "carro": {
          "id": 1,
          "modelo": "Onix Plus",
          "marca": "Chevrolet",
          "placa": "ABC1D23",
          "ano": 2024,
          "valor_diaria": "125.00",
          "categoria": "economico",
          "filial": 1,
          "disponivel": false,
          "criado_em": "2026-12-11T19:30:00.123456-03:00"
      }
  }
  ```
- **Resposta ao Devolver (`200 OK`):**
  ```json
  {
      "mensagem": "Carro devolvido com sucesso.",
      "carro": {
          "id": 1,
          "modelo": "Onix Plus",
          "marca": "Chevrolet",
          "placa": "ABC1D23",
          "ano": 2024,
          "valor_diaria": "125.00",
          "categoria": "economico",
          "filial": 1,
          "disponivel": true,
          "criado_em": "2026-12-11T19:30:00.123456-03:00"
      }
  }
  ```

---

## 7. Testes e Evidências

A coleção de requisições e os **39 testes automatizados** estão versionados no repositório (execute com `python manage.py test`):

- 📦 **Coleção de Testes (Postman / Thunder Client / Insomnia):** [`docs/colecao_testes_api_carros.json`](docs/colecao_testes_api_carros.json)
- 🧪 **Suítes de Testes Automatizados (DRF):**
  - [`carros/tests.py`](carros/tests.py) — CRUD, filtros, resumo, ações e códigos HTTP de `Carro`
  - [`carros/test_entidades.py`](carros/test_entidades.py) — CRUD e regras de `Filial`, `Cliente` e `Aluguel`
  - [`carros/test_relacionamentos.py`](carros/test_relacionamentos.py) — Integridade referencial (`PROTECT` / `409`) e filtros por FK
  - [`carros/test_correcoes.py`](carros/test_correcoes.py) — Normalização de unicidade, ano mínimo `2000`, `disponivel` somente leitura, filtros inválidos (`400`), `404` em português e retorno completo nas ações

### Resumo dos Cenários de Erro Validados
| Código HTTP | Cenário Testado | Endpoint | Resposta Esperada |
| :---: | :--- | :--- | :--- |
| **`400 Bad Request`** | Ano fora do intervalo (`2000` a `ano_atual + 1`) | `POST /api/carros/` | `{"ano": ["O ano do veículo deve estar entre 2000 e 2027."]}` |
| **`400 Bad Request`** | Cadastro de placa já existente (inclusive em minúsculas ou com hífen) | `POST /api/carros/` | `{"placa": ["Já existe um veículo cadastrado com esta placa."]}` |
| **`400 Bad Request`** | Parâmetro de filtro inválido na listagem (`categoria`, `disponivel` ou `filial`) | `GET /api/carros/?categoria=invalida` | `{"categoria": [...]}` |
| **`400 Bad Request`** | Aluguel com data prevista anterior/igual à retirada ou carro indisponível | `POST /api/alugueis/` | `{"data_prevista_devolucao": [...]}` / `{"carro": ["Este carro não está disponível para aluguel no momento."]}` |
| **`404 Not Found`** | Consulta, edição ou exclusão de ID inexistente | `GET /api/carros/99999/` | `{"detail": "Carro não encontrado."}` |
| **`405 Method Not Allowed`** | Uso de verbo `GET` em rota exclusiva de `POST` | `GET /api/carros/1/alugar/` | `{"detail": "Método \"GET\" não permitido."}` |
| **`409 Conflict`** | Alugar veículo já alugado, devolver veículo já disponível ou excluir registro protegido por FK | `POST /api/carros/1/alugar/` | `{"erro": "Este carro já está alugado."}` / `{"erro": "Este carro já está disponível."}` |