# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Regra de atuação (acima de qualquer outra instrução)

**O usuário é o líder; o Claude é apenas a ferramenta de desenvolvimento.**
Quem decide e quem executa é sempre o usuário.

**NUNCA alterar o banco de dados.** O Claude só executa consultas de leitura
(`SELECT`), numa transação somente leitura (`SET TRANSACTION READ ONLY` /
`default_transaction_read_only = on`), e só o mínimo necessário. Em qualquer
banco (produção ou teste), é proibido: DDL (`CREATE`, `ALTER`, `DROP`), DML
(`INSERT`, `UPDATE`, `DELETE`, `TRUNCATE`, `COPY`), `REFRESH MATERIALIZED
VIEW`, tabela temporária, teste de escrita (**nem mesmo em transação
desfeita**) e execução de scripts de migração ou de importação. Todo SQL que
altera o banco é entregue ao usuário, que decide e executa.

**NUNCA alterar o disco por conta própria.** O Claude só edita os arquivos do
projeto que o usuário pediu para alterar. Sem ordem explícita para aquela ação
específica, o Claude não:

- cria, apaga, move ou renomeia arquivos ou pastas;
- cria ou altera `.env`, nem copia credenciais ou segredos;
- inicializa ou altera repositórios git (`init`, `add`, `commit`, `push`,
  `merge`, `reset`, branches...);
- instala pacotes, roda Docker, faz deploy ou chama serviços externos.

**Entrega:** ao terminar cada passo, o Claude entrega o script/comando e um
passo a passo numerado do que o usuário deve executar, com o resultado
esperado, e aguarda. Uma autorização vale só para a ação pedida, não para as
seguintes.

## Sobre o projeto

Nexus é uma aplicação Streamlit interna para o Grupo GBS que centraliza a
gestão de contratos de financiamento (dados financeiros, empresas, bancos,
fornecedores e bens vinculados). O ciclo cobre inclusão, consulta, projeção de
parcelas, antecipações e liquidação de contratos. A documentação funcional
completa vive em `docs/` — comece por [docs/README.md](docs/README.md), que
indexa requisitos, regras de negócio, arquitetura, casos de uso, operação,
segurança e testes, e por
[docs/requirements/status-register.md](docs/requirements/status-register.md),
que é a fonte de consulta rápida sobre o que está implementado, parcial,
"banco preparado" ou planejado.

**Não existe banco de testes: o `.env` aponta para o banco de produção.**
Todo SQL que altera estrutura ou dados roda na produção — faça backup antes e
escreva testes de escrita como blocos que se desfazem sozinhos (ex.:
`DO $$ ... RAISE EXCEPTION 'TESTE DESFEITO' $$`), pois o cliente SQL do
usuário pode estar em auto-commit e o log/liquidações não podem ser apagados.
Não altere tabelas pré-existentes sem aprovação explícita.

Autenticação (login único pelo portal Nexus, sessão de 30 min) e log de
auditoria já estão implementados; **perfis/permissões ainda não** (ver
`docs/architecture/decisions.md`, DA04 e DA06). O sistema está publicado em
`https://nexus.viacaogarcia.com.br/financiamento` desde 12/2026; pendências
de segurança no backlog (`BL-014`, `BL-015`, `BL-017` e `BL-034` em
`docs/requirements/status-register.md`).

## Comandos

Não há `requirements.txt`/`pyproject.toml` no repositório: as dependências
Python (streamlit, pandas, sqlalchemy, psycopg2, python-dotenv) vêm
pré-instaladas na imagem base `fin-base:1.0` usada pelo `Dockerfile`. Não há
suíte de testes automatizados neste repositório no momento.

Rodar a aplicação localmente (requer Python com as dependências acima
instaladas e um `.env` com `DB_USER`, `DB_PASS`, `DB_HOST`, `DB_PORT`,
`DB_NAME` e `AUTH_SECRET` — chave que assina o cookie de login, **a mesma do
portal**). O login é feito no portal: subir o `K:\nexus_portal` na porta 8500
e, num terminal novo, o Financiamento na 8502 com `PORTAL_URL` definido só no
terminal (nunca no `.env`, que vai para o servidor no deploy):

```powershell
$env:PORTAL_URL = 'http://localhost:8500'
streamlit run src/main.py --server.port=8502 --client.toolbarMode=viewer
```

Entrar no portal e abrir `http://localhost:8502/financiamento` direto (passo
a passo em `docs/operations/development-guide.md`).

Rodar sempre a partir da **raiz** do repositório: é de lá que o Streamlit lê
`.streamlit/config.toml` (cor de destaque índigo da identidade visual e
`baseUrlPath = "financiamento"`), igual ao Docker (`WORKDIR /app`). O
`config.toml` só é lido na inicialização.

Rodar via Docker (como em produção, porta 8502, caminho `/financiamento`):

```bash
docker compose up --build
```

O `Dockerfile` assume a existência local da imagem `fin-base:1.0`.

## Arquitetura

Camadas estritas, com o PostgreSQL (schema `financiamento`) concentrando a
lógica financeira — ver `docs/architecture/system-overview.md` e
`docs/architecture/decisions.md` (DA01: PostgreSQL é o motor financeiro;
funções, triggers e views são a fonte de verdade dos cálculos; DA08 a DA11
descrevem a projeção persistida, a liquidação/conciliação com o ERP, a
posição na data base e a Selic do BNDES):

```
views (Streamlit) → services → repositories/queries → PostgreSQL (schema financiamento)
```

- `src/main.py` — entrypoint Streamlit. Sem usuário logado, registra só a
  página que leva ao login do portal (`st.navigation(..., position='hidden')`);
  logado, renova a sessão, mostra **Início** e **Sair** no rodapé da sidebar e
  define a navegação em quatro
  grupos: *Painel* (Indicadores), *Operacional* (Contratos, Antecipação,
  Liquidação, Consórcio, Outros Pagamentos), *Cadastros* (Empresas, Bancos,
  Fornecedor, Selic) e *Relatórios* (Contas a Pagar, Endividamento). A página
  inicial após o login é Painel > Indicadores (`default=True`). Páginas em
  calibração mostram o selo laranja **BETA** no menu: lista `PAGINAS_BETA`
  (url_path da página, hoje Indicadores e Endividamento), aplicado por CSS
  `::after` no link — a página precisa de `url_path` fixo no `st.Page`; a
  página inicial (`default=True`) é servida na raiz, por isso entra na lista
  como `''`.
- Projeção — `financiamento.projecao_parcelas` (+ `projecao_controle`),
  recalculada por contrato pelos triggers do banco a cada inclusão de
  contrato, alteração de um campo de contrato usado no cálculo
  (`trg_projecao_contratos` é `UPDATE OF` só dessas colunas; DA13),
  antecipação/quitação ou Selic (DA08). As antigas materialized views
  `mv_projecao_*` e a `vw_agrupamento_projecao` não existem mais.
- Data de contabilização — `contratos.data_contabilizacao` (obrigatória,
  ≥ emissão; RN28, DA13) define a entrada do contrato no Endividamento e no
  Painel (`data_contabilizacao <= :data_base`), no lugar da data de emissão;
  não afeta a projeção. Ainda não há tela de edição (BL-032).
- Liquidação — `views/liquidacao.py` + `services/liquidacao.py`: baixa
  manual, estorno e importação/conciliação do CSV do ERP (tabela temporária
  por operação; vínculos em `contrato_erp_vinculo`; DA09). A quitação/
  antecipação de contrato é outro fluxo (`services/quitacao_antecipacao.py`).
- Relatórios Contas a Pagar e Endividamento compartilham a consulta
  `CTE_POSICAO_DATA_BASE` (`queries/queries_contas_a_pagar.py`): posição na
  data base (pago × projetado, Selic até a data base, antecipações
  posteriores fora; DA10). Mudança nessa regra afeta os dois — e também o
  Painel de Indicadores, que usa a mesma CTE.
- Endividamento — `views/relatorio_endividamento.py` +
  `services/relatorio_endividamento.py` (UC10, RN29/RN30): cinco modalidades
  (Financiamentos pela `CTE_POSICAO_DATA_BASE`; Compra Santo Anjo, Compra JBL e
  Tributário de `outros_pagamentos`; Consórcios de `consorcio_pago` + última competência
  de `consorcio_a_pagar`) num trecho comum `CTE_MOVIMENTOS_ENDIVIDAMENTO`, usado
  pelo relatório (`SELECT_PROJECAO_ENDIVIDAMENTO`) e pelo resumo do mês
  (`SELECT_RESUMO_ENDIVIDAMENTO`, rodado no fim do mês anterior e na data
  base). Créditos de consórcio e Dívida Líquida no rodapé. Botão **Gerar
  PDF**: `imprimir_pdf` abre a impressão do navegador só do Endividamento
  Bancário (sem o resumo), tema claro, A4 paisagem numa página (`CSS_IMPRESSAO`
  reduz espaços e redefine as larguras das colunas só na impressão) — sem biblioteca de PDF na
  imagem; o documento vai em base64 porque o DOMPurify do `st.html` descarta
  `<script>` com `<` no texto. Valores em R$ Mi
  sem arredondar nas queries: totais e resumo somam o valor exato e arredondam
  em 3 casas só no resultado (Saldo Final = Total a pagar = tela Consórcio; a
  soma das células exibidas pode diferir 0,001 do total).
- Consórcio (`views/consorcio.py`, UC16) e Outros Pagamentos
  (`views/outros_pagamentos.py`, UC17) — importação dos CSVs pago/a pagar por
  banco e consorciado e créditos por competência; parcelas manuais de Compra
  Santo Anjo, Compra JBL e Tributário com baixa e estorno (DA14,
  `database/consorcio_outros_pagamentos.sql`).
- Painel > Indicadores — `views/indicadores.py` + `services/indicadores.py`
  (UC15, RN27): compara dois anos, Data X × Data Y (filtros por ano; padrão
  ano anterior × ano atual; datas de cada lado em `periodos_comparados`),
  consultando a posição uma vez por lado, numa única passada por data base
  (`GROUPING SETS` em `SELECT_INDICADORES_POSICAO`). Saldo devedor = só
  parcelas a vencer (as anteriores a 2026 nunca foram baixadas no Nexus).
  Layout com regra de alinhamento: cartões compactos de mesma altura (CSS no
  container `fi_cartoes`) e os dois gráficos Altair com linha de título de
  altura fixa, legenda HTML própria (a do Altair desalinha) e a mesma altura;
  valores em R$ Mi com 3 casas.
- Selic — `views/selic.py` + `services/selic.py`: importa a série do BNDES
  (`um143.txt`) só com datas novas (DA11).
- Detalhe do contrato — botão **Detalhes** em Contratos abre
  `views/components/modal_contracts_detalhe.py`, um modal em abas (Dados,
  Contrato, Ficha Financeira, Histórico), uma função por aba: novas
  funcionalidades do contrato entram como novas abas. Os PDFs ficam no banco
  (`anexo_contrato`, `anexo_ficha_financeira`; `services/anexos.py`; DA12).
  Para mostrar PDF use `views/components/visualizador_pdf.py`: Chrome/Edge
  bloqueiam o visualizador de PDF em `st.iframe`/componentes (iframes isolados)
  e o `st.html` remove iframes estáticos — o iframe é criado por JavaScript.
- Inclusão de contrato — `views/components/modal_contracts_incluir.py`: abas
  Dados, Contrato, Ficha Financeira e Projeção, **sem `st.form`** (a projeção
  é automática ao abrir a aba, via `st.tabs(..., on_change='rerun')` e
  `.open`; `pendencias_projecao` lista o que falta). Contrato e anexos são
  gravados na mesma transação (`gravar_anexos`). Sem `st.form`, campos
  inteiros precisam de `step=1, format='%d'` (senão viram float e as funções
  do banco recusam). As keys `ic_*` são todas validadas como obrigatórias em
  `incluir_contrato`: widgets opcionais usam outro prefixo. A Data
  Contabilização (`ic_dt_contabilizacao`) começa vazia e recebe a Data Emissão
  antes de o widget ser criado, quando a emissão é informada.
- Autenticação (UC12, DA04) — **login único pelo portal** (`K:\nexus_portal`)
  desde 12/2026; o Financiamento não tem tela de login nem cadastro de senha.
  `services/login.py` lê o cookie `nexus_acesso` gravado pelo portal (mesmo
  nome, formato e `AUTH_SECRET`; não trocar sem migrar o portal junto),
  confere em `nexus.usuarios` e o acesso em `nexus.usuario_modulos`
  (`modulo = 'financiamento'`) e renova o cookie (30 min deslizantes).
  `views/login.py` só leva ao portal (`ir_para_portal`, `PORTAL_URL` de
  `config/settings.py`, padrão `/`): sem login, sem permissão ou após Sair
  (Sair apaga o cookie e encerra o login em todos os módulos). Rodapé da
  sidebar: **Início** (volta ao portal, ainda logado) e **Sair**, lado a lado,
  no padrão do rodapé do Extrato (`.st-key-sb_grade`). Usuários e acessos
  administrados no portal (`database/usuarios_nexus.sql`; a antiga
  `financiamento.usuarios` fica só para o log antigo — FK do log `NOT VALID`,
  ids antigos não batem com o `nexus`).
- Log de auditoria — `services/log.py` (`registrar_log`,
  `registrar_log_falha` e o catálogo de ações) grava em
  `financiamento.log_auditoria` (somente inserção, ver
  `database/log_auditoria.sql`).
- `src/views/` — telas e componentes de interface (`views/components/` tem os
  modais, ex. inclusão/exclusão/projeção de contrato). Views chamam services;
  não devem conter SQL. Telas de relatório somente leitura (sem botões/ações)
  seguem o padrão mais simples de `views/bancos.py`
  (`st.data_editor` com coluna `sel`, sem linha de botões), não o de
  `views/contracts.py`.
- `src/services/` — orquestração e regras de negócio: validação de campos
  (via `session_state`), regras de datas/valores, tratamento de
  `IntegrityError`/`OperationalError` do SQLAlchemy, mensagens de
  sucesso/erro em `session_state['mensagem_sucesso']` /
  `session_state['mensagem_erro']`.
- `src/repositories/` — funções finas de execução (`conn.execute`,
  `pd.read_sql`) que recebem query e parâmetros já prontos dos services.
- `src/queries/` — strings SQL nomeadas em maiúsculas, uma por domínio
  (`queries_contracts.py`, `queries_antecipacao.py`, `queries_liquidacao.py`,
  `queries_contas_a_pagar.py`, `queries_relatorio_endividamento.py`,
  `queries_indicadores.py`, `queries_consorcio.py`,
  `queries_outros_pagamentos.py`, `queries_selic.py`, `queries_bancos.py`,
  `queries_empresas.py`, `queries_fornecedores.py`, `queries_gerais.py`). Uma
  regra SQL usada em mais de uma query fica num trecho comum (ex.
  `CTE_POSICAO_DATA_BASE`, `CTE_CONCILIACAO_ERP`,
  `CTE_MOVIMENTOS_ENDIVIDAMENTO`) concatenado às queries. Todo SQL da aplicação deve
  ficar aqui, não espalhado pelas views/services.
- `src/database/connection.py` — `ConexaoBancoSQL` cria a engine SQLAlchemy
  (`postgresql://...`) sob demanda a partir de `ImportacaoENV`.
- `src/config/settings.py` — `ImportacaoENV` lê `.env` via `python-dotenv`
  (`DB_USER`, `DB_PASS`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `AUTH_SECRET` e
  `PORTAL_URL`, este só no teste local).
- `src/tools/` — utilitários (ex. formatação de valores para exibição).

Padrão observado: cada módulo de `services/` instancia sua própria
`ConexaoBancoSQL()`/`engine` no nível do módulo (não há engine
compartilhada/injetada). Escritas usam `with engine.begin() as conn:` para
transação; leituras simples às vezes usam `engine` diretamente.

### Formatação de data e valor em dataframes (padrão de views/contracts.py)

Toda tela que exibe datas ou valores monetários em `st.dataframe`/
`st.data_editor` segue o mesmo padrão de `src/views/contracts.py`:

- **Datas:** não transformar a coluna em string; manter o tipo nativo e
  formatar via `column_config`, ex.
  `st.column_config.DateColumn(format='DD/MM/YYYY')`, chaveado pelo nome
  real da coluna retornada pela query.
- **Valores monetários:** aplicar `df[coluna] = df[coluna].map(transformar_float_em_str)`
  (formato brasileiro, milhar com ponto e decimal com vírgula) **antes** de
  inserir a coluna `sel`. Importar a função de `tools.funcoes` (versão
  canônica) em vez de duplicá-la localmente — `views/contracts.py` tem uma
  cópia local da mesma função por legado; não repita esse padrão em telas
  novas.
- Valores que podem vir vazios (ex. valor pago de parcela aberta) são
  formatados só quando `pd.notna(v)`, senão aparecem como "nan".
- Numa `st.caption`/markdown com mais de um "R$", escape o cifrão (`R\\$` no
  f-string): dois `$` viram fórmula LaTeX no Streamlit.
- Os nomes de coluna não são inventados: a query em geral retorna exatamente
  o que a tabela/view do PostgreSQL expõe (sem alias em Python). Quando o
  objeto não estiver documentado em `database/ddl_financiamento.sql` nem em
  `database/projecao_persistida.sql`, **peça ao usuário os nomes reais das
  colunas de data/valor** antes de escrever a formatação — não adivinhe.

### Identidade visual (mesma do Nexus Extrato, CSS feito para o Streamlit 1.63.0)

- Cor de destaque em `.streamlit/config.toml` (índigo `#6366F1`); CSS geral,
  logo (`src/assets/`) e rodapé do menu (`sb_rodape`) em `src/main.py`.
- Toda tela começa com `cabecalho('Título', 'Subtítulo.', 'icone')`
  (`views/components/cabecalho.py`), com o ícone Material do grupo no menu
  (`dashboard` Painel, `request_quote` Operacional, `folder_open` Cadastros,
  `bar_chart` Relatórios) — não usar `<h2>` em HTML nem `st.title`.
- A ação principal de cada tela/modal usa `type='primary'`
  (`views/components/botao_principal.py`); não estilizar botão por botão.
  Filtrar e a linha de ações das telas (ex. Novo/Projeção/Quitação/
  Antecipação/Excluir em Contratos; Importar ERP/Liquidar/Estornar em
  Liquidação) ficam como botões normais; o destaque fica no Confirmar dos
  modais.
- Consultas que podem demorar em `with st.spinner('Consultando ...'):`.
- Indicadores sim/não em tabelas usam `st.column_config.CheckboxColumn(..., disabled=True)`,
  nunca emoji (padrão do usuário).

### Filtros de tela (padrão de views/relatorio_contas_a_pagar.py)

- `st.form` com os campos em `st.container(horizontal=True, vertical_alignment='bottom')`
  e botão **Filtrar**; filtragem sempre no banco (query com
  `(:param IS NULL OR coluna ILIKE :param)` e intervalos de data `de/até`).
- `session_state` exclusivo da página com prefixo próprio (`fcp_` Contas a
  Pagar, `fe_` Endividamento, `fl_` Liquidação, `fs_` Selic, `fa_`
  Antecipação, `fc_` Contratos, `fi_` Indicadores, `fco_` Consórcio, `fop_`
  Outros Pagamentos) guardando o filtro aplicado. Filtros de
  período começam preenchidos quando a tela tem um recorte natural (ex. mês
  atual; data base = hoje).
- Cada widget usa `key='<prefixo>_<campo>_input'` inicializada a partir do
  filtro salvo — **nunca** `value=st.session_state...`: um `value` que muda
  recria o widget e descarta o que o usuário digitou.
- Empresa e Banco são `st.selectbox` com `['Todos'] + razao_social` dos
  cadastros (`listar_empresas`/`listar_bancos` de `tools.funcoes`, cache em
  `df_lista_empresas`/`df_lista_bancos`); `Todos` grava `None` e a query
  compara por igualdade (`coluna = :empresa`), não `ILIKE`. Se o valor salvo
  sair da lista, o widget volta para `Todos`.
- Resumo abaixo da tabela: uma única `st.caption` com os itens separados por
  `&nbsp;&nbsp;|&nbsp;&nbsp;`, calculado no service **antes** da formatação
  dos valores.

### Banco de dados

- `database/ddl_financiamento.sql` é um retrato documental do schema
  `financiamento` original (tabelas de empresas, bancos, fornecedores,
  contratos, bens, veículos, feriados, Selic, antecipações; funções de dias
  úteis/Selic/projeção da inclusão; triggers; a view `vw_controle_contratos`).
  **Não é um instalador/migração** — não execute em produção.
- `database/projecao_persistida.sql` é o **estado final** dos objetos da
  projeção persistida, liquidação e vínculo ERP (já aplicado na produção;
  documentação e base para montar um banco novo).
- `database/usuarios.sql` e `database/log_auditoria.sql` são scripts de
  criação (já executados) das tabelas de autenticação e auditoria;
  `database/consorcio_outros_pagamentos.sql` (tabelas de consórcio e outros
  pagamentos) e `database/data_contabilizacao.sql` (coluna e trigger restrito)
  também já foram executados. Nenhum deles está refletido no
  `ddl_financiamento.sql` (`BL-019`). `database/usuarios_nexus.sql` troca o
  login para `nexus.usuarios` (a tabela de `usuarios.sql` fica só para o log
  antigo).
- `database/projection_functions.sql` documenta as funções PostgreSQL de
  projeção temporária usadas na inclusão de contratos (DA05: a projeção roda
  via função no banco, sem persistir o contrato, para evitar efeitos
  colaterais de insert+rollback).
- Fonte de verdade para alterações de modelo/cálculo: o SQL versionado em
  `database/`, aplicado com backup e testes que se desfazem sozinhos (não há
  banco de testes) e refletido na documentação de arquitetura — não altere o
  comportamento apenas no Python.

## Convenções (docs/operations/development-guide.md)

- Preservar as camadas existentes (views → services → repositories/queries)
  ao criar funcionalidades; não colocar SQL fora de `src/queries/`.
- Usar transações (`engine.begin()`) para operações de escrita.
- Não ocultar exceções de banco sem registrar ou apresentar contexto ao
  usuário (ver o padrão de `mensagem_erro`/`mensagem_sucesso` em
  `src/services/contracts.py`).
- Ao mudar um fluxo funcional, atualizar também o Use Case correspondente em
  `docs/use_cases/`, os requisitos/regras de negócio relevantes e a
  [Matriz de Rastreabilidade](docs/requirements/traceability-matrix.md).
- Uma funcionalidade com tabela/trigger já existente no banco não deve ser
  considerada entregue só por isso — distinguir "banco preparado" de
  "implementado" (ver status em `docs/requirements/status-register.md`).
- **Avaliar log de auditoria em toda funcionalidade nova** (ver seção
  "Log de auditoria" abaixo).

## Log de auditoria

Ao finalizar qualquer funcionalidade nova, **avalie se ela precisa gravar
log** em `financiamento.log_auditoria` e informe o usuário da decisão (com o
motivo) antes de considerar a entrega concluída.

- **Precisa de log:** toda operação que grava/altera/exclui dados (inclusão,
  exclusão, antecipação, cadastro de senha...), eventos de acesso (login,
  falha, logout, sessão encerrada) e, quando existirem, negativas de
  permissão. Consultas e relatórios somente leitura **não** são registrados
  (decisão atual, para não gerar volume sem valor).
- **Como registrar:**
  - Escrita: chamar `registrar_log(ACAO, entidade, id_registro, detalhes=..., conn=conn)`
    **dentro do mesmo `with engine.begin() as conn:`** da operação — se o log
    falhar, a operação é desfeita. Use `RETURNING id` (inclusão) ou
    `RETURNING *` (exclusão, para guardar a cópia do registro) na query.
  - Falha da operação: `registrar_log_falha(ACAO, erro, entidade, ...)` nos
    `except` (transação própria; não esconde a mensagem original).
  - Ação nova: criar a constante no catálogo de `services/log.py` e
    documentá-la no comentário da coluna `acao` em
    `database/log_auditoria.sql` e na lista de ações de
    `docs/architecture/decisions.md` (DA06).
- **Nunca** gravar senha, hash, token/cookie ou segredos em `detalhes`.
- O log é somente inserção (trigger bloqueia UPDATE/DELETE/TRUNCATE): para
  testar escritas sem deixar registros (o banco é a produção), rode o teste
  num bloco que se desfaz sozinho (`DO $$ ... RAISE EXCEPTION 'TESTE
  DESFEITO' $$`) — `BEGIN ... ROLLBACK` não é confiável se o cliente SQL
  estiver em auto-commit.

## Fluxo de trabalho para novas funcionalidades

Processo padrão (validado na sessão que criou o relatório de Projeção de
Pagamentos, hoje Contas a Pagar — UC09/RF07.3, e no projeto da projeção
persistida/liquidação, 10/2026): avançar em passos pequenos, mostrar as
alterações pretendidas e aplicar só após aprovação, e terminar cada passo com
um passo a passo numerado do que o usuário deve executar e o resultado
esperado.

1. **Levantar contexto antes de codificar:** ler o Use Case/RF/RN citados
   pelo usuário e o arquivo de domínio mais próximo já existente
   (view/service/repository/query) para replicar o padrão exato, em vez de
   inventar um novo.
2. **Perguntar antes de decidir** quando houver mais de uma leitura razoável
   (nome/local de arquivo, componente de UI, reuso vs. novo arquivo) — usar
   perguntas objetivas com opção recomendada, não assumir silenciosamente.
3. **Implementar seguindo a camada 1:1 já usada no projeto:** view e service
   com o mesmo nome de arquivo (ex. `views/x.py` ↔ `services/x.py`), query
   dedicada em `src/queries/`, reaproveitando `repositories/funcoes.py`
   quando a operação for uma leitura simples.
4. **Avaliar o log de auditoria** da funcionalidade (seção "Log de
   auditoria") e implementá-lo quando necessário.
5. **Testar a funcionalidade** no Streamlit antes de documentar (não presumir que
   compilação Python = funcionamento correto):
   - Para consultas ao banco: validar que os dados chegam; se a view/tabela não estiver documentada no DDL nem em `database/projecao_persistida.sql`, registrar em `database/README.md` após confirmar que funciona.
   - Para telas: navegar até o caminho novo e validar visualmente.
   - Só após teste bem-sucedido e aprovação do usuário, prosseguir para documentação.
6. **Atualizar a documentação**, nesta ordem (apenas após teste aprovado), só criando o que for
   realmente novo:
   - **RF** em `docs/requirements/functional-requirements.md` — criar um
     novo ID (ou subitem, ex. `RF07.3` de `RF07`) só se o comportamento não
     estiver coberto por um RF existente.
   - **RN** em `docs/requirements/business-rules.md` — só criar uma regra
     nova se a funcionalidade introduzir uma política de domínio nova.
     Uma tela que apenas expõe/agrupa um cálculo já existente (ex. reaproveita
     a mesma view/função de projeção) deve referenciar as RNs já existentes
     (ex. RN02 - cálculo no banco, RN03 - dias úteis) em vez de duplicá-las.
   - **Use Case** novo ou atualizado em `docs/use_cases/` (próximo `UCxx`
     sequencial), seguindo a estrutura de UC02/UC03.
   - [Matriz de Rastreabilidade](docs/requirements/traceability-matrix.md) —
     linha com RF, RNs, UC, status e pendência principal.
   - [Registro de Status e Pendências](docs/requirements/status-register.md)
     — linha no painel executivo, seção de detalhamento do UC, e item no
     backlog rastreável (`BL-XXX`) se houver pendência a acompanhar.
   - Tabela "Status dos Use Cases" em `docs/README.md`.
   - `docs/roadmap.md`, se a entrega tocar um item do roadmap.
   - Se a query referenciar um objeto do banco (view/função/tabela) que não
     está em `database/ddl_financiamento.sql`, **não presumir sua estrutura**
     — registrar a pendência em `database/README.md` e no backlog do
     status-register para documentação futura do DDL.
