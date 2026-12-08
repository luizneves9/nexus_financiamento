# Decisões Arquiteturais

## DA01 - PostgreSQL como motor financeiro

**Status:** Aceita
**Decisão:** Funções, triggers e views do PostgreSQL são responsáveis pelos
cálculos financeiros. Desde a DA08 a projeção é gravada em tabela
(`projecao_parcelas`), recalculada por contrato pelas funções do banco.
**Motivo:** Centralizar fórmulas, calendário, Selic e arredondamentos em uma
única fonte de verdade.
**Consequência:** Alterações no cálculo exigem versionamento e testes no banco.

## DA02 - Exclusão física inicial

**Status:** Aceita
**Decisão:** A primeira versão utiliza exclusão física de contratos.
**Motivo:** E o comportamento atualmente implementado e ainda não existe
política aprovada de exclusão lógica.
**Consequência:** Integridade referencial pode impedir a exclusão e histórico
precisa ser tratado em evolução futura.

## DA05 - Projeção temporária por função PostgreSQL

**Status:** Aceita
**Decisão:** A projeção acionada durante a inclusão será executada por uma
função PostgreSQL que receberá os parâmetros do contrato e retornará o cálculo
final sem persistir o contrato.
**Motivo:** Manter o cálculo financeiro no banco e evitar efeitos colaterais de
uma inserção seguida de rollback.
**Consequência:** A função deverá possuir contrato de entrada e saída, testes
próprios e alinhamento com a regra de cálculo da projeção persistida
(`calcular_projecao_contrato`, DA08). Unificar as duas está no backlog.

## DA03 - API da Selic posterior

**Status:** Substituída pela DA11
**Decisão original:** A integração automática da Selic seria desenvolvida
posteriormente; até lá os dados eram carregados manualmente no banco.

## DA04 - Autenticação própria com sessão em cookie assinado

**Status:** Aceita (autenticação implementada; perfis planejados para a versão 1.0). Desde 12/2026 o login é único, pelo portal Nexus (ver "Login único pelo portal" abaixo).
**Decisão:** A autenticação é feita pela própria aplicação, sem provedor
externo:

- usuários no cadastro único do Sistema Nexus, `nexus.usuarios` (schema do
  repositório `nexus_portal`, banco `fin`), com acesso ao módulo em
  `nexus.usuario_modulos` (`modulo = 'financiamento'`); criados sem senha
  pela tela Administração do portal, e o próprio usuário cadastra a senha no
  primeiro acesso, no portal (a senha vale para o portal e todos os módulos). Até
  11/2026 os usuários ficavam em `financiamento.usuarios`
  (`database/usuarios.sql`, mantida só para consulta e volta atrás); a FK de
  `log_auditoria.id_usuario` passou a `nexus.usuarios(id)` com `NOT VALID`,
  e os logs anteriores guardam o id antigo (vale a coluna `usuario`) —
  `database/usuarios_nexus.sql`;
- senha armazenada somente como hash `scrypt` (biblioteca padrão do Python,
  `hashlib.scrypt`, N=2^14, r=8, p=1, salt aleatório de 16 bytes), no formato
  `scrypt$n$r$p$salt$hash` — os parâmetros ficam gravados, permitindo
  aumentá-los depois sem invalidar senhas;
- sessão mantida por cookie `nexus_acesso` (até 12/2026, `nexus_sessao`)
  com usuário e expiração assinados por HMAC-SHA256 com a chave
  `AUTH_SECRET` (variável de ambiente, a mesma do portal), válido por 30
  minutos deslizantes; o cookie é gravado via JavaScript
  (`st.html(..., unsafe_allow_javascript=True)`) e lido por
  `st.context.cookies`, pois o Streamlit não grava cookies nativamente;
- sem login, a navegação registra apenas a página de login, que leva o
  navegador ao portal.

**Login único pelo portal (12/2026):** o Financiamento responde em
`https://nexus.viacaogarcia.com.br/financiamento` (`baseUrlPath`), no mesmo
domínio do portal, e não tem mais tela de login nem cadastro de senha. O
portal faz o login e grava o cookie `nexus_acesso` em `path=/`; o módulo lê
esse cookie com o mesmo `AUTH_SECRET`, confere a permissão em
`nexus.usuario_modulos` e o renova. Sem login ou sem permissão, leva o
navegador ao portal (`PORTAL_URL`, padrão `/`); **Sair** apaga o cookie e
encerra o login em todos os módulos. Motivo: um único login e um único
cadastro de senha para o Sistema Nexus, administrados no portal.

**Motivo:** A imagem base `fin-base:1.0` não traz bibliotecas de hash
(bcrypt/argon2) nem de cookies, e o controle de usuários é interno e de baixo
volume.
**Consequência:** O cookie não pode ser `HttpOnly` (gravado por JS) e um
cookie copiado vale até expirar; o vazamento do `AUTH_SECRET` permite forjar
login no portal e em todos os módulos que usam o mesmo `AUTH_SECRET`.
Pendências registradas em BL-014 a BL-018 (BL-016 e BL-018 transferidas ao
portal). Perfis e permissões
(RF10.4) continuam planejados para a versão 1.0.

## DA06 - Log de auditoria no banco, na mesma transação e somente inserção

**Status:** Aceita
**Decisão:** Toda operação de escrita e todo evento de acesso são registrados
em `financiamento.log_auditoria` por `services/log.py`:

- escritas gravam o log **na mesma transação** da operação
  (`registrar_log(..., conn=conn)`): sem log, sem operação;
- falhas são gravadas em transação própria (`registrar_log_falha`), com
  `sucesso = false` e o erro, sem esconder a mensagem original ao usuário;
- inclusões usam `RETURNING id` e exclusões `DELETE ... RETURNING *`, guardando
  a cópia do registro excluído em `detalhes` (jsonb);
- a tabela é somente inserção: triggers bloqueiam UPDATE, DELETE e TRUNCATE;
- consultas e relatórios somente leitura não são registrados;
- senha, hash, token e segredos nunca vão para o log.

Ações do catálogo: `LOGIN`, `LOGIN_FALHA`, `LOGOUT`, `SESSAO_ENCERRADA`,
`CADASTRO_SENHA` (`LOGIN_FALHA` e `CADASTRO_SENHA` só até 12/2026: depois
do login único vão para o log do portal), `CONTRATO_INCLUIR`, `CONTRATO_EXCLUIR`,
`ANTECIPACAO_INCLUIR`, `QUITACAO_INCLUIR`, `ANTECIPACAO_EXCLUIR`,
`LIQUIDACAO_INCLUIR`, `LIQUIDACAO_ESTORNAR`, `CONCILIACAO_ERP` (um registro
por lote), `VINCULO_ERP_INCLUIR`, `VINCULO_ERP_EXCLUIR`, `SELIC_IMPORTAR`, `ANEXO_INCLUIR`, `ANEXO_EXCLUIR`,
`CONSORCIO_IMPORTAR_PAGO`, `CONSORCIO_IMPORTAR_A_PAGAR`,
`CONSORCIO_CREDITO_SALVAR`, `OUTRO_PAGAMENTO_INCLUIR`,
`OUTRO_PAGAMENTO_ALTERAR`, `OUTRO_PAGAMENTO_EXCLUIR`,
`OUTRO_PAGAMENTO_BAIXAR`, `OUTRO_PAGAMENTO_ESTORNAR`
(e, com os perfis, `ACESSO_NEGADO`). O recálculo automático da projeção não
gera log próprio (é consequência de uma ação já registrada).

**Motivo:** Rastrear quem fez o quê, quando e com qual resultado (RNF08),
inclusive o conteúdo de registros excluídos fisicamente (DA02), garantindo
que nenhuma operação fique sem registro.
**Consequência:** Toda funcionalidade nova deve avaliar a necessidade de log
(regra registrada no `CLAUDE.md`). Como não há banco de testes, testes de
escrita devem rodar em blocos que se desfazem sozinhos (ex.: `DO` terminado
por `RAISE EXCEPTION`), pois o log não pode ser apagado. O usuário `fin` é dono da tabela e poderia remover o trigger;
retenção e usuário somente-inserção estão em BL-022.

## DA07 - Identidade visual compartilhada com o Nexus Extrato

**Status:** Aceita
**Decisão:** A interface segue a mesma identidade visual do Nexus Extrato,
aplicada só na camada de apresentação, sem alterar regras, banco ou
autenticação:

- `.streamlit/config.toml` na raiz define apenas a cor de destaque
  (`primaryColor = "#6366F1"`) nos temas claro e escuro; o usuário continua
  trocando o tema em ⋮ > Settings;
- `src/main.py` aplica, depois do login, o ícone da aba, o About, a logo no
  menu lateral (`src/assets/`), o CSS geral (realce índigo em botões, links
  e campos; recuo do menu) e o rodapé fixo com usuário e **Sair**; os grupos
  do menu têm ícone Material e começam recolhidos, menos o da página atual;
- componentes em `src/views/components/`: `cabecalho.py` (título de toda
  tela, com o ícone do grupo do menu), `botao_principal.py` (estilo de
  `type='primary'`, usado só na ação principal: Entrar/Cadastrar senha e
  Confirmar dos modais) e `cartao_clicavel.py` (para telas em cartões);
- a barra do topo roda em `--client.toolbarMode=viewer` (sem Deploy e opções
  de desenvolvedor).

**Motivo:** Padronizar a experiência entre os sistemas Nexus do Grupo GBS e
remover estilos fixos por tela (ex.: cinza `#666`, pouco legível no tema
escuro).
**Consequência:** Os seletores CSS dependem da estrutura interna do Streamlit
1.63.0; atualizar o Streamlit exige revalidar o visual. O Streamlit deve ser
executado a partir da raiz do repositório para ler o `config.toml` (local e
Docker). Confirmar a versão da imagem `fin-base:1.0` está em BL-025.

## DA08 - Projeção persistida por contrato (substitui as materialized views)

**Status:** Aceita (implantada em 15-16/10/2026)
**Decisão:** A projeção deixa de ser calculada pelas materialized views
`mv_projecao_moeda`, `mv_projecao_moeda_final` e `mv_projecao_tfc` (removidas)
e passa a ser gravada em `projecao_parcelas` (uma linha por parcela, chave
estável `(id_contrato, parcela)`) com controle em `projecao_controle`:

- `calcular_projecao_contrato(id, data_base opcional)` calcula um contrato com
  a mesma regra das antigas MVs (validada com diferença zero na migração);
- `recalcular_projecao_contrato(id, motivo)` grava o resultado, nunca altera
  parcelas LIQUIDADAS e marca como `CANCELADA_QUITACAO` as parcelas depois da
  quitação (em vez de excluí-las);
- triggers por linha recalculam só o contrato afetado na inclusão de contrato,
  na alteração de um campo de contrato usado no cálculo (desde 09/11/2026,
  DA13) e na inclusão/alteração/exclusão de antecipação; a inclusão de Selic
  recalcula, uma vez por comando, os contratos com parcelas abertas afetadas.

**Motivo:** O refresh das MVs recalculava toda a base a cada inclusão, não
acompanhava exclusões nem a Selic e não tinha chave estável para vincular
pagamentos.
**Consequência:** Estrutura documentada em `database/projecao_persistida.sql`.
Os bugs herdados das MVs (TFC sem antecipação, uma antecipação por contrato,
parcela do dia da quitação) foram reproduzidos de propósito e estão no backlog.

## DA09 - Liquidação e conciliação com o ERP sem guardar o relatório

**Status:** Aceita
**Decisão:** A baixa de parcelas fica em `liquidacao` (manual ou por
conciliação), com `valor_ajuste = valor_pago - valor_projetado` calculado pelo
banco; a parcela liquidada não é alterada pelo recálculo; liquidação só pode
ser estornada (exclusão e TRUNCATE bloqueados). O CSV do ERP é lido em memória
e carregado numa tabela temporária (`ON COMMIT DROP`) a cada prévia (transação
desfeita) e na confirmação (conciliação refeita na mesma transação); só as
liquidações são gravadas. Códigos do ERP diferentes do número do contrato são
resolvidos por `contrato_erp_vinculo` (um código pode formar um grupo de
contratos, com rateio proporcional do valor pago).
**Motivo:** A reexecução do Streamlit pode trocar a conexão do pool, o que
impede manter uma tabela temporária entre interações; o relatório do ERP não
precisa ser guardado além do que vira liquidação.
**Consequência:** Linhas não identificadas e não pagas existem só na prévia; o
resumo do lote fica no log `CONCILIACAO_ERP`.

## DA10 - Posição na data base nos relatórios

**Status:** Aceita
**Decisão:** Contas a Pagar e Endividamento usam a mesma regra
(`CTE_POSICAO_DATA_BASE`): parcela liquidada até a data base vale o valor
pago; as demais valem o valor projetado, refeito com a Selic conhecida até a
data base; antecipações e quitações pagas depois da data base não entram, e os
contratos que as têm são recalculados como estavam na data base.
**Motivo:** Permitir consultar posições passadas sem usar informação que não
existia naquela data.
**Consequência:** O recálculo pela data base acontece só na consulta; a tabela
`projecao_parcelas` continua guardando a projeção atual.

## DA11 - Selic oficial do BNDES

**Status:** Aceita (substitui a DA03)
**Decisão:** A Selic (fator UM143) é importada de
`https://www.bndes.gov.br/Moedas/um143.txt` pela tela Cadastros > Selic, com
um único INSERT apenas das datas posteriores à última gravada (o recálculo da
projeção roda uma vez por importação).
**Motivo:** As cargas manuais por planilha gravaram datas com dia e mês
trocados; a série oficial publica inclusive o dia seguinte.
**Consequência:** O servidor precisa de acesso a `www.bndes.gov.br`; datas
antigas ausentes não são importadas automaticamente (são apenas informadas).

## DA12 - Anexos (PDF) no banco e visualização na página

**Status:** Aceita
**Decisão:** Os PDFs do contrato e da ficha financeira são gravados no banco
(`bytea`), uma tabela por tipo (`anexo_contrato`, `anexo_ficha_financeira`),
com hash SHA-256 para não repetir o arquivo e limite de 20 MB. As listas nunca
leem o conteúdo. A visualização usa o visualizador nativo do navegador, num
iframe criado por JavaScript na própria página (`st.html`), porque o Chrome e
o Edge bloqueiam o visualizador de PDF em iframes isolados (`st.iframe`,
componentes) e o `st.html` remove iframes estáticos.
**Motivo:** Centralizar os documentos no sistema e no backup do banco.
**Consequência:** O banco e os backups crescem com os PDFs; o detalhe do
contrato depende de `st.html(..., unsafe_allow_javascript=True)` (Streamlit
recente, BL-025).

## DA13 - Data de contabilização do contrato, separada da projeção

**Status:** Aceita (aplicada em 09/11/2026, `database/data_contabilizacao.sql`)
**Decisão:** `contratos.data_contabilizacao` (obrigatória, maior ou igual à
emissão) define a partir de quando o contrato entra no Endividamento e no
Painel de Indicadores, no lugar da data de emissão. Os contratos existentes
receberam a data de emissão. O trigger `trg_projecao_contratos` passou a ser
`AFTER INSERT OR UPDATE OF` apenas das colunas usadas por
`calcular_projecao_contrato` (`tipo_contrato`, `valor_financiado`,
`taxa_juros_efetiva`, `prazo_carencia`, `prazo_final`, `carencia_pagamento`,
`registro_cobranca`, `data_bndes`, `data_referencia`, `selic`).
**Motivo:** A contabilização pode acontecer meses depois da emissão (ex.: os
contratos de jun–ago/2026 entraram na planilha do conselho só em 09/2026), e
alterar essa data não pode mexer na projeção; antes, qualquer UPDATE em
`contratos` recalculava o contrato.
**Consequência:** Alterar a data de contabilização, empresa, banco, número ou
débito em conta não recalcula a projeção. `data_referencia` e `selic` continuam
calculadas só na inclusão (triggers BEFORE INSERT), por isso data de emissão e
data BNDES não devem ser editadas depois. A tela de edição está em BL-032.

## DA14 - Modalidades do endividamento fora da projeção

**Status:** Aceita
**Decisão:** Consórcios e outros pagamentos (Compra Santo Anjo, Compra JBL, Tributário)
não têm cálculo no Nexus: os consórcios vêm dos CSVs dos bancos (pago pelo
histórico de pagamentos; a pagar como foto por competência, banco e
consorciado) e os créditos do fechamento são lançados por competência; Compra
Santo Anjo, Compra JBL e Tributário são parcelas lançadas manualmente com baixa
e estorno (`database/consorcio_outros_pagamentos.sql`; Compra JBL incluída em
11/2026). O Endividamento junta as cinco
modalidades num trecho SQL comum (`CTE_MOVIMENTOS_ENDIVIDAMENTO`), usado pelo
relatório e pelo resumo do mês.
**Motivo:** As administradoras de consórcio já calculam reajuste e parcelas;
as demais modalidades não têm regra de cálculo a reproduzir.
**Consequência:** A posição dessas modalidades depende das importações e
baixas mensais (UC16, UC17); o a pagar de consórcio usa a última competência
importada até o mês da data base.
