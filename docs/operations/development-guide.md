# Guia de Desenvolvimento

## Estrutura do código

- Views e componentes de interface ficam em `src/views`.
- Orquestração fica em `src/services`.
- Acesso ao banco fica em `src/repositories`.
- SQL fica em `src/queries`.
- Conexao e configuração ficam em `src/database` e `src/config`.

## Convenções

- Preservar as camadas existentes ao criar funcionalidades.
- Manter SQL em arquivos de queries, evitando SQL espalhado nas views.
- Usar transacoes para operações de escrita.
- Não ocultar exceções de banco sem registrar ou apresentar contexto.
- Atualizar Use Cases, requisitos e matriz de rastreabilidade quando o fluxo
  funcional mudar.
- Adicionar testes para novas regras de negócio e cálculos.
- **Avaliar log de auditoria em toda funcionalidade nova** (DA06): escritas e
  eventos de acesso gravam `registrar_log(...)` na mesma transação da
  operação; falhas usam `registrar_log_falha(...)`; consultas não são
  registradas. Nunca gravar senha, hash, token ou segredos.
- Testes que escrevem no banco de desenvolvimento devem rodar dentro de uma
  transação desfeita no final, pois o log de auditoria não pode ser apagado.
- Filtros de tela: widgets com `key` própria inicializada do filtro salvo,
  nunca `value=st.session_state...` (ver CLAUDE.md, "Filtros de tela").
  Empresa e Banco são `st.selectbox` com `['Todos'] + razao_social` dos
  cadastros (cache `df_lista_empresas`/`df_lista_bancos`); `Todos` grava
  `None` e a query compara por igualdade.
- Identidade visual (DA07): toda tela começa com
  `cabecalho('Título', 'Subtítulo.', 'icone_do_grupo')`
  (`views/components/cabecalho.py`), sem `<h2>` em HTML nem `st.title`;
  `type='primary'` só na ação principal (Confirmar dos modais), sem
  estilizar botão por botão; consultas demoradas em
  `st.spinner('Consultando ...')` e resultado vazio em `st.warning(...)`.

## Execução local

Rodar a partir da **raiz** do repositório (é de lá que o Streamlit lê
`.streamlit/config.toml`, só na inicialização):

```bash
streamlit run src/main.py --client.toolbarMode=viewer
```

O login é feito no portal (UC12), então o teste local precisa do portal
(`K:\nexus_portal`) rodando junto, com o **mesmo `AUTH_SECRET`** nos dois
`.env`:

1. Portal: na raiz do `nexus_portal`,
   `streamlit run src/main.py --server.port=8500 --client.toolbarMode=viewer`.
2. Financiamento: num terminal **novo**, definir o portal local só nesse
   terminal e subir na porta 8502:
   ```powershell
   $env:PORTAL_URL = 'http://localhost:8500'
   streamlit run src/main.py --server.port=8502 --client.toolbarMode=viewer
   ```
   Não colocar `PORTAL_URL` no `.env`: o arquivo vai para o servidor no
   deploy, e a produção passaria a mandar os usuários para o `localhost`.
3. Entrar no portal (`http://localhost:8500`) e abrir
   `http://localhost:8502/financiamento` direto. Os cookies valem para todas
   as portas do `localhost`, então o login do portal é aceito. O cartão do
   portal não abre o Financiamento localmente (ele aponta para
   `/financiamento` na porta do portal); na produção, o proxy faz isso.

Com `"python.terminal.useEnvFile": true` (`.vscode/settings.json`), o VS
Code copia o `.env` para o terminal **quando o terminal é aberto**, e o
`load_dotenv()` não substitui uma variável que já existe. Depois de trocar o
`AUTH_SECRET` no `.env`, fechar o terminal e abrir outro; senão o sistema
continua com a chave antiga e devolve o usuário ao portal.

## Fluxo de alteração

1. Atualizar requisito ou regra quando houver mudanca de comportamento.
2. Atualizar Use Case e matriz de rastreabilidade.
3. Alterar código e/ou DDL.
4. Avaliar e implementar o log de auditoria da funcionalidade.
5. Executar verificacoes de sintaxe e testes.
6. Revisar documentação e impacto operacional.
7. Submeter a alteração para revisão.
