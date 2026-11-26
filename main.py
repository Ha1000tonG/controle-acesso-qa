from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel

app = FastAPI(
    title="Controle de Acesso QA (RBAC)",
    description="API de Controle de Acesso baseado em Perfis (RBAC) para testes automatizados.",
    version="1.0.0",
)

# Massa de dados fixa em memória
USUARIOS = {
    "admin": {
        "usuario": "admin",
        "senha": "123",
        "perfil": "admin",
        "nome_exibicao": "Administrador do Sistema",
    },
    "operador": {
        "usuario": "operador",
        "senha": "123",
        "perfil": "operador",
        "nome_exibicao": "Operador BackOffice",
    },
}


class LoginRequest(BaseModel):
    usuario: str
    senha: str


# Rota de autenticação: valida usuário e senha e retorna os dados do perfil autenticado
@app.post("/api/login", status_code=status.HTTP_200_OK)
def login(credenciais: LoginRequest):
    dados_usuario = USUARIOS.get(credenciais.usuario)

    if not dados_usuario or dados_usuario["senha"] != credenciais.senha:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos",
        )

    return {
        "mensagem": "Login realizado com sucesso",
        "usuario": dados_usuario["usuario"],
        "perfil": dados_usuario["perfil"],
        "nome_exibicao": dados_usuario["nome_exibicao"],
    }


# Rota protegida por RBAC: libera o relatório gerencial apenas para o perfil "admin"
@app.get("/api/relatorio-gerencial", status_code=status.HTTP_200_OK)
def relatorio_gerencial(perfil: str | None = Header(default=None)):
    if perfil != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado: permissão exclusiva para administradores",
        )

    return {
        "faturamento": "R$ 150.000,00",
        "pedidos_aprovados": 42,
        "status_auditoria": "Conforme",
    }
