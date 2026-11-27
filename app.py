import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 5

PEDIDOS_EXEMPLO = [
    {"Pedido": "#1001", "Cliente": "Empresa Alpha", "Status": "Aprovado"},
    {"Pedido": "#1002", "Cliente": "Comércio Beta", "Status": "Em análise"},
    {"Pedido": "#1003", "Cliente": "Indústria Gama", "Status": "Concluído"},
]

st.set_page_config(page_title="Controle de Acesso QA", page_icon="🔐")


def inicializar_sessao() -> None:
    """Inicializa as chaves de controle de autenticação no session_state."""
    st.session_state.setdefault("autenticado", False)
    st.session_state.setdefault("usuario", "")
    st.session_state.setdefault("perfil", "")
    st.session_state.setdefault("nome_exibicao", "")


def encerrar_sessao() -> None:
    """Limpa os dados do usuário autenticado na sessão."""
    st.session_state["autenticado"] = False
    st.session_state["usuario"] = ""
    st.session_state["perfil"] = ""
    st.session_state["nome_exibicao"] = ""


def renderizar_tela_login() -> None:
    """Exibe a tela de login e autentica o usuário na API local."""
    st.title("🔐 Controle de Acesso - Portal Corporativo")

    usuario = st.text_input(
        "Usuário",
        placeholder="Digite seu usuário",
        key="input_usuario",
    )
    senha = st.text_input(
        "Senha",
        type="password",
        placeholder="Digite sua senha",
        key="input_senha",
    )

    if st.button("Entrar", type="primary"):
        if not usuario.strip() or not senha.strip():
            st.warning("Preencha usuário e senha para continuar.")
            return

        try:
            response = requests.post(
                f"{API_BASE_URL}/api/login",
                json={"usuario": usuario, "senha": senha},
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.exceptions.ConnectionError:
            st.error(
                "Erro ao conectar com a API. Verifique se o backend está rodando."
            )
            return
        except requests.exceptions.RequestException:
            st.error("Ocorreu um erro inesperado ao comunicar com a API.")
            return

        if response.status_code == 200:
            dados = response.json()
            st.session_state["autenticado"] = True
            st.session_state["usuario"] = dados.get("usuario", "")
            st.session_state["perfil"] = dados.get("perfil", "")
            st.session_state["nome_exibicao"] = dados.get("nome_exibicao", "")
            st.rerun()
        elif response.status_code == 401:
            st.error("Usuário ou senha inválidos.")
        else:
            st.error(f"Erro ao realizar login (HTTP {response.status_code}).")


def renderizar_secao_operacional() -> None:
    """Exibe a seção de consultas operacionais disponível para todos os perfis."""
    st.subheader("📋 Consultas Operacionais")
    st.table(
        PEDIDOS_EXEMPLO,
        alt="Tabela de consultas operacionais com pedidos de exemplo",
    )


def renderizar_area_gerencial() -> None:
    """Exibe a seção restrita ao perfil administrador e consome o relatório da API."""
    st.subheader("📊 Área Gerencial (Restrita)")

    if st.button("Gerar Relatório Gerencial", type="primary"):
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/relatorio-gerencial",
                headers={"perfil": st.session_state["perfil"]},
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.exceptions.ConnectionError:
            st.error(
                "Erro ao conectar com a API. Verifique se o backend está rodando."
            )
            return
        except requests.exceptions.RequestException:
            st.error("Ocorreu um erro inesperado ao comunicar com a API.")
            return

        if response.status_code == 200:
            relatorio = response.json()
            col_faturamento, col_pedidos, col_auditoria = st.columns(3)
            col_faturamento.metric(
                label="Faturamento",
                value=relatorio.get("faturamento", "-"),
                border=True,
            )
            col_pedidos.metric(
                label="Pedidos Aprovados",
                value=relatorio.get("pedidos_aprovados", 0),
                border=True,
            )
            col_auditoria.metric(
                label="Status da Auditoria",
                value=relatorio.get("status_auditoria", "-"),
                border=True,
            )
        elif response.status_code == 403:
            detail = response.json().get(
                "detail",
                "Acesso negado: permissão exclusiva para administradores",
            )
            st.error(detail)
        else:
            st.error(
                f"Erro ao consultar relatório gerencial (HTTP {response.status_code})."
            )


def renderizar_painel_sistema() -> None:
    """Exibe o painel principal do usuário autenticado conforme o perfil RBAC."""
    nome_exibicao = st.session_state["nome_exibicao"]
    perfil = st.session_state["perfil"]

    col_info, col_sair = st.columns([4, 1], vertical_alignment="center")
    with col_info:
        st.markdown(f"**Bem-vindo, {nome_exibicao} | Perfil: {perfil.upper()}**")
    with col_sair:
        if st.button("Sair", width="stretch"):
            encerrar_sessao()
            st.rerun()

    st.divider()

    renderizar_secao_operacional()

    st.divider()

    if perfil == "operador":
        st.info(
            "Acesso restrito: você possui permissão apenas para consultas operacionais."
        )
    elif perfil == "admin":
        renderizar_area_gerencial()


def main() -> None:
    inicializar_sessao()

    if st.session_state["autenticado"]:
        renderizar_painel_sistema()
    else:
        renderizar_tela_login()


if __name__ == "__main__":
    main()
