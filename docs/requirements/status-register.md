# Registro de Status e Pendências

Este documento e o painel de rastreabilidade operacional do projeto. Ele
responde rápidamente:

- o que já foi implementado;
- o que foi implementado apenas no banco;
- o que está parcial;
- o que falta para concluir cada item;
- onde existe evidência no código ou no banco;
- qual e a próxima ação;
- qual critério permite mudar o status para concluído.

A coluna **Status** do README e dos demais documentos deve ser sempre coerente
com este registro.

## Como consultar

1. Localize o item pelo ID, como `UC03`, `RF07` ou `RNF04`.
2. Leia o motivo do status.
3. Consulte a coluna **Entregue** para saber o que já existe.
4. Consulte **Pendente** para saber o que ainda falta.
5. Abra as evidências indicadas em **Evidência**.
6. Use **Próxima ação** para iniciar o trabalho.
7. Somente altere o status quando o critério de conclusão for aténdido.

## Status padronizados

| Status | Significado | Pode ser considerado entregue? |
| --- | --- | --- |
| Implementado | O fluxo principal existe na aplicação e possui evidência verificável. | Sim, respeitando eventuais limitacoes registradas. |
| Parcial | Parte do fluxo existe, mas uma ou mais etapas do escopo ainda não existem. | Não. |
| Banco preparado | Existem tabelas, funções, triggers ou views, mas falta fluxo completo na aplicação. | Não. |
| Planejado | O comportamento foi definido, mas ainda não existe implementação funcional. | Não. |
| Bloqueado | Existe dependência que impede a conclusão. | Não. |
| A validar | Existe implementação ou decisão, mas falta validação técnica ou do negócio. | Não. |
| Concluído | Implementação, persistência, testes e validação foram aprovados. | Sim. |

## Painel executivo

| ID | Assunto | Status atual | Motivo resumido | Próxima ação |
| --- | --- | --- | --- | --- |
| UC01 | Inclusão de contratos | Parcial | Inclusão e projeção temporária funcionam, mas vínculo de bens/veículos e autenticação ainda faltam. | Implementar vínculo de bens e veículos. |
| UC02 | Consulta de contratos | Implementado | Listagem, filtros por Empresa/Banco/Contrato e validação de vazio implementados. Tratamento de erro e desempenho sob análise. | Validar cenários e otimizar desempenho. |
| UC03 | Visualização de projeção | Parcial | Consulta e cálculos estão corretos; validação específica do impacto de antecipações ainda falta. | Validar antecipações. |
| UC04 | Exclusão física | Implementado | DELETE com confirmação, log e mensagem clara quando há liquidação, antecipação ou quitação. | Avaliar exclusão lógica. |
| UC05 | Bens e veículos | Banco preparado | Tabelas e relacionamentos existem, mas não ha interface nem regras completas. | Implementar telas, validações e regras de chassi/placa. |
| UC06 | Quitação/Antecipação | Implementado (BNDES FINAME SELIC) | Tela única de antecipação e quitação, com cálculo de saldo devedor/Selic pré-confirmação, exclusão de lançamento e recálculo automático do contrato. Não suporta outras modalidades. | Validar cálculo com o financeiro e avaliar suporte a outras modalidades. |
| UC07 | Liquidação de parcelas | Implementado | Tela Liquidação: liquidação manual (ajuste gravado) e estorno, com log; parcela liquidada imutável. | Perfis para liquidar/estornar (BL-005). |
| UC08 | Atualização da Selic | Implementado | Importação sob demanda da série do BNDES (só datas novas), com recálculo e log; tabela recarregada da fonte oficial em 16/10/2026. | Agendar a importação e confirmar acesso do servidor (BL-030). |
| UC09 | Relatório Contas a Pagar | Implementado | Posição na data base (pago × projetado, Selic da data base), antecipações/quitações, filtros e exportação Excel. | Validar com o financeiro. |
| UC10 | Relatório de endividamento | Implementado (em calibração) | Fluxo de caixa na posição da data base com Financiamentos, Compra Santo Anjo, Compra JBL, Consórcios e Tributário, créditos de consórcio, Dívida Líquida e resumo do mês (variação); contratos pela data de contabilização. Conferido com a planilha de 08/2026 (diferença só nos contratos em que a planilha calcula a menor). | Validar com o financeiro (BL-033); exportação em Excel (BL-011; PDF entregue). |
| UC11 | Consulta de antecipações | Implementado | Aba Antecipação lista todas as antecipações/quitações com filtros no banco e resumo. | Validar com o financeiro. |
| UC13 | Conciliação com o ERP | Implementado | Importação do CSV do ERP com tabela temporária, prévia por situação, vínculos ERP → Nexus (inclusive grupos com rateio) e liquidação com ajuste. | Antecipações no CSV (BL-028) e tela de vínculos (BL-029). |
| UC14 | Detalhe do contrato e anexos | Implementado | Detalhe em abas (Dados, Contrato, Ficha Financeira, Histórico) com PDFs no banco, visualização na tela, anexar/baixar/excluir e log; anexos também na inclusão do contrato. | Acrescentar novas abas conforme evolução. |
| UC15 | Painel de indicadores | Implementado (em calibração) | Painel > Indicadores com saldo devedor, fluxo de pagamentos, juros, contratado e taxa média comparando Data X × Data Y, fluxo mensal e composição por empresa/banco/tipo; contratos pela data de contabilização. | Validar com o financeiro (BL-031). |
| UC16 | Consórcio | Implementado | Importação dos CSVs pago e a pagar por banco e consorciado, créditos do fechamento por competência, consultas com filtros e log. | Importar pago e a pagar todo mês. |
| UC17 | Outros pagamentos | Implementado | Lançamento de parcelas de Compra Santo Anjo, Compra JBL e Tributário, edição, exclusão, baixa e estorno, com filtros, resumo e log. | Validar com o financeiro. |
| UC12 | Autenticação de usuário | Implementado | Login único pelo portal Nexus (12/2026): o módulo responde em `/financiamento`, lê o cookie `nexus_acesso` do portal, confere o acesso em `nexus.usuario_modulos` e, sem login ou sem permissão, leva ao portal; rodapé com Início e Sair; eventos registrados no log. Perfis por aba/ação ainda não existem. | BL-034 e pendências de segurança BL-014, BL-015 e BL-017. |
| RF03.1 | Filtros de contratos | Parcial | Empresa, banco, contrato e "Somente sem anexos" (padrão `key=`, BL-020 resolvido). | Definir demais filtros (taxa, período, valor, tipo). |
| RF08 | Auditoria | Parcial | Log de auditoria grava todas as escritas e eventos de acesso (RF08.1); não há tela de consulta (RF08.2). | Definir a tela de histórico (BL-021). |
| RF10 | Autenticação e perfis | Parcial | Autenticação implementada (UC12); perfis e permissões por aba/ação não existem. | Definir matriz de perfis e permissões (BL-005). |
| RNF07 | Logs e observabilidade | Parcial | Existem mensagens de erro, mas ha exceções silenciosas e falta padrão de logs. | Definir política de logs e substituir tratamentos silenciosos. |
| RNF11 | Backup e restauração | Planejado | Não ha procedimento operacional aprovado. | Definir RTO, RPO, retenção e teste de restauração. |
| RNF15 | Identidade visual | Implementado | Mesma identidade do Nexus Extrato (DA07): logo, destaque índigo, cabeçalho padrão, menu com ícones e rodapé fixo; testado no Streamlit 1.63.0 local. | Confirmar a versão do Streamlit na imagem `fin-base:1.0` (BL-025). |

## Detalhamento por Use Case

### UC01 - Inclusão de contratos

- **Status:** Parcial.
- **Entregue:** formulario web, validação de campos, validação de valores e
  datas, persistência em `financiamento.contratos` e mensagem de resultado.
  Taxa de juros efetiva com até 6 casas decimais na tela. Data de
  contabilização obrigatória (RN28), preenchida com a emissão e validada
  (maior ou igual à emissão).
- **Pendente:** vínculo de bens e veículos e autenticação; ampliar a precisão
  de `contratos.taxa_juros_efetiva` para 6 casas (`BL-024`); edição de
  contratos (data de contabilização e dados cadastrais, `BL-032`).
- **Evidência:** `database/projection_functions.sql`,
  `src/queries/queries_contracts.py`,
  `src/views/components/modal_contracts_incluir.py` e
  `src/services/contracts.py`.
- **Próxima ação:** implementar o vínculo de bens e veículos.
- **Critério de conclusão:** formulário completo, bens vinculados, testes de
  aceite executados e erros tratados.

### UC02 - Consulta de contratos

- **Status:** Implementado.
- **Entregue:**
  - Listagem da view `financiamento.vw_controle_contratos` com ordenação por Id.
  - Filtros parametrizados: Empresa e Banco por seleção entre os cadastros
    (opção **Todos**; comparação exata pela razão social, mesmo padrão em
    Antecipação, Liquidação, Contas a Pagar e Endividamento) e Contrato
    (busca ILIKE, parcial).
  - Validação de dataframe vazio com aviso ao usuário.
  - Seleção de registro para operações (Projeção, Excluir, Novo).
- **Pendente:** tratamento de erro padronizado em caso de falha de conexão e validação de desempenho com muitos registros.
- **Evidência:** `src/views/contracts.py`, `src/services/contracts.py`, `src/repositories/contract.py` e `src/queries/queries_gerais.py`.
- **Próxima ação:** validar filtros com cenários completos (vazio, um campo, múltiplos campos) e otimizar desempenho se necessário.
- **Critério de conclusão:** filtros funcionais, testes de cenário completos, tratamento de erro consistente e desempenho aceitável.

### UC03 - Visualização de projeção

- **Status:** Parcial.
- **Entregue:** seleção de um contrato, consulta das matérialized views e
  exibição de parcela, vencimento e valor em modal.
- **Pendente:** validação específica do impacto de antecipações.
- **Evidência:** `src/views/contracts.py`,
  `src/services/contracts.py`,
  `src/queries/queries_contracts.py` e
  `src/views/components/modal_contracts_projecao.py`.
- **Próxima ação:** validar o impacto de antecipações.
- **Critério de conclusão:** cenários de antecipação validados e recursos de
  consulta implementados.

### UC04 - Exclusão física de contrato

- **Status:** Implementado com dependência de integridade.
- **Entregue:** seleção única, modal de confirmação e `DELETE` transacional.
- **Pendente:** procedimento para registros dependentes, auditoria e testes
  completos de falha de integridade.
- **Evidência:** `src/views/contracts.py`,
  `src/views/components/modal_contracts_excluir.py`,
  `src/services/contracts.py` e `src/queries/queries_contracts.py`.
- **Próxima ação:** definir o procedimento para contratos com bens ou
  antecipações.
- **Critério de conclusão:** comportamento de sucesso, cancelamento e
  bloqueio por dependências validado pelo negócio.

### UC05 - Cadastro de bens e veículos

- **Status:** Banco preparado.
- **Entregue:** tabelas `bem` e `veiculos`, chaves estrangeiras e sequências.
- **Pendente:** telas, services, queries, regras de placa/chassi, listagem,
  filtros e exclusão.
- **Evidência:** DDL do schema `financiamento` e
  `docs/architecture/database-model.md`.
- **Próxima ação:** definir fluxo de cadastro e regras de unicidade.
- **Critério de conclusão:** cadastro, vínculo, consulta, validações e testes
  disponíveis na aplicação.

### UC06 - Quitação/Antecipação de contrato

- **Status:** Implementado para contratos BNDES FINAME SELIC.
- **Entregue:** botão **Quitação/Antecipação** em Contratos (um contrato
  selecionado); modal único `modal_quitacao_antecipacao.py` para antecipação e
  quitação (`tipo_lancamento`); cálculo do saldo devedor pela parcela mais
  próxima em `projecao_parcelas` e pela Selic da data; validações RN13 e RN14;
  exclusão de lançamento na tela Antecipação (log `ANTECIPACAO_EXCLUIR`); o
  trigger `trg_projecao_antecipacao` recalcula só o contrato (DA08).
- **Pendente:** outras modalidades; validar o cálculo com o financeiro.
- **Evidência:** `src/views/contracts.py`,
  `src/views/components/modal_quitacao_antecipacao.py`,
  `src/services/quitacao_antecipacao.py`, `src/views/include_antecipation.py`,
  `src/views/components/modal_antecipacao_excluir.py`,
  `src/queries/queries_antecipacao.py`, `database/projecao_persistida.sql`.
- **Próxima ação:** avaliar suporte a outras modalidades (BL-013).
- **Critério de conclusão:** cálculo validado pelo financeiro.

### UC07 - Liquidação de parcelas

- **Status:** Implementado.
- **Entregue:** tela **Operacional > Liquidação** (filtros no mês atual,
  prefixo `fl_`); liquidação manual de uma ou mais parcelas abertas (data e
  valor pago, ajuste calculado pelo banco); estorno com motivo; tabela
  `liquidacao` com regras no banco (só estorno; exclusão e TRUNCATE
  bloqueados); log `LIQUIDACAO_INCLUIR` / `LIQUIDACAO_ESTORNAR`.
- **Pendente:** perfis para liquidar/estornar (BL-005).
- **Evidência:** `src/views/liquidacao.py`,
  `src/views/components/modal_liquidacao_manual.py`,
  `src/views/components/modal_liquidacao_estornar.py`,
  `src/services/liquidacao.py`, `src/queries/queries_liquidacao.py`,
  `database/projecao_persistida.sql`.
- **Próxima ação:** validar o uso com o financeiro.
- **Critério de conclusão:** processo mensal de baixa validado.

### UC08 - Atualização da Selic

- **Status:** Implementado (importação sob demanda).
- **Entregue:** tela **Cadastros > Selic** com a lista do que está gravado e o
  botão **Atualizar Selic (BNDES)** (série UM143; só datas posteriores à
  última; um único INSERT; recálculo uma vez por importação; log
  `SELIC_IMPORTAR`). Em 16/10/2026 a tabela foi recarregada da fonte oficial
  (as cargas manuais tinham dia e mês trocados).
- **Pendente:** agendamento automático e confirmação do acesso do servidor de
  produção ao site do BNDES (BL-030).
- **Evidência:** `src/views/selic.py`, `src/services/selic.py`,
  `src/queries/queries_selic.py`, `docs/architecture/integrations.md`.
- **Próxima ação:** testar a importação no servidor de produção.
- **Critério de conclusão:** importação recorrente sem intervenção.

### UC09 - Relatório Contas a Pagar

- **Status:** Implementado.
- **Entregue:** página **Relatórios > Contas a Pagar** (antes "Projeção de
  Pagamentos") com a posição na data base (RN24): liquidado pelo valor pago,
  projetado na Selic da data base, antecipações e quitações até a data base;
  filtros (data base hoje, vencimento no mês atual, empresa, banco, contrato,
  situação; prefixo `fcp_`); resumo por situação; exportação Excel (CSV sem
  `openpyxl`).
- **Pendente:** validação com o financeiro.
- **Evidência:** `src/views/relatorio_contas_a_pagar.py`,
  `src/services/relatorio_contas_a_pagar.py`,
  `src/queries/queries_contas_a_pagar.py` (`CTE_POSICAO_DATA_BASE`).
- **Próxima ação:** validar com o financeiro.
- **Critério de conclusão:** posições conferidas com o controle do financeiro.

### UC10 - Relatório de endividamento

- **Status:** Implementado (em calibração; selo **BETA** no menu).
- **Entregue:**
  - Fluxo de caixa (ano × mês, milhões) na posição da data base, com as
    modalidades Financiamentos (mesma regra do UC09, só contratos
    contabilizados até a data base, RN28), Compra Santo Anjo, Compra JBL
    (11/2026), Consórcios e Tributário (RN29); filtros data base e vencimentos a partir do mês
    (01/01/2026), prefixo `fe_`.
  - Saldo Acumulado por modalidade, blocos por ano, meses com parcelas
    liquidadas na cor do cabeçalho, bloco Sub Total (por modalidade e Total
    Geral) com total pago e total a pagar; créditos de consórcio e Dívida
    Líquida; temas automático/claro/escuro.
  - Gerar PDF (11/2026): impressão do navegador só do Endividamento
    Bancário (sem o resumo do mês), tema claro, A4 paisagem numa página
    (11/2026: espaços reduzidos e colunas Modalidades/Total Anual mais
    estreitas só na impressão, fonte maior).
  - Arredondamento (11/2026): totais e resumo somam o valor exato e
    arredondam em 3 casas só no resultado (Saldo Final = Total a pagar = tela
    Consórcio; a soma das células pode diferir 0,001).
  - Resumo do mês (variação, RN30): Saldo Inicial, Juros, Pgto Mês, Contrato
    Quitado, Contrato Novo e Saldo Final por modalidade, com créditos e Dívida
    Líquida; o Saldo Final bate com o Total a pagar do Sub Total.
  - Conferência com a planilha do conselho de 08/2026 (09/11/2026):
    Santo Anjo, Consórcios e Tributário iguais; Financiamentos +3,970 Mi,
    todos em três grupos de contratos Itaú (194918…, 195341/195342,
    194953/194954) em que a planilha usa principal cerca de 8,8% menor —
    os valores pagos em set/out/2026 confirmam o Nexus.
- **Pendente:** validação com o financeiro (BL-033); exportação em Excel
  (BL-011; o PDF já existe).
- **Evidência:** `src/views/relatorio_endividamento.py`,
  `src/services/relatorio_endividamento.py`,
  `src/queries/queries_relatorio_endividamento.py`
  (`CTE_MOVIMENTOS_ENDIVIDAMENTO`, `SELECT_RESUMO_ENDIVIDAMENTO`).
- **Próxima ação:** validar com o financeiro e retirar o selo BETA
  (`PAGINAS_BETA` em `src/main.py`).
- **Critério de conclusão:** posição e resumo conferidos com a planilha do
  financeiro.

### UC13 - Conciliação com o ERP

- **Status:** Implementado.
- **Entregue:** **Importar ERP** na tela Liquidação: leitura e validação do
  CSV em memória, tabela temporária por operação (DA09), prévia com as
  situações da conciliação (RN22), vínculos permanentes ERP → Nexus montados
  em lista, inclusive grupos com rateio proporcional (RN23), e confirmação
  com a conciliação refeita na mesma transação; log `CONCILIACAO_ERP` por
  lote e `VINCULO_ERP_*` por vínculo.
- **Pendente:** antecipações/quitações vindas no CSV (BL-028); tela de
  cadastro de vínculos (BL-029).
- **Evidência:** `src/views/components/modal_liquidacao_importar.py`,
  `src/services/liquidacao.py`, `src/queries/queries_liquidacao.py`.
- **Próxima ação:** usar no fechamento mensal e coletar ajustes.
- **Critério de conclusão:** conciliação mensal feita sem planilha paralela.

### UC14 - Detalhe do contrato e anexos

- **Status:** Implementado.
- **Entregue:** botão **Detalhes** em Contratos com o modal em abas (Dados,
  Contrato, Ficha Financeira, Histórico); PDFs em `anexo_contrato` e
  `anexo_ficha_financeira` (vários por contrato, até 20 MB, sem repetir o
  mesmo arquivo); visualização na tela (visualizador do navegador montado na
  página principal, pois Chrome/Edge bloqueiam PDF em iframes isolados) e
  "Abrir em nova aba"; anexar, baixar e excluir com log `ANEXO_INCLUIR` /
  `ANEXO_EXCLUIR`; colunas e filtro "Somente sem anexos" na lista.
- **Pendente:** novas abas (ex.: Projeção) conforme evolução; confirmar a
  versão do Streamlit na imagem de produção (BL-025).
- **Evidência:** `src/views/components/modal_contracts_detalhe.py`,
  `src/views/components/visualizador_pdf.py`, `src/services/anexos.py`,
  `src/queries/queries_anexos.py`, `database/contrato_anexos.sql`.
- **Próxima ação:** anexar os documentos dos contratos existentes.
- **Critério de conclusão:** todos os contratos com contrato e ficha
  anexados.

### UC11 - Consulta de antecipações

- **Status:** Implementado.
- **Entregue:**
  - Aba Operacional > **Antecipação** (antes um placeholder "em
    desenvolvimento") lista todas as antecipações e quitações de
    `financiamento.antecipacao`, com empresa e banco (razão social) e número
    do contrato obtidos por join com `contratos`, `empresas` e `bancos`.
  - Colunas: `id`, `nome_empresa`, `banco`, `numero_contrato`,
    `data_pagamento`, `valor_pago`, `tipo_lancamento`.
  - Filtros por Empresa e Banco (seleção entre os cadastros, com **Todos**),
    Contrato (busca parcial) e intervalo de Data de Pagamento (padrão: mês
    atual), aplicados no banco; `session_state` exclusivo (prefixo `fa_`).
  - Resumo abaixo da tabela: quantidade de empresas, bancos e contratos e
    total pago.
- **Pendente:** validação com o financeiro; exportação (se necessária).
- **Evidência:** `src/views/include_antecipation.py`,
  `src/services/include_antecipation.py` e `src/queries/queries_antecipacao.py`
  (`SELECT_ANTECIPACOES`).
- **Próxima ação:** validar conteúdo e filtros com o financeiro.
- **Critério de conclusão:** tela validada pelo financeiro.

### UC12 - Autenticação de usuário

- **Status:** Implementado — login único pelo portal Nexus (12/2026), sem
  perfis.
- **Entregue (12/2026, login único):**
  - Sistema publicado em `https://nexus.viacaogarcia.com.br/financiamento`
    (`baseUrlPath = "financiamento"` em `.streamlit/config.toml`; regra do
    proxy feita pelo TI); aberto pelo cartão do portal.
  - Sem tela de login própria: lê o cookie `nexus_acesso` do portal (mesmo
    nome, formato e `AUTH_SECRET`), confere no banco se o usuário está ativo,
    com senha e com acesso ao módulo (`nexus.usuario_modulos`,
    `financiamento`) e registra `LOGIN` (`origem: cookie`).
  - Sem login, com o login vencido, sem permissão ou com o banco
    indisponível: leva o navegador ao portal (`PORTAL_URL`, padrão `/`), sem
    apagar o cookie (sem permissão, o cartão aparece "Sem permissão" no
    portal).
  - Rodapé da barra lateral com **Início** (volta ao portal, ainda logado) e
    **Sair** (registra `LOGOUT`, apaga o `nexus_acesso` e leva ao portal:
    encerra o login em todos os módulos), lado a lado no padrão do Extrato.
  - Sessão: renovação do cookie a cada 5 min (30 min deslizantes), com nova
    conferência no banco; usuário bloqueado, sem acesso ou com senha
    resetada: `SESSAO_ENCERRADA` e volta ao portal.
  - Primeiro acesso, cadastro de senha e falhas de login ficam no portal
    (log `nexus.log_auditoria`); o código do login próprio foi removido.
- **Histórico:** até 11/2026 em `financiamento.usuarios`; em 11/2026 login
  próprio pelo `nexus.usuarios` (`database/usuarios_nexus.sql`: senha
  copiada, FK do log para `nexus.usuarios` com `NOT VALID`), com cookie
  `nexus_sessao` e porta 8502.
- **Pendente:** perfis e permissões (RF10.4), pendências de segurança
  BL-014, BL-015 e BL-017, e o fechamento do acesso direto (BL-034).
- **Evidência:** `.streamlit/config.toml`, `src/main.py`,
  `src/views/login.py`, `src/services/login.py`,
  `src/queries/queries_login.py`, `src/repositories/login.py`,
  `src/config/settings.py`, `database/usuarios_nexus.sql` e
  `database/usuarios.sql`.
- **Próxima ação:** BL-034 (redirecionamento do endereço antigo e remoção da
  porta 8502) e BL-014 (remover `.env` do Git e rotacionar segredos).
- **Critério de conclusão:** pendências de segurança resolvidas, perfis
  implementados e acesso só pelo portal, via HTTPS.

### UC15 - Painel de indicadores

- **Status:** Implementado.
- **Entregue:** grupo **Painel** no topo do menu com a tela Indicadores;
  filtros por ano — Data base (ano atual), Data X (ano anterior) e Data Y
  (ano atual) —, empresa e banco (prefixo `fi_`); cinco cartões de Y comparados a X
  (saldo devedor, fluxo de pagamentos, juros no período, contratado no
  período, taxa média ponderada); gráfico do fluxo de pagamentos por mês
  (X × Y) e composição do fluxo por empresa, banco ou tipo de
  contrato. Fluxo do período conferido com Contas a Pagar (mesmo valor).
  Contratos considerados pela data de contabilização (RN28), inclusive no
  "Contratado no período". Selo **BETA** no menu (em calibração). É a
  página inicial após o login (desde 09/11/2026; antes era Contratos).
  Período de cada lado = ano inteiro, ou até o dia/mês de hoje quando X ou Y
  é o ano atual; posição de X deslocada pela diferença de anos; legenda com
  as datas usadas.
- **Pendente:** validação dos indicadores pelo financeiro; enquanto as
  liquidações de 03/2026 em diante não forem importadas do ERP, o fluxo desses
  meses usa o valor projetado.
- **Evidência:** `src/views/indicadores.py`, `src/services/indicadores.py`,
  `src/queries/queries_indicadores.py`, `src/main.py`.
- **Próxima ação:** validar com o financeiro (BL-031).
- **Critério de conclusão:** indicadores conferidos com os controles do
  financeiro.

### UC16 - Consórcio

- **Status:** Implementado.
- **Entregue:** tela **Operacional > Consórcio** com as abas Pago, A pagar e
  Créditos (filtros com prefixo `fco_`); **Importar pago** e **Importar a
  pagar** (CSV `;` no formato brasileiro, um arquivo por banco e consorciado,
  prévia do que será substituído, gravação numa única transação, RN32);
  **Créditos** por competência (inclui ou atualiza); log
  `CONSORCIO_IMPORTAR_PAGO`, `CONSORCIO_IMPORTAR_A_PAGAR` e
  `CONSORCIO_CREDITO_SALVAR`. Os dados alimentam a modalidade Consórcios e os
  créditos do Endividamento (RN29).
- **Pendente:** rotina mensal de importação (pago e a pagar de cada banco e
  consorciado).
- **Evidência:** `src/views/consorcio.py`,
  `src/views/components/modal_consorcio_importar.py`,
  `src/views/components/modal_consorcio_credito.py`,
  `src/services/consorcio.py`, `src/queries/queries_consorcio.py`,
  `database/consorcio_outros_pagamentos.sql`.
- **Próxima ação:** importar os meses seguintes a 08/2026.
- **Critério de conclusão:** consórcios do Endividamento conferidos com a
  planilha do financeiro em mais de um fechamento.

### UC17 - Outros pagamentos

- **Status:** Implementado.
- **Entregue:** tela **Operacional > Outros Pagamentos** (filtros modalidade,
  vencimento no ano atual e situação, prefixo `fop_`; resumo de parcelas,
  lançado, pago e em aberto); **Incluir** uma ou várias parcelas mensais com
  prévia editável (parcela já paga pode entrar com a baixa); **Editar** e
  **Excluir** parcelas em aberto; **Baixar** (data e valor pago) e
  **Estornar** (RN31); log `OUTRO_PAGAMENTO_*` por parcela. Modalidades
  Compra Santo Anjo, Compra JBL (11/2026) e Tributário.
- **Pendente:** validação com o financeiro.
- **Evidência:** `src/views/outros_pagamentos.py`,
  `src/views/components/modal_outros_pagamentos_incluir.py`,
  `src/views/components/modal_outros_pagamentos_baixar.py`,
  `src/services/outros_pagamentos.py`,
  `src/queries/queries_outros_pagamentos.py`,
  `database/consorcio_outros_pagamentos.sql`.
- **Próxima ação:** manter as baixas mensais.
- **Critério de conclusão:** Compra Santo Anjo, Compra JBL e Tributário do Endividamento
  conferidos com a planilha do financeiro.

### RF08.1 - Log de auditoria

- **Status:** Implementado.
- **Entregue:**
  - Tabela `financiamento.log_auditoria` (usuário, data/hora, ação,
    entidade, registro, sucesso, detalhes JSON, IP), somente inserção:
    triggers bloqueiam UPDATE, DELETE e TRUNCATE.
  - `services/log.py` com `registrar_log` (na mesma transação da operação)
    e `registrar_log_falha` (transação própria, sem esconder o erro original).
  - Ações registradas: `LOGIN`, `LOGIN_FALHA`, `LOGOUT`, `SESSAO_ENCERRADA`,
    `CADASTRO_SENHA`, `CONTRATO_INCLUIR`, `CONTRATO_EXCLUIR` (com cópia do
    contrato excluído via `DELETE ... RETURNING *`), `ANTECIPACAO_INCLUIR`,
    `QUITACAO_INCLUIR` e as demais ações do catálogo (DA06), inclusive
    `CONSORCIO_*` e `OUTRO_PAGAMENTO_*`.
  - Validado em banco de desenvolvimento dentro de transação desfeita
    (sucessos, falhas de integridade e bloqueio de UPDATE/DELETE).
- **Pendente:** tela de consulta (RF08.2/BL-021), política de retenção e
  usuário de banco somente-inserção (BL-022).
- **Evidência:** `src/services/log.py`, `src/queries/queries_log.py`,
  `src/repositories/log.py`, `src/services/contracts.py`,
  `src/services/liquidacao_antecipacao.py`, `src/services/login.py` e
  `database/log_auditoria.sql`.
- **Próxima ação:** definir a tela de histórico.
- **Critério de conclusão:** histórico consultável na interface e política
  de retenção aprovada.

## Backlog rastreável

| ID | Pendência | Impacto | Depende de | Status |
| --- | --- | --- | --- | --- |
| BL-001 | Definir e implementar vínculo de bens e veículos. | Alto | Regras de chassi e placa | Aberto |
| BL-002 | Implementar registro de antecipação na interface. | Alto | Validação financeira | Concluído (UC06) |
| BL-003 | Validar cálculos SELIC e TFC com massa conhecida. | Alto | Dados de teste aprovados | Aberto |
| BL-004 | Definir e implementar liquidação total/parcial. | Alto | Modelo de dados | Concluído (quitação no UC06; liquidação de parcelas no UC07) |
| BL-005 | Implementar perfis e permissões por aba e ação (autenticação já entregue em UC12). | Alto | Matriz de permissões | Aberto |
| BL-006 | Implementar filtros de contratos e veículos. | Médio | Campos e critérios de busca | Aberto |
| BL-007 | Definir auditoria. | Alto | Eventos obrigatórios | Concluído (RF08.1 — `log_auditoria`) |
| BL-008 | Definir integração da Selic. | Alto | Fonte oficial | Concluído (BNDES UM143, UC08) |
| BL-009 | Criar política de backup e restauração. | Alto | Infraestrutura | Aberto |
| BL-010 | Documentar a view `vw_agrupamento_projecao` no DDL versionado e definir a exportação da tela de Projeção de Pagamentos (filtros já entregues). | Médio | Acesso ao banco para extrair a definição da view | Concluído (view removida; Contas a Pagar com exportação) |
| BL-011 | Adicionar filtros (ano, modalidade) e download/exportação à tela de Relatórios > Endividamento. | Médio | Especificação dos filtros aprovada pelo financeiro | Parcial (filtros e PDF pela impressão do navegador entregues; exportação em Excel pendente) |
| BL-032 | Tela de edição de contratos (botão Editar em Contratos): só campos que não afetam a projeção — empresa, banco, número, data de contabilização e débito em conta —, validação contabilização ≥ emissão e log `CONTRATO_ALTERAR` (antes/depois). Hoje a data de contabilização só muda por SQL, sem log (em 09/11/2026 os 13 contratos de 2026 foram para 30/09/2026 por SQL). | Médio | — | Aberto |
| BL-033 | Validar com o financeiro o Endividamento (modalidades, créditos, Dívida Líquida) e o resumo do mês; avisar que a planilha subestima os contratos Itaú 194918…, 195341/195342 e 194953/194954; retirar o selo BETA de Endividamento e Indicadores após a validação. | Médio | Disponibilidade do financeiro | Aberto |
| BL-012 | Sincronizar no DDL versionado a trigger `trg_after_insert_antecipacao` (`AFTER INSERT` em `financiamento.antecipacao`, aciona `refresh_views_contratos()`) e as colunas `tipo_lancamento`/`data_compensacao`. | Médio | Acesso ao banco para extrair a definição da trigger | Concluído |
| BL-013 | Avaliar suporte, em UC06, a contratos de modalidades além de BNDES FINAME SELIC (hoje o cálculo de saldo devedor só atende essa modalidade). | Médio | Definição de regra de cálculo para as demais modalidades | Aberto |
| BL-014 | **Segurança:** remover `.env` do Git (`git rm --cached` + `.gitignore`), criar `.dockerignore` (hoje `.env` e `.git` vão para a imagem), **trocar a senha do banco** (já está no histórico do repositório remoto) e gerar novo `AUTH_SECRET`. Com o `AUTH_SECRET` exposto, é possível fabricar cookie de login de qualquer usuário. | Crítico | Acesso ao banco e ao servidor Git | Aberto |
| BL-015 | **Segurança:** incluir `Secure` no cookie `nexus_acesso` (junto com o portal). O acesso pelo portal já é HTTPS (12/2026); falta fechar o acesso direto pela porta 8502 (BL-034). | Alto | Portal (mesma alteração) | Parcial |
| BL-016 | **Segurança:** limitar tentativas de login (ex.: 5 falhas em 15 min bloqueiam). Desde 12/2026 o login é do portal: a pendência passou para o `nexus_portal`. | Alto | — | Transferido ao portal |
| BL-017 | **Segurança:** invalidar cookies antigos ao trocar senha, bloquear ou clicar em Sair (versão de sessão no token) e definir tempo máximo absoluto de sessão. | Médio | Coluna nova em `usuarios` | Aberto |
| BL-018 | **Segurança:** avaliar scrypt N=2^15 (135 ms, 32 MiB) com rehash no login; igualar o tempo de resposta do caso "senha não cadastrada"; avaliar bloqueio de senhas óbvias. Desde 12/2026 o login e o cadastro de senha são do portal: a pendência passou para o `nexus_portal`. | Baixo | — | Transferido ao portal |
| BL-019 | Sincronizar `database/ddl_financiamento.sql` com as tabelas `usuarios` e `log_auditoria`, a função `log_auditoria_imutavel` e seus triggers, as tabelas de consórcio e outros pagamentos (`consorcio_outros_pagamentos.sql`) e a coluna `contratos.data_contabilizacao` (`data_contabilizacao.sql`) (os objetos da projeção persistida estão em `database/projecao_persistida.sql`). | Médio | Extração do DDL do banco | Aberto |
| BL-020 | Corrigir os filtros de `views/contracts.py`: usam `value=st.session_state...`, o que descarta a primeira alteração do usuário (mesmo bug corrigido em Projeção de Pagamentos com `key` própria). | Médio | — | Concluído (UC14) |
| BL-021 | Tela de consulta do histórico de operações (RF08.2) a partir de `log_auditoria`. | Médio | Perfis (acesso restrito) | Aberto |
| BL-022 | Definir retenção do log de auditoria e avaliar usuário de banco da aplicação apenas com INSERT no log (hoje `fin` é dono da tabela e poderia remover o trigger). | Médio | Administração do PostgreSQL | Aberto |
| BL-023 | Exibir mensagem clara ao tentar excluir contrato com antecipação (hoje "Erro ao excluir contrato!"; o motivo só fica no log). | Baixo | — | Concluído (UC04) |
| BL-024 | Ampliar `financiamento.contratos.taxa_juros_efetiva` de `numeric(10, 5)` para 6 casas decimais (script versionado em `database/` + DDL), alinhando a gravação com a tela e a projeção temporária, que já usam 6 casas. Verificar views dependentes antes do `ALTER COLUMN TYPE` (as MVs foram removidas). | Médio | Acesso ao banco de desenvolvimento | Aberto |
| BL-025 | Confirmar que a imagem `fin-base:1.0` tem Streamlit 1.63.0 (o CSS da identidade visual, DA07, depende da estrutura interna dessa versão); se não tiver, atualizar a imagem base ou fixar `streamlit==1.63.0`. | Médio | Acesso ao servidor Docker | Aberto |
| BL-026 | Limpeza final no banco: remover o schema `financiamento_base` (cópias da migração e backup da Selic) e a view sem uso `vw_agrupamento_projecao_parcelas`; avaliar remoção das liquidações de teste estornadas. | Baixo | Aprovação | Aberto |
| BL-027 | Corrigir os bugs herdados das MVs na projeção: TFC ignora antecipação/quitação; SELIC considera uma única antecipação por contrato; parcela do mesmo dia da quitação é cancelada; unificar `projetar_contrato_*` (prévia da inclusão) com `calcular_projecao_contrato`. | Médio | Validação do financeiro | Aberto |
| BL-028 | Tratar antecipações e quitações que venham no CSV do ERP (hoje entram na soma da chave e aparecem como Diferença). | Médio | Regra para identificá-las no relatório | Aberto |
| BL-029 | Tela de cadastro dos vínculos ERP → Nexus (listar, buscar, incluir, remover) fora da importação. | Baixo | — | Aberto |
| BL-031 | Validar com o financeiro os indicadores do Painel (UC15): definição de saldo devedor (só parcelas a vencer), fluxo de pagamentos e comparação Data X × Data Y. | Médio | Disponibilidade do financeiro | Aberto |
| BL-030 | Agendar a importação da Selic e confirmar o acesso do servidor de produção a `www.bndes.gov.br`. | Médio | Infraestrutura | Aberto |
| BL-034 | **Login único (UC12):** confirmar com o TI o redirecionamento (301) do endereço antigo para `https://nexus.viacaogarcia.com.br/financiamento`; algumas semanas depois, retirar `ports: "8502:8502"` do `docker-compose.yml` e desligar o acesso direto (só pelo proxy, com HTTPS). | Médio | TI | Aberto |

## Regra de atualização

Toda nova funcionalidade deve atualizar este documento junto com o requisito,
Use Case, matriz de rastreabilidade, testes e roadmap. Não usar apenas o termo
"parcial" sem registrar o que foi entregue, o que falta e como concluir.
