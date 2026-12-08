# UC12 - Autenticação de Usuário

**Status:** Implementado — login único pelo portal Nexus desde 12/2026 (perfis e permissões planejados)  
**Ator principal:** Usuário do sistema  
**Ator secundário:** Administrador do portal Nexus (cria usuários, dá acesso ao módulo, reseta senha e bloqueia na tela Administração do `nexus_portal`)  
**Requisitos associados:** RF10, RF10.1, RF10.2, RF10.3, RF08.1, RN11, RN12, RN16, RN17, RN18

**Rastreamento detalhado:** [Registro de Status e Pendências](../requirements/status-register.md#uc12---autenticação-de-usuário)

## Objetivo

Garantir que somente usuários com acesso ao Financiamento usem o sistema,
com um único login para todo o Sistema Nexus: o usuário entra uma vez no
portal (`https://nexus.viacaogarcia.com.br`) e abre o Financiamento pelo
cartão, sem digitar a senha de novo. O Financiamento não tem mais tela de
login própria; confere o login do portal e registra cada evento de acesso no
log de auditoria.

## Pre-condicoes

1. O schema `nexus` do portal existe (`nexus_portal/database/01_nexus.sql`):
   cadastro único de usuários `nexus.usuarios` e acesso por módulo
   `nexus.usuario_modulos`.
2. A tabela `financiamento.log_auditoria` existe
   (`database/log_auditoria.sql`), com a FK de `id_usuario` para
   `nexus.usuarios` (`database/usuarios_nexus.sql`).
3. O usuário existe em `nexus.usuarios`, tem senha cadastrada (no portal) e
   tem acesso ao módulo: linha em `nexus.usuario_modulos` com
   `modulo = 'financiamento'`.
4. O `AUTH_SECRET` do `.env` é **o mesmo do portal** (é a chave que assina o
   cookie `nexus_acesso`).
5. O sistema responde em `/financiamento` (`baseUrlPath` em
   `.streamlit/config.toml`), no mesmo domínio do portal, pela regra do proxy.

## Pos-condicoes

- Usuário autenticado vê o menu completo e, no rodapé da barra lateral,
  **Início** e **Sair** lado a lado.
- O cookie `nexus_acesso` do portal é renovado (30 minutos deslizantes).
- O evento é registrado em `financiamento.log_auditoria`.

## Fluxo principal - Entrada pelo portal

1. O usuário entra no portal com usuário e senha (o login, o primeiro acesso
   e o cadastro de senha são do portal; ver `nexus_portal`).
2. No portal, aciona o cartão **Financiamento**, que abre
   `/financiamento` na mesma aba.
3. O sistema lê o cookie `nexus_acesso`, valida a assinatura e a expiração e
   confere no banco se o usuário continua ativo, com senha e com acesso ao
   Financiamento.
4. O sistema registra `LOGIN` (`origem: cookie`) no log, guarda o usuário na
   sessão e exibe o sistema, sem pedir senha.
5. Enquanto o usuário usa o sistema, o cookie é regravado com nova expiração
   de 30 minutos (no máximo a cada 5 minutos).

## Fluxos alternativos

### FA01 - Acesso sem login

1. O usuário abre `/financiamento` (ou o endereço antigo, redirecionado pelo
   proxy) sem estar logado, com o login vencido ou com o cookie inválido.
2. O sistema leva o navegador ao portal (`PORTAL_URL`, padrão `/`), onde o
   usuário faz o login. Enquanto o navegador troca de página, a tela mostra a
   logo, "Redirecionando para o login do Sistema Nexus..." e o link **Entrar
   pelo Sistema Nexus**.

### FA02 - Início (voltar ao portal)

1. O usuário aciona **Início** no rodapé da barra lateral.
2. O sistema leva o navegador ao portal, ainda logado (o cookie é mantido).

### FA03 - Sair

1. O usuário aciona **Sair** no rodapé da barra lateral.
2. O sistema registra `LOGOUT`, encerra a sessão, apaga o cookie
   `nexus_acesso` e leva o navegador ao portal, que pede o login. O login
   termina no portal e em todos os módulos.

## Fluxos de exceção

### FE01 - Usuário sem acesso ao Financiamento

Com o cookie válido, mas sem linha em `nexus.usuario_modulos` para
`financiamento` (ou com o usuário inativo ou sem senha): o sistema não entra
e leva o navegador ao portal, **sem apagar o cookie**. No portal, o cartão do
Financiamento aparece como "Sem permissão".

### FE02 - Usuário bloqueado, sem acesso ou com senha resetada durante a sessão

Na renovação da sessão (no máximo a cada 5 minutos), o sistema confere o
usuário no banco; se não estiver mais ativo, com acesso ao Financiamento ou
com senha, registra `SESSAO_ENCERRADA`, apaga o cookie e leva ao portal.

### FE03 - Banco indisponível

O sistema não autentica e leva o navegador ao portal.

## Regras de negócio

- Acesso somente autenticado (RN11).
- Usuários criados apenas pelo administrador (portal Nexus); primeiro acesso
  e cadastro de senha no portal (RN16, RN17).
- Sessão de 30 minutos deslizantes; Sair encerra imediatamente, no portal e
  em todos os módulos (RN18).
- Todos os eventos de acesso são registrados no log, sem senha, hash ou
  token (RN12).

## Operações do administrador

Na tela **Administração** do portal Nexus (`nexus_portal`, com log no
`nexus.log_auditoria`), ou pelos SQLs do fim de
`nexus_portal/database/01_nexus.sql`:

- **Criar usuário** (sem senha) e **dar/retirar acesso ao Financiamento**
  (`nexus.usuario_modulos`, `modulo = 'financiamento'`).
- **Resetar senha** (vale para todos os módulos) e **bloquear**
  (`nexus.usuarios.ativo = false`, bloqueia o portal e todos os módulos).

## Histórico

- Até 11/2026: usuários em `financiamento.usuarios` (`database/usuarios.sql`).
- 11/2026: login próprio do módulo pelo cadastro único `nexus.usuarios`
  (`database/usuarios_nexus.sql`: senha copiada para quem não tinha no
  `nexus`; FK do log para `nexus.usuarios` com `NOT VALID` — logs anteriores
  guardam o id antigo, vale a coluna `usuario`). Cookie próprio
  `nexus_sessao`, porta 8502.
- 12/2026: login único pelo portal. O Financiamento passou a responder em
  `https://nexus.viacaogarcia.com.br/financiamento`, a ler o cookie
  `nexus_acesso` do portal e a não ter mais tela de login nem cadastro de
  senha. `LOGIN_FALHA` e `CADASTRO_SENHA` deixaram de ser gravados aqui (vão
  para o log do portal); as constantes ficam no catálogo por causa dos
  registros antigos. O cookie antigo `nexus_sessao` deixou de valer: cada
  usuário entra uma vez pelo portal.

## Limitações conhecidas

- Um cookie copiado continua válido até expirar, mesmo após **Sair**
  (BL-017).
- Cookie sem `Secure` (BL-015).
- Perfis e permissões por aba/ação ainda não existem (RF10.4); o acesso é
  por módulo (`nexus.usuario_modulos`).
- Localmente o portal e o Financiamento rodam em portas diferentes: o cartão
  do portal não abre o Financiamento; abrir `http://localhost:8502/financiamento`
  direto, com `PORTAL_URL` definido só no terminal
  (`docs/operations/development-guide.md`).

## Dados persistidos

- `financiamento.log_auditoria`: um registro por evento de acesso (`LOGIN`
  com `origem: cookie`, `LOGOUT`, `SESSAO_ENCERRADA`).

## Evidência

- `.streamlit/config.toml` (`baseUrlPath = "financiamento"`).
- `src/main.py` (bloqueio da navegação sem login; rodapé com Início e Sair).
- `src/views/login.py` (redirecionamento ao portal).
- `src/services/login.py` (cookie `nexus_acesso`, sessão, `ir_para_portal`).
- `src/config/settings.py` (`AUTH_SECRET` e `PORTAL_URL`).
- `src/queries/queries_login.py` e `src/repositories/login.py`.
- `src/services/log.py` (registro dos eventos).
- `database/usuarios_nexus.sql` (troca para `nexus.usuarios`) e
  `database/usuarios.sql` (tabela antiga).
