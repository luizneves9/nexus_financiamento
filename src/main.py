import streamlit as st
from pathlib import Path
from services.login import usuario_logado, renovar_sessao, sair, ir_para_portal
from views.login import tela_login
from views.components.botao_principal import estilo_botao_principal

LOGO = Path(__file__).parent / 'assets' / 'logo_nexus.svg'
ICONE = Path(__file__).parent / 'assets' / 'logo_nexus_icone.svg'

st.set_page_config(
    page_title='Sistema Nexus',
    page_icon=str(ICONE),
    layout='wide',
    initial_sidebar_state='expanded',
    menu_items={
        'Get help': None,
        'Report a bug': None,
        'About': '**Sistema Nexus** · Grupo GBS  \n'
                 'Sistema de gestão do financiamento de veículos da empresa.  \n'
                 'Dúvidas ou sugestões: fale com o administrador do sistema.'
    }
)

# CSS geral do sistema (aplicado depois do login, em toda execução)
ESTILO_GERAL = '''
    <style>
        /* logo do sidebar maior que o limite do st.logo (32 px), para o "SISTEMA" ficar legível */
        [data-testid="stSidebarLogo"] { height: 3rem; max-width: 100%; }

        /* ícone dos grupos alinhado ao ícone das páginas sem grupo (mesmo recuo interno dos links) */
        [data-testid="stNavSectionHeader"] { padding-left: 0.5rem; }

        /* recuo das páginas dentro dos grupos (não use espaços invisíveis no título: aparecem na aba do navegador) */
        [data-testid="stSidebarNavItems"] > :has([data-testid="stNavSectionHeader"]) [data-testid="stSidebarNavLink"] {
            padding-left: 2rem !important;
        }

        /* interações em índigo: ao passar o mouse, borda e fundo leve; vale nos temas claro e escuro */
        [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"],
        [data-testid="stPageLink-NavLink"],
        [data-testid="stSidebarNavLink"] { transition: border-color 0.15s, background-color 0.15s; }
        [data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover,
        [data-testid="stPageLink-NavLink"]:hover {
            border-color: #6366F1 !important;
            background-color: rgba(99, 102, 241, 0.08) !important;
            color: inherit !important;
        }
        [data-testid="stSidebarNavLink"]:hover { background-color: rgba(99, 102, 241, 0.10) !important; }

        /* campos (texto, data, listas): borda índigo no hover e em uso; cobre o Streamlit 1.57 (BaseWeb)
           e o 1.63 (componentes próprios, sem data-baseweb) */
        :is([data-testid="stTextInput"], [data-testid="stDateInput"], [data-testid="stTimeInput"])
            :is([data-testid="stTextInputRootElement"], [data-testid="stDateInputField"], [data-baseweb="input"]):is(:hover, :focus-within, [data-hovered], [data-focus-within]),
        [data-testid="stTextArea"]
            :is([data-testid="stTextAreaRootElement"], [data-baseweb="textarea"]):is(:hover, :focus-within),
        :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"])
            :is([data-baseweb="select"] > div, .react-aria-Group, [role="group"]):is(:hover, :focus-within, [data-hovered], [data-focus-within]) {
            border-color: #6366F1 !important;
        }
        /* campo de número: borda do campo e botões − e + */
        [data-testid="stNumberInputContainer"]:is(:hover, :focus-within, .focused) { border-color: #6366F1 !important; }
        [data-testid="stNumberInputStepDown"]:hover:enabled, [data-testid="stNumberInputStepDown"]:focus:enabled,
        [data-testid="stNumberInputStepUp"]:hover:enabled, [data-testid="stNumberInputStepUp"]:focus:enabled {
            background-color: #6366F1 !important;
            color: #FFFFFF !important;
        }

        /* menos espaço acima do conteúdo; barra do topo transparente para não cobrir o título */
        [data-testid="stMainBlockContainer"] { padding-top: 3rem; }
        [data-testid="stHeader"] { background: transparent; }

        /* rodapé fixo no fim do sidebar (container com key='sb_rodape'), mesmo com o menu rolando */
        section[data-testid="stSidebar"] { will-change: transform; }
        section[data-testid="stSidebar"] *:has(.st-key-sb_rodape) { background-color: inherit; }
        .st-key-sb_rodape {
            position: fixed; left: 0; right: 0; bottom: 0; z-index: 100;
            background-color: inherit;
            padding: 0.75rem 1.5rem 1rem;
            border-top: 1px solid rgba(128, 128, 128, 0.25);
        }
        [data-testid="stSidebarContent"] { padding-bottom: 6rem; }
        /* rodapé no padrão do Extrato (textos clicáveis com ícone): Início e Sair lado a lado, alinhados à esquerda */
        .st-key-sb_grade {
            display: grid !important; grid-template-columns: minmax(0, max-content) max-content;
            column-gap: 1.25rem; justify-content: start; align-items: center !important;
        }
        .st-key-sb_grade > * { min-width: 0; width: auto !important; margin: 0 !important; align-self: center !important; }
        .st-key-sb_grade [data-testid="stButton"] {
            margin: 0 !important; padding: 0 !important; min-height: 0 !important; min-width: 0;
        }
        /* textos clicáveis (sem o recuo e a caixa do botão), alinhados à esquerda */
        .st-key-sb_grade button {
            width: auto; max-width: 100%; justify-content: flex-start; padding: 0; margin: 0; min-height: 0;
            line-height: 1.6;
        }
        .st-key-sb_grade button > div { justify-content: flex-start; min-width: 0; }
        /* mesma fonte, cor e altura de linha; em uma linha só, cortado com "…" se faltar espaço */
        .st-key-sb_grade button p {
            margin: 0 !important; padding: 0; font-size: 0.9rem; line-height: 1.6; color: inherit; opacity: 0.85;
            white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: left;
        }
    </style>
'''

# páginas em calibração/ajuste: selo laranja "BETA" ao lado do nome no menu (url_path da página)
# (o título do st.Page não aceita HTML; o selo é um ::after no link do menu, identificado pelo endereço)
# '' = página inicial (default=True, hoje Indicadores): o Streamlit a serve na raiz, com o link terminando em '/'
PAGINAS_BETA = ['', 'relatorio_endividamento']

def estilo_selo_beta():
    seletores = ', '.join(f'[data-testid="stSidebarNavLink"][href$="/{pagina}"]::after' for pagina in PAGINAS_BETA)
    return f'''
    <style>
        {seletores} {{
            content: 'BETA';
            margin-left: 0.5rem;
            padding: 0 0.4rem;
            border-radius: 0.3rem;
            border: 1px solid rgba(249, 115, 22, 0.45);
            background-color: rgba(249, 115, 22, 0.15);
            color: #F97316;
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            line-height: 1.5;
        }}
    </style>
'''

# fecha os grupos do menu no início da sessão, menos o da página atual
# (o "Sair" recarrega o navegador e abre uma nova sessão, então o menu é recolhido de novo no próximo login)
SCRIPT_RECOLHER_MENU = '''
    <script>
    (function () {
        let tentativas = 0;
        const recolher = () => {
            const titulos = document.querySelectorAll('[data-testid="stNavSectionHeader"]');
            if (!titulos.length) { if (tentativas++ < 25) setTimeout(recolher, 200); return; }
            titulos.forEach((titulo) => {
                const grupo = titulo.parentElement;
                const aberto = grupo.querySelector('[data-testid="stSidebarNavLink"]');
                const atual = grupo.querySelector('[data-testid="stSidebarNavLink"][aria-current="page"]');
                if (aberto && !atual) titulo.click();
            });
        };
        recolher();
    })();
    </script>
'''

def main():
    # sem usuário logado, exibe somente a tela de login
    usuario = usuario_logado()
    # (a tela de login também passa pelo st.navigation, com menu oculto, para limpar as abas laterais)
    if not usuario:
        pg = st.navigation([st.Page(tela_login, title='Login')], position='hidden')
        pg.run()
        return

    # renova a permanência do login (30 min) enquanto o usuário usa o sistema
    renovar_sessao()

    # identidade visual: logo no menu lateral, CSS geral e botão principal
    st.logo(str(LOGO), icon_image=str(ICONE), size='large')
    st.html(ESTILO_GERAL)
    st.html(estilo_selo_beta())
    estilo_botao_principal()

    # rodapé fixo no fim do menu lateral (CSS em .st-key-sb_grade): Início (volta ao portal, ainda logado) e Sair
    with st.sidebar:
        with st.container(key='sb_rodape'):
            with st.container(key='sb_grade'):
                ir_para_modulos = st.button('Início', key='sb_modulos_botao', type='tertiary',
                                            icon=':material/apps:')
                st.button('Sair', key='sb_sair', type='tertiary', icon=':material/logout:', on_click=sair)

    if ir_para_modulos:
        ir_para_portal()

    pages = {
        ':material/dashboard: Painel': [
            # url_path fixo: o selo BETA (PAGINAS_BETA) localiza o link do menu por ele
            # página inicial após o login
            st.Page('views/indicadores.py', title='Indicadores', url_path='indicadores', default=True),
        ],
        ':material/request_quote: Operacional': [
            st.Page('views/contracts.py', title='Contratos'),
            st.Page('views/include_antecipation.py', title='Antecipação'),
            st.Page('views/liquidacao.py', title='Liquidação'),
            st.Page('views/consorcio.py', title='Consórcio'),
            st.Page('views/outros_pagamentos.py', title='Outros Pagamentos')
        ],
        ':material/folder_open: Cadastros': [
            st.Page('views/empresas.py', title='Empresas'),
            st.Page('views/bancos.py', title='Bancos'),
            st.Page('views/fornecedor.py', title='Fornecedor'),
            st.Page('views/selic.py', title='Selic'),
        ],
        ':material/bar_chart: Relatórios': [
            st.Page('views/relatorio_contas_a_pagar.py', title='Contas a Pagar'),
            # url_path fixo (o mesmo de antes): o selo BETA (PAGINAS_BETA) localiza o link do menu por ele
            st.Page('views/relatorio_endividamento.py', title='Endividamento', url_path='relatorio_endividamento')
        ]
    }

    pg = st.navigation(pages)

    if not st.session_state.get('menu_recolhido'):
        st.session_state['menu_recolhido'] = True
        st.html(SCRIPT_RECOLHER_MENU, unsafe_allow_javascript=True)

    pg.run()

if __name__ == '__main__':
    main()
