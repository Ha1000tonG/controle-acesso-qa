describe('Controle de Acesso (RBAC) - Testes E2E', () => {
  const realizarLogin = (usuario, senha) => {
    cy.get('input[placeholder="Digite seu usuário"]')
      .should('be.visible')
      .clear()
      .type(usuario)
      .should('have.value', usuario)
      .blur();
    cy.get('input[placeholder="Digite sua senha"]')
      .should('be.visible')
      .clear()
      .type(senha)
      .should('have.value', senha)
      .blur();
    cy.contains('button', 'Entrar').should('be.visible').click();
  };

  beforeEach(() => {
    cy.visit('/');
    cy.contains('Controle de Acesso - Portal Corporativo').should('be.visible');
  });

  it('CT01 - Deve realizar login como Administrador e gerar o relatório gerencial', () => {
    realizarLogin('admin', '123');

    cy.contains('Bem-vindo, Administrador do Sistema | Perfil: ADMIN').should(
      'be.visible'
    );
    cy.contains('Consultas Operacionais').should('be.visible');
    cy.contains('Área Gerencial (Restrita)')
      .scrollIntoView()
      .should('be.visible');

    cy.contains('button', 'Gerar Relatório Gerencial')
      .should('be.visible')
      .click();

    cy.contains('R$ 150.000,00').scrollIntoView().should('be.visible');
    cy.contains('42').scrollIntoView().should('be.visible');
    cy.contains('Conforme').scrollIntoView().should('be.visible');
  });

  it('CT02 - Deve realizar login como Operador com acesso restrito à área gerencial', () => {
    realizarLogin('operador', '123');

    cy.contains('Bem-vindo, Operador BackOffice | Perfil: OPERADOR').should(
      'be.visible'
    );
    cy.contains('Consultas Operacionais').should('be.visible');
    cy.contains(
      'Acesso restrito: você possui permissão apenas para consultas operacionais.'
    ).should('be.visible');

    cy.contains('button', 'Gerar Relatório Gerencial').should('not.exist');
  });

  it('CT03 - Deve exibir mensagem de erro ao tentar login com senha incorreta', () => {
    realizarLogin('admin', 'senha_errada');

    cy.contains('Usuário ou senha inválidos.').should('be.visible');
  });

  it('CT05 - Deve encerrar a sessão e retornar à tela de login ao clicar em Sair', () => {
    realizarLogin('admin', '123');

    cy.contains('Bem-vindo, Administrador do Sistema | Perfil: ADMIN').should(
      'be.visible'
    );

    cy.contains('button', 'Sair').should('be.visible').click();

    cy.contains('Controle de Acesso - Portal Corporativo').should('be.visible');
    cy.contains('button', 'Entrar').should('be.visible');
  });
});
