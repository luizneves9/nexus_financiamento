# Estratégia de Testes

## Objetivo

Validar regras de negócio, cálculos financeiros, integridade dos dados e
fluxos da aplicação antes da promocao para ambientes superiores.

## Níveis

### Testes unitarios

Validar funções Python de validação, transformação de valores, seleção de
registros e tratamento de estados da interface.

### Testes de integração

Validar services, repositories, queries, conexão SQLAlchemy e transacoes com
um PostgreSQL de teste contendo o schema `financiamento`.

### Testes de banco

Validar funções, triggers, views, matérialized views, chaves estrangeiras,
unicidades, dias úteis, feriados, Selic, carência e antecipação.

### Testes de aceitação

Executar os fluxos dos Use Cases com um usuário do setor financeiro e dados
representativos, verificando resultado funcional e mensagens.

## Cenários prioritários

| ID | Cenario | Resultado esperado |
| --- | --- | --- |
| T01 | Incluir contrato válido | Contrato persistido e projeção disponível. |
| T01.1 | Projetar contrato antes da inclusão | Projeção exibida no mesmo modal sem persistir contrato. |
| T02 | Campo obrigatório ausente | Inclusão rejeitada com mensagem. |
| T03 | Valor, taxa ou prazo inválido | Inclusão rejeitada. |
| T04 | Datas fora de ordem | Inclusão rejeitada. |
| T05 | Numero de contrato repetido | Banco rejeita a operação. |
| T06 | Consultar contratos | View retorna dados esperados. |
| T07 | Visualizar projeção | Parcelas e valores são apresentados. |
| T07.1 | Comparar projeção do UC03 com o MV | Parcelas, datas e valores seguem o mesmo cálculo e arredondamento do PostgreSQL. |
| T07.2 | Projeção sem parcelas | Sistema informa que a projeção não foi encontrada. |
| T07.3 | Falha na consulta da projeção | Sistema informa o erro sem abrir modal vazia. |
| T08 | Excluir contrato sem dependências | Registro removido. |
| T09 | Excluir contrato com dependências | Integridade impede ou procedimento trata o caso. |
| T10 | Selic e feriado | Dias e valores seguem o calendário cadastrado. |
| T11 | Registrar antecipação | Selic e valor em moeda são calculados. |
| T12 | Falha de banco | Operação não e confirmada e erro e informado. |
| T13 | Banco indisponível durante inclusão | Mensagem funcional exibida e contrato não persistido. |
| T14 | Falha na projeção temporária | Mensagem funcional exibida e formulário permanece disponível. |
| T15 | Filtrar Contas a Pagar (cada filtro, combinados, Vcto só de/só até) | Tabela e resumo refletem os filtros; filtro mantido ao trocar de aba; alterar/limpar um filtro aplica na primeira tentativa. |
| T16 | Filtrar Antecipações | Tabela e resumo refletem os filtros; Pagamento de/até começa no mês atual (validado contra o banco: 19 lançamentos sem filtro). |
| T30 | Painel de indicadores | Fluxo do período igual ao total considerado de Contas a Pagar (mesmos filtros e data base); ano anterior com período e data base recuados; "sem base" quando o ano anterior é zero; trocar o agrupamento não consulta o banco; cartões e gráficos alinhados. |
| T29 | Filtros Empresa/Banco por seleção (Contratos, Antecipação, Liquidação, Contas a Pagar, Endividamento) | Opções = cadastros + **Todos**; Todos não filtra; escolha filtra pela razão social exata; filtro mantido ao trocar de aba. |
| T17 | Acesso sem login (aba anônima em `/financiamento`) | Leva ao login do portal; nenhuma tela do Financiamento é exibida. |
| T18 | Entrada pelo portal | Logado no portal, o cartão Financiamento (ou `/financiamento` direto) abre já logado; `LOGIN` com `origem: cookie` no log. Usuário sem acesso ao módulo volta ao portal, com o cartão "Sem permissão". (Login com senha e primeiro acesso: testes do portal.) |
| T19 | Sessão, Início e Sair | Fechar e reabrir o navegador em até 30 min entra direto; **Início** volta ao portal logado; **Sair** registra `LOGOUT` e o portal pede login; usuário bloqueado ou sem acesso perde o acesso em até 5 min (`SESSAO_ENCERRADA`). |
| T20 | Cookie adulterado, expirado ou com `AUTH_SECRET` diferente do portal | Recusado; volta ao portal. |
| T21 | Log das operações de escrita | Inclusão, exclusão (com cópia do contrato) e antecipação registradas na mesma transação; falhas com `sucesso = false`. |
| T22 | Imutabilidade do log | UPDATE, DELETE e TRUNCATE em `log_auditoria` bloqueados pelo trigger. |
| T23 | Recálculo por contrato | Incluir/excluir antecipação recalcula só o contrato (`projecao_controle.motivo_ultimo_calculo`); resultado igual ao cálculo completo. |
| T24 | Liquidação e estorno | Liquidar parcela aberta grava ajuste; parcela liquidada não é liquidada de novo, alterada, excluída nem truncada; estorno reabre e recalcula. |
| T25 | Conciliação com o ERP | Linhas com a mesma chave somadas; Itaú não identificado sem vínculo; vínculo permanente; grupo com rateio igual ao valor do ERP; reimportação = Já liquidada. |
| T26 | Posição na data base | Data base passada: Selic até a data, antecipações posteriores fora e contrato refeito; data base de hoje igual à projeção gravada (exceto Selic publicada à frente). |
| T28 | Anexos e detalhe do contrato | Anexar vários PDFs por tipo; PDF exibido na tela (Edge/Chrome) e em nova aba; mesmo PDF recusado; não-PDF e >20 MB recusados; excluir; colunas e filtro "Somente sem anexos"; histórico; log sem conteúdo do arquivo. |
| T27 | Importação da Selic | Só datas novas; segunda importação informa "já atualizada"; um recálculo por importação; log `SELIC_IMPORTAR`. |

## Testes que escrevem no banco

O log de auditoria não pode ser apagado e prende o usuário pela chave
estrangeira. Testes de escrita no banco de desenvolvimento devem usar uma
conexão com transação externa, transformar cada `engine.begin()` dos services
em savepoint e terminar com `ROLLBACK` (padrão usado na validação de T17 a
T22), para não deixar usuários, contratos ou logs de teste.

## Dados de teste

Os testes devem utilizar dados ficticios ou anonimizados. Dados financeiros
reais não devem ser usados em ambiente de desenvolvimento sem autorização.

## Critério de entrada

Ambiente configurado, schema atualizado, dados de teste carregados e versão
identificada.

## Critério de saída

Cenários prioritários aprovados, sem defeitos críticos abertos e resultados
registrados para a versão avaliada.

## Testes no banco (sem ambiente de testes)

Não existe banco de testes: os scripts e testes rodam na produção. Testes de
escrita devem ser blocos que se desfazem sozinhos (ex.: `DO $$ ... RAISE
EXCEPTION 'TESTE DESFEITO' $$`), pois o cliente SQL pode estar em auto-commit e
o log de auditoria e as liquidações não podem ser apagados.
