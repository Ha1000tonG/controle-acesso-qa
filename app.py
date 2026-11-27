import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 5

PEDIDOS_EXEMPLO = [
    {"Pedido": "#1001", "Cliente": "Empresa Alpha", "Status": "Aprovado"},
    {"Pedido": "#1002", "Cliente": "Comércio Beta", "Status": "Em análise"},
    {"Pedido": "#1003", "Cliente": "Indústria Gama", "Status": "Concluído"},
]

st.set_page_config(
    page_title="Controle de Acesso QA",
    page_icon="assets/favicon.svg",
    layout="wide",
)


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
    """Exibe a tela de login centralizada e autentica o usuário na API local."""
    _, col_centro, _ = st.columns([1, 2, 1])

    with col_centro:
        with st.container(border=True):
            st.markdown(
                """
<div style="text-align: center;">
<div style="background: #EFF6FF; width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; margin: 0 auto 12px auto;">
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>
<path d="m9 12 2 2 4-4"/>
</svg>
</div>
<div style="text-align: center; font-size: 1.25rem; font-weight: 700; color: #0F172A; margin: 0 0 6px 0; line-height: 1.3;">Controle de Acesso - Portal Corporativo</div>
<p style="font-size: 0.875rem; color: #64748B; margin: 0 0 20px 0;">Autenticação corporativa com controle de acesso baseado em perfis (RBAC).</p>
</div>
                """.strip(),
                unsafe_allow_html=True,
            )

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

            if st.button("Entrar", type="primary", width="stretch"):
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
                    st.error(
                        "Ocorreu um erro inesperado ao comunicar com a API."
                    )
                    return

                if response.status_code == 200:
                    dados = response.json()
                    st.session_state["autenticado"] = True
                    st.session_state["usuario"] = dados.get("usuario", "")
                    st.session_state["perfil"] = dados.get("perfil", "")
                    st.session_state["nome_exibicao"] = dados.get(
                        "nome_exibicao", ""
                    )
                    st.rerun()
                elif response.status_code == 401:
                    st.error("Usuário ou senha inválidos.")
                else:
                    st.error(
                        f"Erro ao realizar login (HTTP {response.status_code})."
                    )


def renderizar_secao_operacional() -> None:
    """Exibe a seção de consultas operacionais disponível para todos os perfis."""
    with st.container(border=True):
        st.subheader("📋 Consultas Operacionais")
        st.caption(
            "Acompanhamento de pedidos recentes no ambiente operacional."
        )
        st.dataframe(
            PEDIDOS_EXEMPLO,
            width="stretch",
            hide_index=True,
            alt="Tabela de consultas operacionais com pedidos de exemplo",
        )


def renderizar_area_gerencial() -> None:
    """Exibe a seção restrita ao perfil administrador e consome o relatório da API."""
    with st.container(border=True):
        st.subheader("📊 Área Gerencial (Restrita)")
        st.caption(
            "Indicadores financeiros e de auditoria exclusivos para administradores."
        )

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

                with col_faturamento:
                    with st.container(border=True):
                        st.metric(
                            label="Faturamento",
                            value=relatorio.get("faturamento", "-"),
                        )

                with col_pedidos:
                    with st.container(border=True):
                        st.metric(
                            label="Pedidos Aprovados",
                            value=relatorio.get("pedidos_aprovados", 0),
                        )

                with col_auditoria:
                    with st.container(border=True):
                        st.metric(
                            label="Status Auditoria",
                            value=relatorio.get("status_auditoria", "-"),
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

    st.space("small")

    col_info, col_sair = st.columns([5, 1], vertical_alignment="center")
    with col_info:
        st.markdown(f"### Bem-vindo, {nome_exibicao} | Perfil: {perfil.upper()}")
    with col_sair:
        if st.button("Sair", width="stretch"):
            encerrar_sessao()
            st.rerun()

    st.divider()

    renderizar_secao_operacional()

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
