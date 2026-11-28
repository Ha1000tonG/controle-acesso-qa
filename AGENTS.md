# AGENTS.md — Memória Técnica (`controle-acesso-qa`)

Aplicação web de Controle de Acesso baseado em Perfis (RBAC) para portfólio de QA (testes automatizados de API e E2E).

## 1. Stack e Mapa de Arquivos
- **Stack:** Python 3.14 (`uv` / `.venv`), FastAPI + Uvicorn (`:8000`), Streamlit 1.67 (`:8501`), Postman, Cypress.
- `main.py` — API FastAPI (autenticação + rota protegida RBAC).
- `app.py` — Frontend Streamlit consumindo `http://127.0.0.1:8000` via `requests`.
- `.streamlit/config.toml` — Tema corporativo claro e `paddingTop`.
- `assets/favicon.svg` — Favicon SVG (escudo com check).
- `cypress.config.js` — Config E2E (`baseUrl: http://localhost:8501`, `defaultCommandTimeout: 10000`, `supportFile: false`, `scrollBehavior: 'center'`).
- `cypress/e2e/controle_acesso.cy.js` — Suíte E2E (CT01, CT02, CT03, CT05).
- `tests/postman/controle-acesso-qa.postman_collection.json` — Collection de testes de API (CT01a–CT04).

## 2. Regras de Operação para a IA
- **Não executar comandos no terminal automaticamente**; apenas edite/crie arquivos, salvo se o usuário pedir execução explícita.
- **Escopo estrito:** modifique somente os arquivos diretamente relacionados ao pedido.
- **Sem workarounds no Cypress:** nunca usar `{ force: true }` para mascarar elementos cobertos ou falhas de sincronização.
- **Streamlit 1.67:** usar `width="stretch"` em vez do depreciado `use_container_width=True`.

## 3. Contratos da API (`main.py`)
**Usuários fixos em memória (`USUARIOS`):**
- `admin` / `123` → `perfil: "admin"`, `nome_exibicao: "Administrador do Sistema"`
- `operador` / `123` → `perfil: "operador"`, `nome_exibicao: "Operador BackOffice"`

**Endpoints:**
- `POST /api/login` — Body JSON `{ "usuario": str, "senha": str }`
  - `200`: `{ "mensagem": "Login realizado com sucesso", "usuario", "perfil", "nome_exibicao" }`
  - `401`: `{ "detail": "Usuário ou senha inválidos" }`
- `GET /api/relatorio-gerencial` — Header opcional `perfil: str | None = Header(default=None)` (opcional de propósito para retornar `403` e não `422` quando ausente)
  - `200` (`perfil == "admin"`): `{ "faturamento": "R$ 150.000,00", "pedidos_aprovados": 42, "status_auditoria": "Conforme" }`
  - `403` (`perfil != "admin"` ou ausente): `{ "detail": "Acesso negado: permissão exclusiva para administradores" }`

## 4. Padrão Visual Consolidado (`app.py`)
- **Tema (`.streamlit/config.toml`):** `base = "light"`, `primaryColor = "#2563EB"`, `backgroundColor = "#F8FAFC"`, `secondaryBackgroundColor = "#FFFFFF"`, `textColor = "#0F172A"`, `paddingTop = "2.5rem"`.
- **Página:** `st.set_page_config(page_title="Controle de Acesso QA", page_icon="assets/favicon.svg", layout="wide")`.
- **Login:** centralizado com `st.columns([1, 2, 1])` dentro de `st.container(border=True)`. Cabeçalho via `st.markdown(..., unsafe_allow_html=True)` com SVG minimalista Lucide (24x24, `#2563EB` em badge `#EFF6FF`) e título em `<div>` (`1.25rem`, peso `700`) — **não usar `st.title` nem `<h2>`**, pois causam quebra de linha e deslocamento lateral pelo anchor link do Streamlit.
- **Painel:** `st.space("small")` no topo, barra `st.columns([5, 1])`, `st.divider()`, cards em `st.container(border=True)`, tabela com `st.dataframe(..., width="stretch", hide_index=True)` e indicadores admin em `st.columns(3)` com `st.metric` dentro de containers com borda.

## 5. Textos e Seletores Protegidos (Regressão Cypress)
Não alterar nenhum dos itens abaixo sem atualizar `cypress/e2e/controle_acesso.cy.js`:
- **Título login:** `Controle de Acesso - Portal Corporativo`
- **Placeholders:** `Digite seu usuário`, `Digite sua senha`
- **Botões:** `Entrar`, `Gerar Relatório Gerencial`, `Sair`
- **Boas-vindas:** `Bem-vindo, {nome_exibicao} | Perfil: {perfil.upper()}`
- **Seções:** `Consultas Operacionais` (`📋 Consultas Operacionais`), `Área Gerencial (Restrita)` (`📊 Área Gerencial (Restrita)`)
- **Mensagens:** `Preencha usuário e senha para continuar.`, `Usuário ou senha inválidos.`, `Acesso restrito: você possui permissão apenas para consultas operacionais.`
- **Indicadores validados:** `R$ 150.000,00`, `42`, `Conforme`

## 6. Histórico de Regressões Resolvidas
- **CT05 (botão `Sair` encoberto pelo header fixo do Streamlit):** resolvido com `scrollBehavior: 'center'` em `cypress.config.js`, `paddingTop = "2.5rem"` em `.streamlit/config.toml` e `st.space("small")` no topo de `renderizar_painel_sistema()`.
- **CT01 (sincronização de inputs e visibilidade no Streamlit):** `realizarLogin` usa `.clear().type(...).should('have.value', ...).blur()` antes do clique em `Entrar`; validações inferiores usam `.scrollIntoView().should('be.visible')`.

## 7. Matriz de Testes (CT01–CT05)
| ID | Camada | Cenário | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **CT01** (`CT01a`/`CT01b`) | Postman + Cypress | Login `admin`/`123` + relatório gerencial | `200 OK`; exibe painel ADMIN, `Consultas Operacionais`, `Área Gerencial (Restrita)` e indicadores (`R$ 150.000,00`, `42`, `Conforme`) |
| **CT02** | Postman + Cypress | Login `operador`/`123` | `200 OK`; exibe painel OPERADOR, `Consultas Operacionais`, nota de acesso restrito e **não** renderiza `Gerar Relatório Gerencial` |
| **CT03** | Postman + Cypress | Login com senha incorreta (`admin`/`senha_errada`) | `401 Unauthorized`; exibe `Usuário ou senha inválidos.` |
| **CT04** | Postman (API) | `GET /api/relatorio-gerencial` com header `perfil: operador` | `403 Forbidden`; `detail`: `"Acesso negado: permissão exclusiva para administradores"` |
| **CT05** | Cypress (E2E) | Logout (`admin` → clicar em `Sair`) | Limpa sessão e retorna à tela de login (`Controle de Acesso - Portal Corporativo` e botão `Entrar` visíveis) |
