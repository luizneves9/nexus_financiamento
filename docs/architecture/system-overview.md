# Visão Geral da Arquitetura

## Contexto

O Nexus é uma aplicação web interna para gestão de contratos de financiamento,
projeções financeiras, bens, veículos e liquidacoes.

## Componentes

```mermaid
graph LR
    U[Usuario] --> W[Streamlit]
    W --> S[Services e Views Python]
    S --> R[Repositories e Queries]
    R --> P[(PostgreSQL\n schema financiamento)]
    P --> C[Funções, Triggers e Matérialized Views]
```

### Aplicação

- `src/main.py`: configura a navegação e inicia o Streamlit; sem usuário
  autenticado, só a página que leva ao login do portal (UC12). Aplica também
  a identidade visual (logo, CSS geral, rodapé do menu com Início e Sair;
  DA07).
- `src/views`: telas e componentes de interação (`views/components/`
  inclui o cabeçalho padrão e o estilo do botão principal).
- `src/assets`: logos do sistema.
- `.streamlit/config.toml`: cor de destaque do tema e o caminho do sistema
  (`baseUrlPath = "financiamento"`).
- `src/services`: regras de orquestração e chamadas de persistência.
- `src/repositories`: leitura e escrita no banco.
- `src/queries`: SQL utilizado pela aplicação.
- `src/database`: criação da conexão SQLAlchemy.
- `src/config`: leitura de variaveis de ambiente.

### Banco de dados

O PostgreSQL concentra a persistência e os cálculos financeiros. O modelo
inclui tabelas de contratos, bens, veículos, antecipações, Selic e feriados,
alem de funções, triggers, views e matérialized views.

## Fluxo arquitetural principal

1. O usuário interage com uma página Streamlit.
2. A view chama um service.
3. O service executa uma query ou repository.
4. O PostgreSQL valida, persiste e calcula.
5. A aplicação apresenta o resultado ou a falha ao usuário.

## Fronteiras e responsabilidades

A aplicação e responsável por apresentação, validações de entrada, transacoes
de acesso e mensagens. O banco e responsável por integridade referencial,
triggers, cálculos financeiros e matérialized views.

## Autenticação e auditoria

- Login único pelo portal Nexus (12/2026): o sistema é publicado em
  `https://nexus.viacaogarcia.com.br/financiamento`, no mesmo domínio do
  portal, e lê o cookie assinado `nexus_acesso` gravado pelo portal (mesmo
  `AUTH_SECRET`). Usuários do cadastro único `nexus.usuarios`, com acesso ao
  módulo em `nexus.usuario_modulos`, administrados pelo portal; sem login ou
  sem permissão, o sistema leva ao portal (DA04, UC12).

```text
navegador ──HTTPS──► proxy (nexus.viacaogarcia.com.br)
                        ├─ /               → fin-portal:8500 (login e cartões)
                        └─ /financiamento  → fin-financiamento:8502
```
- Toda escrita e todo evento de acesso gravam em
  `financiamento.log_auditoria`, na mesma transação da operação (DA06).

## Estado de maturidade

Perfis e permissões, consulta do histórico de auditoria, filtros completos,
API da Selic e telas de bens e veículos ainda fazem parte do desenvolvimento
futuro.
