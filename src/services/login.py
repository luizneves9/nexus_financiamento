import base64
import hashlib
import hmac
import json
import time
import streamlit as st
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from config.settings import ImportacaoENV
from database.connection import ConexaoBancoSQL
from queries.queries_login import SELECT_USUARIO
from repositories.login import buscar_usuario
from services.log import registrar_log, LOGIN, LOGOUT, SESSAO_ENCERRADA

connect = ConexaoBancoSQL()
engine = connect.conexao_banco()

# login único do Sistema Nexus: o portal (repositório nexus_portal) faz o login e grava este cookie em path=/
# de nexus.viacaogarcia.com.br; o Financiamento só lê e renova. Mesmo nome, formato e AUTH_SECRET do portal.
COOKIE_SESSAO = 'nexus_acesso'
DURACAO_SESSAO = 30 * 60
# intervalo mínimo entre renovações do cookie, para não regravar a cada interação
INTERVALO_RENOVACAO = 5 * 60

_ENV = ImportacaoENV().processamentoENV()
CHAVE_SESSAO = _ENV.chave_sessao
PORTAL_URL = _ENV.portal_url

def consultar_usuario(usuario):
    '''Busca o usuário no banco de dados (None se não existir).'''

    with engine.begin() as conn:
        return buscar_usuario(text(SELECT_USUARIO), conn, {'usuario': usuario})

def _assinar(conteudo):
    '''Assinatura HMAC-SHA256 do conteúdo do token.'''

    return hmac.new(CHAVE_SESSAO.encode(), conteudo.encode(), hashlib.sha256).hexdigest()

def gerar_token(usuario):
    '''Gera o token assinado (usuário + expiração) gravado no cookie.'''

    usuario_b64 = base64.urlsafe_b64encode(usuario.encode()).decode()
    conteudo = f'{usuario_b64}.{int(time.time()) + DURACAO_SESSAO}'

    return f'{conteudo}.{_assinar(conteudo)}'

def ler_token(token):
    '''Retorna o usuário do token se a assinatura for válida e não estiver expirado.'''

    if not CHAVE_SESSAO or not token:
        return None

    try:
        usuario_b64, expiracao, assinatura = token.split('.')
        if not hmac.compare_digest(assinatura, _assinar(f'{usuario_b64}.{expiracao}')):
            return None
        if int(expiracao) < time.time():
            return None
        return base64.urlsafe_b64decode(usuario_b64.encode()).decode()
    except Exception:
        return None

def _gravar_cookie(valor, max_age):
    '''Grava o cookie no navegador via JavaScript (o Streamlit só lê cookies nativamente).'''

    st.html(
        f"<script>document.cookie = '{COOKIE_SESSAO}={valor}; max-age={max_age}; path=/; SameSite=Strict';</script>",
        unsafe_allow_javascript=True
    )

def _registrar_login(usuario, id_usuario):
    '''Registra o usuário autenticado na sessão.'''

    st.session_state['auth_usuario'] = usuario
    st.session_state['auth_id_usuario'] = id_usuario
    st.session_state['auth_cookie_em'] = 0
    st.session_state.pop('auth_saiu', None)

def usuario_ativo(usuario):
    '''Retorna o registro do usuário se ele ainda existe, está ativo, tem permissão no Financiamento e senha
    cadastrada (senão None). Permissão retirada no portal encerra a sessão na próxima renovação.'''

    try:
        registro = consultar_usuario(usuario)
    except OperationalError:
        return None

    if (registro is not None and registro['ativo'] and registro['permitido']
            and registro['senha_hash'] is not None):
        return registro

    return None

def usuario_logado():
    '''Retorna o usuário logado, restaurando a sessão pelo cookie do portal quando possível.'''

    if st.session_state.get('auth_usuario'):
        return st.session_state['auth_usuario']

    # após "Sair", o cookie lido na abertura da sessão ainda está em st.context — não reutilizar
    if st.session_state.get('auth_saiu'):
        return None

    usuario = ler_token(st.context.cookies.get(COOKIE_SESSAO))
    registro = usuario_ativo(usuario) if usuario else None
    if registro is None:
        return None

    try:
        registrar_log(LOGIN, 'usuarios', registro['id'], detalhes={'origem': 'cookie'},
                      usuario=registro['usuario'], id_usuario=registro['id'])
    except OperationalError:
        return None

    _registrar_login(registro['usuario'], registro['id'])

    return registro['usuario']

def renovar_sessao():
    '''Regrava o cookie com nova expiração de 30 minutos (sessão deslizante).

    Na renovação também confere no banco se o usuário continua ativo e com permissão; se não, encerra a sessão.
    '''

    agora = time.time()
    if agora - st.session_state.get('auth_cookie_em', 0) < INTERVALO_RENOVACAO:
        return

    if usuario_ativo(st.session_state['auth_usuario']) is None:
        sair(SESSAO_ENCERRADA)
        st.rerun()

    if CHAVE_SESSAO:
        _gravar_cookie(gerar_token(st.session_state['auth_usuario']), DURACAO_SESSAO)
    st.session_state['auth_cookie_em'] = agora

def sair(acao=LOGOUT):
    '''Encerra a sessão do usuário; o cookie é apagado na próxima renderização (ir_para_portal).

    `acao`: LOGOUT (clique em Sair) ou SESSAO_ENCERRADA (usuário bloqueado/sem permissão/senha resetada).
    '''

    try:
        registrar_log(acao, 'usuarios', st.session_state.get('auth_id_usuario'))
    except Exception as e:
        print(f'[log_auditoria] falha ao registrar {acao}: {e}')

    st.session_state.pop('auth_usuario', None)
    st.session_state.pop('auth_id_usuario', None)
    st.session_state.pop('auth_cookie_em', None)
    st.session_state['auth_saiu'] = True

def ir_para_portal():
    '''Leva o navegador ao portal, onde fica o login. Após "Sair", apaga antes o cookie: o login único
    termina no portal e em todos os módulos.

    Sem "Sair" o cookie é mantido: um usuário logado no portal, mas sem permissão no Financiamento, volta ao
    portal ainda logado (o cartão aparece "Sem permissão").
    '''

    apagar = f"document.cookie = '{COOKIE_SESSAO}=; max-age=0; path=/; SameSite=Strict'; " \
        if st.session_state.get('auth_saiu') else ''
    st.html(f'<script>{apagar}window.location.replace({json.dumps(PORTAL_URL)});</script>',
            unsafe_allow_javascript=True)
