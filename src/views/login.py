import html
import streamlit as st
from pathlib import Path
from services.login import ir_para_portal, PORTAL_URL

LOGO = Path(__file__).parent.parent / 'assets' / 'logo_nexus.svg'

def tela_login():
    '''Sem login (ou após Sair): o login é feito no portal do Sistema Nexus; leva o navegador para lá.'''

    ir_para_portal()

    # visível só enquanto o navegador troca de página (ou se o JavaScript não rodar)
    _, centro, _ = st.columns([1, 1, 1])
    with centro, st.container(horizontal_alignment='center'):
        st.image(str(LOGO), width=280)
        st.caption('Redirecionando para o login do Sistema Nexus...')
        st.html(f"<a href='{html.escape(PORTAL_URL, quote=True)}' target='_self'>Entrar pelo Sistema Nexus</a>")
