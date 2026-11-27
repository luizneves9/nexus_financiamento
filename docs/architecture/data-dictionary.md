# Dicionario de Dados

Este documento resume os campos principais do schema `financiamento`. O DDL
continua sendo a fonte normativa para tipos, nulidade, indices e restricoes.

## Contratos

| Campo | Significado |
| --- | --- |
| `id` | Identificador do contrato. |
| `id_empresa` | Empresa relacionada. |
| `id_banco` | Banco relacionado. |
| `número_contrato` | Numero informado no contrato. |
| `data_emissão` | Data de emissão. |
| `data_contabilizacao` | Data de contabilização (obrigatória, ≥ emissão): a partir dela o contrato entra no Endividamento e no Painel. Não afeta a projeção (RN28, DA13). |
| `data_bndes` | Data usada para localizar Selic. |
| `selic` | Taxa preenchida pelo trigger quando nula. |
| `tipo_contrato` | Tipo de cálculo, como SELIC ou TFC. |
| `valor_financiado` | Valor principal financiado. |
| `pos_fixado` | Indicador/modalidade pos-fixada. |
| `taxa_juros_efetiva` | Taxa efetiva usada na projeção, em % (`numeric(10, 5)`; a tela aceita 6 casas decimais, ver `BL-024`). |
| `prazo_total` | Prazo total informado. |
| `prazo_carencia` | Prazo de carência. |
| `prazo_final` | Prazo de amortização final. |
| `data_referencia` | Data calculada pelo trigger. |
| `carencia_pagamento` | Quantidade de pagamentos durante carência. |
| `registro_cobrança` | Regra de registro da cobrança. |

## Antecipação

| Campo | Significado |
| --- | --- |
| `id_contrato` | Contrato da antecipação. |
| `data_pagamento` | Data do pagamento antecipado. |
| `data_tesouraria` | Data usada para localizar Selic. |
| `selic` | Taxa Selic aplicada a antecipação. |
| `valor_pago` | Valor financeiro pago. |
| `valor_moeda` | Valor calculado pela taxa Selic aplicável. |
| `tipo_lancamento` | Classificação do lançamento: 'ANTECIPACAO' (pagamento parcial) ou 'QUITACAO' (quitação total do contrato). |

## Usuários

| Campo | Significado |
| --- | --- |
| `id` | Identificador do usuário. |
| `usuario` | Login (único), criado pelo desenvolvedor. |
| `senha_hash` | Hash `scrypt$n$r$p$salt$hash` da senha; `NULL` até o primeiro acesso (ou após reset). |
| `ativo` | `false` bloqueia login e derruba sessões abertas. |
| `criado_em` | Data/hora de criação do usuário. |
| `senha_definida_em` | Data/hora do cadastro da senha. |

## Log de auditoria

| Campo | Significado |
| --- | --- |
| `id` | Sequencial do registro (bigint). |
| `data_hora` | Data/hora da ação, com fuso horário. |
| `id_usuario` | Usuário autenticado; `NULL` em falha de login de usuário inexistente. |
| `usuario` | Nome do usuário no momento da ação (ou o nome digitado na falha de login). |
| `acao` | Ação do catálogo (DA06), ex.: `LOGIN`, `CONTRATO_EXCLUIR`. |
| `entidade` | Tabela afetada (`contratos`, `antecipacao`, `usuarios`). |
| `id_registro` | Id do registro afetado, sem chave estrangeira (o registro pode ter sido excluído). |
| `sucesso` | `false` quando a operação falhou. |
| `detalhes` | JSON com os dados da ação (cópia do contrato excluído, valores, motivo da falha). Nunca contém senha, hash ou token. |
| `ip` | IP de origem identificado pelo Streamlit (atrás de proxy pode ser o IP do proxy). |

## Bem e veiculo

`bem` armazena fornecedor, contrato, descricao, marca, modelo, anos, placa,
chassi e valor de venda. `veiculos` associa um bem de chassi e um bem de
carroceria.

## Tabelas auxiliares

- `selic`: data e valor da taxa.
- `feriados`: data e descricao do feriado.
- `empresas`, `bancos` e `fornecedor`: CNPJ e razao social.

## Convenções

Campos financeiros utilizam tipos numericos do PostgreSQL. Datas são
armazenadas como `daté`. Regras de nulidade e unicidade devem ser consultadas
no DDL vigente antes de qualquer integração.

## Projeção (projecao_parcelas)

| Campo | Significado |
| --- | --- |
| `id` | Identificador estável da parcela (usado pela liquidação). |
| `id_contrato`, `parcela` | Contrato e número da parcela (chave única). |
| `tipo` | CARENCIA ou AMORTIZACAO. |
| `dia_util`, `data`, `data_vcto` | 1º dia útil do mês, vencimento teórico (chave da conciliação) e vencimento útil. |
| `principal`, `juros`, `total_parcela` | Valores em moeda (SELIC) ou R$ (TFC). |
| `valor_principal`, `valor_juros`, `parcela_h`, `valor_pagamento` | Valores em R$ (Selic da data ou a última disponível). |
| `situacao` | ABERTA, LIQUIDADA ou CANCELADA_QUITACAO. |

## Liquidação (liquidacao)

| Campo | Significado |
| --- | --- |
| `id_parcela`, `id_contrato` | Parcela liquidada (o contrato é preenchido pelo trigger). |
| `data_pagamento`, `valor_pago` | Pagamento real. |
| `valor_projetado` | Valor da parcela no momento da baixa (preenchido pelo trigger). |
| `valor_ajuste` | `valor_pago - valor_projetado` (coluna calculada). |
| `origem` | MANUAL ou ERP. |
| `lote_conciliacao`, `nome_arquivo`, `doctos_erp`, `qtd_linhas_erp` | Rastro da conciliação com o ERP. |
| `estornado`, `data_estorno`, `usuario_estorno`, `motivo_estorno` | Estorno (a liquidação nunca é excluída). |

## Vínculo ERP (contrato_erp_vinculo)

| Campo | Significado |
| --- | --- |
| `codigo_erp` | Trecho do Docto do ERP antes do primeiro `-`. |
| `id_contrato` | Contrato do Nexus; um código com vários contratos forma um grupo. |
| `usuario`, `data_registro` | Quem e quando vinculou. |

## Anexos (anexo_contrato e anexo_ficha_financeira)

| Campo | Significado |
| --- | --- |
| `id_contrato` | Contrato do anexo. |
| `nome_arquivo`, `tamanho_bytes` | Nome original e tamanho (até 20 MB). |
| `hash_sha256` | Identifica o arquivo; único por contrato. |
| `conteudo` | O PDF (`bytea`); nunca lido nas listas. |
| `usuario`, `data_registro` | Quem e quando anexou. |

## Consórcio pago (`consorcio_pago`)

| Campo | Significado |
| --- | --- |
| `competencia` | Referência da importação (mês da maior data de pagamento do arquivo); não é usada no relatório. |
| `banco` / `nome_consorciado` | Banco e consorciado do arquivo importado. |
| `numero_proposta` / `id_cota` | Cota de consórcio. |
| `movimento` | Movimento financeiro (ex.: RECBTO. PARCELA, RECBTO LANCE DILUIDO). |
| `data_pagamento` | Data do pagamento; no Endividamento o valor fica no mês desta data. |
| `valor_total` | Coluna Total do CSV, usada no Endividamento (todos os movimentos). |

## Consórcio a pagar (`consorcio_a_pagar`)

| Campo | Significado |
| --- | --- |
| `competencia` | Mês da data base informada na importação (1º dia do mês); foto por competência, banco e consorciado. |
| `banco` / `nome_consorciado` | Banco do CSV e consorciado informado na importação. |
| `numero_proposta` | Cota contemplada. |
| `valor_parcela` | Valor previsto da parcela. |
| `data_pagamento` | Vencimento previsto da parcela. |

## Créditos de consórcio (`consorcio_credito`)

| Campo | Significado |
| --- | --- |
| `competencia` | Mês do fechamento (um lançamento por competência). |
| `credito_cotas_contempladas` | Crédito Cotas Consórcios Contempladas (R$), abatido na Dívida Líquida. |
| `credito_parcelas_nao_contempladas` | Crédito Parcelas pagas e não contempladas (R$), abatido na Dívida Líquida. |

## Outros pagamentos (`outros_pagamentos`)

| Campo | Significado |
| --- | --- |
| `modalidade` | `COMPRA_SANTO_ANJO`, `COMPRA_JBL` ou `TRIBUTARIO`. |
| `descricao` | Descrição livre da parcela. |
| `data_vencimento` / `valor` | Vencimento e valor lançado (> 0); no Endividamento a parcela fica no mês do vencimento. |
| `data_pagamento` / `valor_pago` | Baixa (os dois juntos; vazios = em aberto). O estorno limpa os dois. |
