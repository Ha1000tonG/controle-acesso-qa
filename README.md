# 🔐 Controle de Acesso QA (`controle-acesso-qa`)

Aplicação web de **Controle de Acesso baseado em Perfis (RBAC - Role-Based Access Control)** desenvolvida como projeto de portfólio para **Quality Assurance (QA)**, servindo de base para **testes automatizados de API (Postman)** e **testes End-to-End de interface (Cypress)**.

---

## 🎯 Objetivo do Projeto

Simular um portal corporativo real com autenticação e segregação de permissões entre perfis (`admin` e `operador`), validando regras de negócio tanto na camada de **API REST** (códigos HTTP `200`, `401` e `403`, contratos JSON e headers) quanto na camada de **Interface Web** (fluxos de login, bloqueio visual de recursos restritos, feedback de erros e logout).

---

## 🛠️ Stack Tecnológica

| Camada | Tecnologia |
| :--- | :--- |
| **Backend (API REST)** | Python, FastAPI, Uvicorn |
| **Frontend (Interface Web)** | Python, Streamlit, Requests |
| **Gerenciamento de Ambiente** | `uv` (`uv venv` / `uv pip`) |
| **Testes de API** | Postman (Collection v2.1 versionada) |
| **Testes E2E (UI)** | Cypress (JavaScript) |
| **Versionamento** | Git & GitHub (commits incrementais) |

---

## 📁 Estrutura do Projeto

```text
controle-acesso-qa/
├── main.py                                           # API REST (FastAPI)
├── app.py                                            # Interface Web (Streamlit)
├── requirements.txt                                  # Dependências Python
├── package.json                                      # Dependências Node/Cypress
├── cypress.config.js                                 # Configuração do Cypress
├── tests/
│   └── postman/
│       └── controle-acesso-qa.postman_collection.json # Collection de testes de API
└── cypress/
    └── e2e/
        └── controle_acesso.cy.js                     # Suíte de testes E2E
```

---

## 👥 Massa de Dados (Usuários do Sistema)

| Perfil | Usuário | Senha | Nome de Exibição | Permissões |
| :--- | :--- | :--- | :--- | :--- |
| **`admin`** | `admin` | `123` | Administrador do Sistema | Consultas Operacionais + Relatório Gerencial |
| **`operador`** | `operador` | `123` | Operador BackOffice | Apenas Consultas Operacionais (Área Gerencial bloqueada) |

---

## 🔌 Contratos da API

| Método | Endpoint | Entrada | Resposta Esperada |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/login` | Body JSON: `{"usuario": "...", "senha": "..."}` | `200 OK` (dados do perfil) / `401 Unauthorized` (credenciais inválidas) |
| `GET` | `/api/relatorio-gerencial` | Header: `perfil: admin` | `200 OK` (indicadores gerenciais) / `403 Forbidden` (perfil diferente de `admin` ou ausente) |

> A documentação interativa (Swagger) fica disponível em `http://127.0.0.1:8000/docs` com o backend em execução.

---

## 🧪 Matriz de Cenários de Teste (CT01 a CT05)

| ID | Cenário de Teste | Camada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **CT01** | Login com sucesso como Administrador (`admin` / `123`) e acesso ao relatório gerencial | API (Postman) & E2E (Cypress) | Status `200 OK`, exibição do painel completo e dos indicadores financeiros (`R$ 150.000,00`, `42` pedidos, `Conforme`). |
| **CT02** | Login com sucesso como Operador (`operador` / `123`) e validação de restrição | API (Postman) & E2E (Cypress) | Status `200 OK`, exibição das consultas operacionais, aviso de acesso restrito e ausência do botão gerencial. |
| **CT03** | Tentativa de login com senha incorreta | API (Postman) & E2E (Cypress) | Status `401 Unauthorized` na API e mensagem de erro `"Usuário ou senha inválidos."` na tela. |
| **CT04** | Acesso direto à rota `/api/relatorio-gerencial` com perfil `operador` | API (Postman) | Bloqueio RBAC com status `403 Forbidden` e detalhe `"Acesso negado: permissão exclusiva para administradores"`. |
| **CT05** | Fluxo de Logout no painel | E2E (Cypress) | Ao clicar em `"Sair"`, a sessão é encerrada e o usuário retorna à tela de login. |

---

## 🚀 Como Executar o Projeto Localmente

### Pré-requisitos
- **Python 3.10+** e **`uv`** (ou `pip`)
- **Node.js 18+** e **npm** (para o Cypress)
- **Postman** (para importar e rodar a collection de API)

### 1. Clonar o repositório e configurar o ambiente Python

```powershell
git clone [https://github.com/Ha1000tonG/controle-acesso-qa.git](https://github.com/Ha1000tonG/controle-acesso-qa.git)
cd controle-acesso-qa
uv venv
.\.venv\Scripts\activate
uv pip install -r requirements.txt
```

### 2. Subir o Backend (API FastAPI) — Terminal 1

```powershell
uvicorn main:app --reload
```
A API ficará disponível em `http://127.0.0.1:8000`.

### 3. Subir o Frontend (Streamlit) — Terminal 2

Com o ambiente virtual ativado:
```powershell
streamlit run app.py
```
A interface abrirá em `http://localhost:8501`.

---

## 🤖 Como Executar os Testes Automatizados

### Testes de API (Postman)
1. Certifique-se de que o **Backend** (`uvicorn`) está rodando em `http://127.0.0.1:8000`.
2. No Postman, clique em **Import** e selecione o arquivo `tests/postman/controle-acesso-qa.postman_collection.json`.
3. Clique nos três pontinhos da collection **`Controle de Acesso QA`** → **Run collection** para executar todos os testes de **CT01 a CT04**.

### Testes E2E (Cypress)
1. Certifique-se de que o **Backend** (`uvicorn`) e o **Frontend** (`streamlit`) estão rodando simultaneamente.
2. Instale as dependências do Node (apenas na primeira vez):
   ```powershell
   npm install
   ```
3. Execute a suíte de testes (**CT01, CT02, CT03 e CT05**):
   - **Modo headless (terminal):**
     ```powershell
     npx cypress run
     ```
   - **Modo interativo (navegador):**
     ```powershell
     npx cypress open
     ```