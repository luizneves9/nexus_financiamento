# Instalação e Implantação

## Requisitos

- Docker e Docker Compose.
- Imagem base `fin-base:1.0` disponível no ambiente, com Streamlit 1.63.0
  (o CSS da identidade visual depende dessa versão, DA07/BL-025):
  `docker run --rm --entrypoint python fin-base:1.0 -c "import streamlit; print(streamlit.__version__)"`.
- PostgreSQL acessivel pela rede do container.
- DDL e objetos do schema `financiamento` criados no banco.
- Arquivo `.env` configurado fora do controle de versão.

## Variaveis de ambiente

| Variavel | Finalidade |
| --- | --- |
| `DB_USER` | Usuario do PostgreSQL. |
| `DB_PASS` | Senha do PostgreSQL. |
| `DB_HOST` | Host do PostgreSQL. |
| `DB_PORT` | Porta do PostgreSQL. |
| `DB_NAME` | Nome do banco. |
| `AUTH_SECRET` | Chave que assina o cookie de login `nexus_acesso`. **Deve ser a mesma do portal** (`nexus_portal`): é o portal que grava o cookie. Com chave diferente, o usuário logado no portal é mandado de volta ao portal. Trocar a chave exige trocar nos dois e derruba todas as sessões. |
| `PORTAL_URL` | Endereço do portal, para onde o sistema leva o usuário sem login, no Início e no Sair. **Não definir na produção** (padrão `/`, o portal no mesmo domínio). Só para teste local, e só no terminal (ver `development-guide.md`): um `.env` com `http://localhost:8500` no servidor manda os usuários para o `localhost`. |
| `TZ` | Fuso horario do container; atualmente `America/Sao_Paulo`. |

## Execução com Compose

Antes de iniciar a aplicação, confirme que o PostgreSQL possui o schema
`financiamento`, suas funções auxiliares, views e materialized views, a
tabela `log_auditoria` (`database/log_auditoria.sql`) e o schema `nexus` do
portal (`nexus_portal/database/01_nexus.sql`), com ao menos um usuário com
acesso ao módulo `financiamento` em `nexus.usuario_modulos`
(`database/usuarios_nexus.sql` troca a FK do log para `nexus.usuarios`). Os
arquivos em `database/` documentam o estado do banco. O DDL exportado não deve
ser tratado como instalador ou migração automática; as funções de projeção
devem estar criadas no banco conforme o procedimento técnico validado.

```bash
docker compose up --build
```

O container escuta na porta `8502` e executa:

```bash
streamlit run src/main.py --server.port=8502 --server.address=0.0.0.0 --client.toolbarMode=viewer
```

O comando roda a partir de `/app` (raiz do repositório), de onde o Streamlit
lê `.streamlit/config.toml` (cor de destaque e `baseUrlPath =
"financiamento"`: o sistema responde em `/financiamento`, não na raiz).
Alterações nesse arquivo exigem novo build e reinício do container.

## Rede e endereço

O Compose utiliza a rede externa `rede-proxy` alem da rede padrão. A rede deve
existir antes da inicialização quando essa configuração for mantida.

Desde 12/2026 o acesso é `https://nexus.viacaogarcia.com.br/financiamento`,
pelo proxy do TI (regra `location /financiamento` → `fin-financiamento:8502`,
sem remover o caminho, com WebSocket; ver `nexus_portal/docs/publicacao_ti.md`,
Etapa 2). O login é feito no portal (UC12). O endereço antigo é redirecionado
pelo TI para o novo; a porta publicada `8502` no `docker-compose.yml` será
retirada depois (BL-034).

## Verificacoes pos-implantação

1. Confirmar que o container iniciou sem erro.
2. Abrir `https://nexus.viacaogarcia.com.br/financiamento` numa aba anônima:
   deve ir para o login do portal. Entrar no portal e clicar no cartão
   Financiamento: deve abrir já logado. Testar **Início** (volta ao portal
   logado) e **Sair** (portal pede login).
2.1. Conferir o registro `LOGIN` (`origem: cookie`) em
   `financiamento.log_auditoria`.
3. Consultar empresas, bancos e fornecedores.
4. Consultar contratos.
5. Testar inclusão em ambiente controlado.
6. Testar projeção de um contrato conhecido.
7. Confirmar conectividade e logs do banco.
8. Conferir a identidade visual (DA07) nos temas claro e escuro: logo no
   menu, destaque índigo e menu ⋮ só com Settings, Print e About.

## Promocao

Pendências da produção: BL-014 (segredos fora do Git e rotacionados),
BL-015 (cookie `Secure`), BL-034 (fechar o acesso direto pela porta 8502),
perfis de acesso, backup, observabilidade, validação do DDL e aprovação dos
testes de cálculo.
