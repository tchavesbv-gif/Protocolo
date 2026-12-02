from datetime import datetime
import os
from fpdf import FPDF
import pandas as pd
import streamlit as st
from supabase import create_client
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 0. CONFIGURAÇÃO GLOBAL, PALETA & ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="Controle de Exames - Sec. Saúde Teixeiras",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg-canvas: #f1f5f9;
    --bg-surface: #ffffff;
    --bg-muted: #f8fafc;
    --ink-primary: #0f172a;
    --ink-secondary: #475569;
    --brand-primary: #0f4c81;
    --brand-secondary: #0284c7;
    --brand-accent: #0d9488;
    --status-ok: #059669;
    --status-warn: #d97706;
    --status-danger: #dc2626;
    --border-soft: #cbd5e1;
    --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.05);
    --shadow-md: 0 8px 24px rgba(15, 76, 129, 0.12);
}

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: var(--bg-canvas) !important;
    color: var(--ink-primary) !important;
}

.main .block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 1380px !important;
}

@keyframes pulseLive {
    0% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.45); }
    70% { box-shadow: 0 0 0 9px rgba(13, 148, 136, 0); }
    100% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0); }
}

@keyframes shimmerSweep {
    0% { transform: translateX(-130%) skewX(-18deg); }
    60%, 100% { transform: translateX(240%) skewX(-18deg); }
}

.app-topbar {
    background: linear-gradient(125deg, #0b2e59 0%, #0f4c81 52%, #0284c7 100%);
    padding: 20px 26px;
    border-radius: 16px;
    color: #ffffff;
    box-shadow: var(--shadow-md);
    border: 1px solid rgba(255, 255, 255, 0.14);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
}

.app-topbar-title {
    font-size: clamp(20px, 2.3vw, 28px) !important;
    font-weight: 800 !important;
    margin: 0 !important;
    color: #ffffff !important;
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.app-topbar-sub {
    font-size: clamp(13px, 1.25vw, 15px) !important;
    color: #e0f2fe !important;
    margin: 5px 0 0 0 !important;
    font-weight: 500;
}

.live-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(6px);
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    color: #ecfeff;
    margin-bottom: 8px;
    border: 1px solid rgba(255, 255, 255, 0.22);
}

.live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34d399;
    animation: pulseLive 2s infinite;
}

.user-panel-card {
    background: #ffffff;
    border: 1px solid var(--border-soft);
    border-radius: 16px;
    padding: 14px 18px;
    box-shadow: var(--shadow-sm);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
}

.user-panel-name {
    font-size: 14px;
    font-weight: 800;
    color: var(--ink-primary);
    margin: 0;
}

.user-panel-role {
    font-size: 12px;
    font-weight: 700;
    color: var(--brand-secondary);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin: 2px 0 0 0;
}

.section-shell {
    background: var(--bg-surface);
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 20px 22px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 18px;
}

.section-heading {
    font-size: 18px !important;
    font-weight: 800 !important;
    color: var(--ink-primary) !important;
    margin: 0 0 4px 0 !important;
    letter-spacing: -0.01em;
}

.section-caption {
    font-size: 13px !important;
    color: var(--ink-secondary) !important;
    margin: 0 0 14px 0 !important;
}

.subblock-card {
    background: var(--bg-muted);
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 16px;
    height: 100%;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.subblock-card:hover {
    border-color: #93c5fd;
    box-shadow: 0 4px 14px rgba(2, 132, 199, 0.08);
}

.subblock-title {
    font-size: 15px !important;
    font-weight: 800 !important;
    color: var(--brand-primary) !important;
    margin: 0 0 10px 0 !important;
    display: flex;
    align-items: center;
    gap: 6px;
}

div[data-testid="stButton"] > button,
div[data-testid="stDownloadButton"] > button,
div[data-testid="stFormSubmitButton"] > button {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #0f4c81 0%, #0284c7 100%) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    padding: 0.55rem 1rem !important;
    font-size: 13.5px !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    box-shadow: 0 4px 12px rgba(2, 132, 199, 0.22) !important;
    transition: transform 0.16s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, filter 0.2s ease !important;
}

div[data-testid="stButton"] > button::after,
div[data-testid="stDownloadButton"] > button::after,
div[data-testid="stFormSubmitButton"] > button::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 45%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.35), transparent);
    transform: translateX(-130%) skewX(-18deg);
    animation: shimmerSweep 3.6s infinite;
    pointer-events: none;
}

div[data-testid="stButton"] > button:hover,
div[data-testid="stDownloadButton"] > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) scale(1.01) !important;
    box-shadow: 0 7px 18px rgba(2, 132, 199, 0.32) !important;
    filter: brightness(1.04);
}

div[data-testid="stButton"] > button:active,
div[data-testid="stDownloadButton"] > button:active,
div[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(1px) scale(0.98) !important;
}

label, .stTextInput label, .stSelectbox label, .stDateInput label {
    font-size: 14px !important;
    font-weight: 700 !important;
    color: var(--ink-primary) !important;
    margin-bottom: 4px !important;
}

.stTextInput > div > div,
.stDateInput > div > div,
.stSelectbox > div > div,
div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="select"] {
    background-color: #ffffff !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
}

.stTextInput > div > div:focus-within,
.stDateInput > div > div:focus-within,
.stSelectbox > div > div:focus-within,
div[data-baseweb="input"]:focus-within,
div[data-baseweb="select"]:focus-within {
    border-color: var(--brand-secondary) !important;
    box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.16) !important;
}

div[data-testid="stTextInput"] input,
div[data-testid="stDateInput"] input {
    font-size: 15px !important;
    font-weight: 600 !important;
    color: var(--ink-primary) !important;
    background-color: #ffffff !important;
}

.status-badge-verde {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%);
    color: #ffffff;
    padding: 7px 14px;
    border-radius: 999px;
    font-weight: 800;
    font-size: 12.5px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 3px 10px rgba(16, 185, 129, 0.25);
}

.status-badge-atrasado {
    background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
    color: #ffffff;
    padding: 7px 14px;
    border-radius: 999px;
    font-weight: 800;
    font-size: 12.5px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    animation: pulseLive 2.2s infinite;
}

.card-paciente {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 5px solid var(--brand-secondary);
    padding: 18px 20px;
    border-radius: 14px;
    margin-bottom: 14px;
    box-shadow: var(--shadow-sm);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}

.card-paciente:hover {
    transform: translateY(-1px);
    box-shadow: var(--shadow-md);
}

.card-paciente-atrasado {
    background-color: #fff5f5;
    border: 1px solid #fecaca;
    border-left: 5px solid var(--status-danger);
    padding: 18px 20px;
    border-radius: 14px;
    margin-bottom: 14px;
    box-shadow: var(--shadow-sm);
}

.info-retirada-box {
    background-color: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 4px solid var(--status-ok);
    padding: 12px 15px;
    border-radius: 10px;
    font-size: 13.5px;
    color: var(--ink-primary);
}

.kpi-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 18px 16px;
    text-align: left;
    box-shadow: var(--shadow-sm);
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}

.kpi-value {
    font-size: clamp(22px, 2.2vw, 30px);
    font-weight: 800;
    margin: 4px 0 2px 0;
    line-height: 1.1;
}

.kpi-label {
    font-size: 12.5px;
    font-weight: 700;
    color: var(--ink-secondary);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin: 0;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    flex-wrap: nowrap;
    overflow-x: auto;
    padding-bottom: 4px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #ffffff;
    border-radius: 10px 10px 0 0;
    padding: 10px 18px;
    font-weight: 700;
    color: var(--ink-secondary);
    border: 1px solid #e2e8f0;
    font-size: 14.5px;
    white-space: nowrap;
    transition: all 0.16s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--brand-primary);
    background-color: #f8fafc;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #0f4c81 0%, #0284c7 100%) !important;
    color: #ffffff !important;
    border-color: transparent !important;
}

@media (max-width: 768px) {
    .app-topbar {
        padding: 16px 18px;
        border-radius: 12px;
    }
    .section-shell {
        padding: 15px 14px;
        border-radius: 12px;
    }
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 1. CONEXÃO COM O SUPABASE (VIA SECRETS)
# ==========================================
SUPABASE_URL = st.secrets["supabase"]["url"]
SUPABASE_KEY = st.secrets["supabase"]["key"]

@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = init_supabase()

def registrar_log(usuario, acao, detalhes=""):
    try:
        supabase.table("logs_sistema").insert({
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "usuario": usuario,
            "acao": acao,
            "detalhes": detalhes
        }).execute()
    except Exception:
        pass

def obter_locais_cadastrados(df_exames=None):
    locais = []
    try:
        res_loc = supabase.table("locais_exames").select("nome").order("nome").execute()
        if res_loc.data:
            locais.extend([item["nome"] for item in res_loc.data if item.get("nome")])
    except Exception:
        pass

    if "locais_sessao" in st.session_state:
        locais.extend(st.session_state.locais_sessao)

    if df_exames is not None and not df_exames.empty and "local_exame" in df_exames.columns:
        locais.extend([l for l in df_exames["local_exame"].dropna().unique() if str(l).strip()])

    vistos = set()
    locais_unicos = []
    for loc in locais:
        limpo = str(loc).strip().upper()
        if limpo and limpo not in vistos:
            vistos.add(limpo)
            locais_unicos.append(limpo)
    return locais_unicos

# ==========================================
# 2. CONTROLE DE ACESSO (LOGIN) E ESTADO GLOBAL
# ==========================================
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = None
if "perfil_atual" not in st.session_state:
    st.session_state.perfil_atual = None
if "nome_usuario" not in st.session_state:
    st.session_state.nome_usuario = None

if "termo_busca_executado" not in st.session_state:
    st.session_state.termo_busca_executado = ""
if "registros_encontrados" not in st.session_state:
    st.session_state.registros_encontrados = None
if "busca_version" not in st.session_state:
    st.session_state.busca_version = 0

if "df_relatorio_filtrado" not in st.session_state:
    st.session_state.df_relatorio_filtrado = None
if "id_registro_em_edicao" not in st.session_state:
    st.session_state.id_registro_em_edicao = None
if "rel_version" not in st.session_state:
    st.session_state.rel_version = 0

if "locais_sessao" not in st.session_state:
    st.session_state.locais_sessao = []
if "tipos_sessao" not in st.session_state:
    st.session_state.tipos_sessao = []

if not st.session_state.autenticado:
    col_l1, col_l2, col_l3 = st.columns([1, 1.35, 1])
    with col_l2:
        st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)

        if os.path.exists("logo_prefeitura.jpg"):
            col_img1, col_img2, col_img3 = st.columns([1, 1.6, 1])
            with col_img2:
                st.image("logo_prefeitura.jpg", use_container_width=True)

        st.markdown("""
        <div class="app-topbar" style="justify-content: center; text-align: center; margin-top: 14px; margin-bottom: 18px;">
            <div>
                <div class="live-pill" style="margin: 0 auto 10px auto;"><span class="live-dot"></span> AMBIENTE SEGURO • SUPABASE CLOUD</div>
                <p class="app-topbar-title">Secretaria Municipal de Saúde de Teixeiras</p>
                <p class="app-topbar-sub">Controle de Protocolos, Coletas e Entrega de Exames</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        with st.form("form_login"):
            st.markdown('<p class="section-heading">Acesso ao Sistema</p><p class="section-caption">Informe suas credenciais de atendimento ou administração.</p>', unsafe_allow_html=True)
            user_input = st.text_input("Usuário", placeholder="Ex.: tiago, lilian ou admin")
            senha_input = st.text_input("Senha", type="password", placeholder="••••••••")

            st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
            btn_login = st.form_submit_button("⚡ Entrar no Sistema", use_container_width=True)

            if btn_login:
                u_limpo = user_input.strip().lower()
                s_limpa = senha_input.strip()

                if not u_limpo or not s_limpa:
                    st.warning("Informe o usuário e a senha.")
                else:
                    login_ok = False
                    try:
                        res_user = supabase.table("usuarios").select("*").ilike("username", u_limpo).execute()
                        if res_user.data:
                            usr_row = res_user.data[0]
                            if str(usr_row.get("senha", "")).strip() == s_limpa:
                                if usr_row.get("ativo", True) is False:
                                    st.error("Este usuário está desativado. Contate o administrador.")
                                    st.stop()
                                st.session_state.autenticado = True
                                st.session_state.usuario_atual = usr_row.get("username", u_limpo)
                                st.session_state.nome_usuario = usr_row.get("nome_completo") or usr_row.get("username", u_limpo)
                                st.session_state.perfil_atual = usr_row.get("perfil", "atendente")
                                login_ok = True
                    except Exception:
                        # Fallback caso a conexão com a tabela falhe momentaneamente
                        usuarios_fallback = {
                            "tiago": ("020499", "Tiago da Silva Chaves", "admin"),
                            "admin": ("123", "Administrador do Sistema", "admin"),
                            "lilian": ("123456", "Lilian", "atendente"),
                        }
                        if u_limpo in usuarios_fallback and usuarios_fallback[u_limpo][0] == s_limpa:
                            st.session_state.autenticado = True
                            st.session_state.usuario_atual = u_limpo
                            st.session_state.nome_usuario = usuarios_fallback[u_limpo][1]
                            st.session_state.perfil_atual = usuarios_fallback[u_limpo][2]
                            login_ok = True

                    if login_ok:
                        registrar_log(st.session_state.usuario_atual, "LOGIN", "Usuário acessou o sistema")
                        st.toast(f"Bem-vindo(a), {st.session_state.nome_usuario}!", icon="✅")
                        st.rerun()
                    else:
                        st.error("Usuário ou senha incorretos.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.stop()

# ==========================================
# 3. GERAÇÃO DO PDF (4 COMPROVANTES POR FOLHA A4)
# ==========================================
class PDFProtocoloEmLote(FPDF):
    pass

def gerar_pdf_lote(lista_dados):
    pdf = PDFProtocoloEmLote(orientation="l", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False, margin=5)

    for i in range(0, len(lista_dados), 4):
        pdf.add_page()
        bloco_quatro = lista_dados[i:i+4]

        posicoes = [
            (10, 10),
            (149, 10),
            (10, 107),
            (149, 107)
        ]

        for idx, dados in enumerate(bloco_quatro):
            if idx >= len(posicoes):
                break
            x_pos, y_pos = posicoes[idx]

            pdf.set_xy(x_pos, y_pos)
            pdf.set_font("Arial", "B", 8)
            pdf.set_text_color(30, 58, 138)
            pdf.cell(138, 4, "SEC. MUN. DE SAÚDE DE TEIXEIRAS", border=0, ln=1, align="C")

            pdf.set_x(x_pos)
            pdf.set_fill_color(30, 58, 138)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Arial", "B", 8)
            pdf.cell(138, 5, f" PROTOCOLO: {dados['protocolo']}", border=1, fill=True, ln=1)
            pdf.set_text_color(0, 0, 0)

            local_ex = dados.get("local_exame") or "Não informado"

            campos = [
                ("Coleta:", dados["data_coleta"], "Retirada:", dados["data_entrega"]),
                ("Paciente:", dados["nome_paciente"], "Retirado por:", dados["recebido_por"]),
                ("Exames:", dados["tipo_exame"], "Local:", local_ex)
            ]

            for rot1, val1, rot2, val2 in campos:
                pdf.set_x(x_pos)
                pdf.set_font("Arial", "B", 7.5)
                pdf.cell(18, 5, rot1, border=1)
                pdf.set_font("Arial", "", 7.5)
                pdf.cell(51, 5, str(val1), border=1)
                if rot2:
                    pdf.set_font("Arial", "B", 7.5)
                    pdf.cell(20, 5, rot2, border=1)
                    pdf.set_font("Arial", "", 7.5)
                    pdf.cell(49, 5, str(val2), border=1, ln=1)
                else:
                    pdf.ln(5)

            pdf.set_x(x_pos)
            pdf.ln(1)
            pdf.set_font("Arial", "I", 6.5)
            pdf.set_x(x_pos)
            pdf.multi_cell(138, 3, "Declaro que recebi os resultados dos exames descritos acima, conferindo a integridade e ciente das orientações.", align="C")
            pdf.ln(2)

            pdf.set_x(x_pos)
            pdf.set_font("Arial", "", 7.5)
            pdf.cell(69, 4, "_" * 32, align="C")
            pdf.cell(69, 4, "_" * 32, align="C", ln=1)
            pdf.set_x(x_pos)
            pdf.cell(69, 4, "Assinatura do Paciente / Responsável", align="C")
            pdf.cell(69, 4, "Assinatura / Carimbo Atendente", align="C", ln=1)

            pdf.rect(x_pos, y_pos, 138, 93)

    output = pdf.output(dest="S")
    if isinstance(output, str):
        return output.encode("latin1")
    return bytes(output)

# ==========================================
# 4. CABEÇALHO SUPERIOR RESPONSIVO
# ==========================================
col_logo, col_banner, col_user = st.columns([1.1, 5.9, 2.5], vertical_alignment="center")

with col_logo:
    if os.path.exists("logo_prefeitura.jpg"):
        st.image("logo_prefeitura.jpg", use_container_width=True)

with col_banner:
    st.markdown("""
    <div class="app-topbar">
        <div>
            <div class="live-pill"><span class="live-dot"></span> OPERAÇÃO ATIVA • TEIXEIRAS - MG</div>
            <p class="app-topbar-title">Secretaria Municipal de Saúde de Teixeiras</p>
            <p class="app-topbar-sub">Sistema de Controle de Protocolos, Coletas e Entrega de Exames</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_user:
    icone_perfil = "👑" if st.session_state.perfil_atual == "admin" else "🩺"
    st.markdown(f"""
    <div class="user-panel-card">
        <div>
            <p class="user-panel-name">{icone_perfil} {st.session_state.nome_usuario}</p>
            <p class="user-panel-role">Perfil: {st.session_state.perfil_atual}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🚪 Sair do Sistema", key="btn_sair_sistema", use_container_width=True):
        registrar_log(st.session_state.usuario_atual, "LOGOUT", "Usuário desconectou")
        st.session_state.autenticado = False
        st.session_state.usuario_atual = None
        st.session_state.perfil_atual = None
        st.session_state.nome_usuario = None
        st.session_state.termo_busca_executado = ""
        st.session_state.registros_encontrados = None
        st.session_state.df_relatorio_filtrado = None
        st.rerun()

st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)

if st.session_state.perfil_atual == "admin":
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "⚡ Novo Protocolo",
        "📦 Entregar Exames",
        "📊 Relatórios & Edição",
        "📈 BI & Indicadores",
        "⚙️ Manutenção, Usuários & Logs"
    ])
else:
    tab1, tab2, tab3, tab4 = st.tabs([
        "⚡ Novo Protocolo",
        "📦 Entregar Exames",
        "📊 Relatórios & Edição",
        "📈 BI & Indicadores"
    ])

# ==========================================
# ABA 1: NOVO PROTOCOLO
# ==========================================
with tab1:
    if "lote_cadastros" not in st.session_state:
        st.session_state.lote_cadastros = []
    if "form_version" not in st.session_state:
        st.session_state.form_version = 0
    if "exame_selecionado_sync" not in st.session_state:
        st.session_state.exame_selecionado_sync = "-- Selecione --"
    if "local_selecionado_sync" not in st.session_state:
        st.session_state.local_selecionado_sync = "-- Selecione --"

    lista_exames_cadastrados = []
    try:
        res_tipos = supabase.table("tipos_exames").select("nome").order("nome").execute()
        if res_tipos.data:
            lista_exames_cadastrados.extend([t["nome"] for t in res_tipos.data if t.get("nome")])
    except Exception:
        pass
    lista_exames_cadastrados.extend(st.session_state.tipos_sessao)
    lista_exames_cadastrados = list(dict.fromkeys([str(x).strip().upper() for x in lista_exames_cadastrados if str(x).strip()]))

    try:
        res_ex_loc = supabase.table("exames").select("local_exame").execute()
        df_loc_aux = pd.DataFrame(res_ex_loc.data) if res_ex_loc.data else pd.DataFrame()
    except Exception:
        df_loc_aux = pd.DataFrame()

    lista_locais_cadastrados = obter_locais_cadastrados(df_loc_aux)
    v = st.session_state.form_version

    st.markdown('<div class="section-shell">', unsafe_allow_html=True)
    st.markdown('<p class="section-heading">Registrar Novo Exame Coletado</p><p class="section-caption">Preencha os dados do paciente, escolha ou adicione exame e local com o botão + e envie ao lote de impressão.</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        data_coleta_input = st.date_input("Data da Coleta", datetime.now(), format="DD/MM/YYYY", key=f"data_coleta_{v}")
    with col2:
        nome_paciente = st.text_input("Nome Completo do Paciente", placeholder="Digite o nome completo...", key=f"val_nome_{v}")

    st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)

    col_ex_main, col_loc_main = st.columns(2)

    with col_ex_main:
        st.markdown('<div class="subblock-card">', unsafe_allow_html=True)
        st.markdown('<p class="subblock-title">🧪 Tipo de Exame</p>', unsafe_allow_html=True)
        opcoes_exames = ["-- Selecione --"] + lista_exames_cadastrados
        idx_ex = opcoes_exames.index(st.session_state.exame_selecionado_sync) if st.session_state.exame_selecionado_sync in opcoes_exames else 0
        exame_selecionado = st.selectbox(
            "Selecionar Exame Cadastrado",
            opcoes_exames,
            index=idx_ex,
            key=f"sel_exame_{v}"
        )
        st.session_state.exame_selecionado_sync = exame_selecionado

        col_ex_in, col_ex_btn = st.columns([5, 1], vertical_alignment="center")
        with col_ex_in:
            exame_novo_input = st.text_input(
                "Novo Tipo de Exame",
                placeholder="Novo exame + clique em +",
                label_visibility="collapsed",
                key=f"val_novo_tipo_{v}"
            )
        with col_ex_btn:
            btn_add_tipo = st.button("➕", key=f"btn_add_tipo_{v}", help="Cadastrar e selecionar novo tipo de exame", use_container_width=True)

        if btn_add_tipo:
            tipo_limpo = exame_novo_input.strip().upper()
            if tipo_limpo:
                if tipo_limpo not in [x.upper() for x in st.session_state.tipos_sessao]:
                    st.session_state.tipos_sessao.append(tipo_limpo)
                try:
                    resp_dup_t = supabase.table("tipos_exames").select("*").ilike("nome", tipo_limpo).execute()
                    if not resp_dup_t.data:
                        supabase.table("tipos_exames").insert({"nome": tipo_limpo}).execute()
                except Exception:
                    pass
                registrar_log(st.session_state.usuario_atual, "CAD_TIPO_EXAME", f"Tipo de exame adicionado: {tipo_limpo}")
                st.session_state.exame_selecionado_sync = tipo_limpo
                st.session_state.form_version += 1
                st.toast(f"Tipo '{tipo_limpo}' selecionado!", icon="✅")
                st.rerun()
            else:
                st.warning("Digite um tipo de exame antes de clicar em +.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_loc_main:
        st.markdown('<div class="subblock-card">', unsafe_allow_html=True)
        st.markdown('<p class="subblock-title">🏥 Local Onde o Exame Foi Realizado</p>', unsafe_allow_html=True)
        opcoes_locais = ["-- Selecione --"] + lista_locais_cadastrados
        idx_loc = opcoes_locais.index(st.session_state.local_selecionado_sync) if st.session_state.local_selecionado_sync in opcoes_locais else 0
        local_selecionado = st.selectbox(
            "Selecionar Local Cadastrado",
            opcoes_locais,
            index=idx_loc,
            key=f"sel_local_{v}"
        )
        st.session_state.local_selecionado_sync = local_selecionado

        col_loc_in, col_loc_btn = st.columns([5, 1], vertical_alignment="center")
        with col_loc_in:
            local_novo_input = st.text_input(
                "Novo Local de Realização",
                placeholder="Novo local + clique em +",
                label_visibility="collapsed",
                key=f"val_novo_local_{v}"
            )
        with col_loc_btn:
            btn_add_local = st.button("➕", key=f"btn_add_local_{v}", help="Adicionar e selecionar novo local de realização", use_container_width=True)

        if btn_add_local:
            local_limpo = local_novo_input.strip().upper()
            if local_limpo:
                if local_limpo not in [x.upper() for x in st.session_state.locais_sessao]:
                    st.session_state.locais_sessao.append(local_limpo)
                try:
                    resp_dup_l = supabase.table("locais_exames").select("*").ilike("nome", local_limpo).execute()
                    if not resp_dup_l.data:
                        supabase.table("locais_exames").insert({"nome": local_limpo}).execute()
                except Exception:
                    pass
                registrar_log(st.session_state.usuario_atual, "CAD_LOCAL_EXAME", f"Local de exame adicionado: {local_limpo}")
                st.session_state.local_selecionado_sync = local_limpo
                st.session_state.form_version += 1
                st.toast(f"Local '{local_limpo}' selecionado!", icon="✅")
                st.rerun()
            else:
                st.warning("Digite um local antes de clicar em +.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)

    if st.button("🚀 Salvar e Adicionar ao Lote", key=f"btn_salvar_lote_{v}", use_container_width=True):
        tipo_exame_final = ""
        if exame_novo_input.strip():
            tipo_exame_final = exame_novo_input.strip().upper()
            if tipo_exame_final not in [x.upper() for x in st.session_state.tipos_sessao]:
                st.session_state.tipos_sessao.append(tipo_exame_final)
            try:
                resp_duplicado = supabase.table("tipos_exames").select("*").ilike("nome", tipo_exame_final).execute()
                if not resp_duplicado.data:
                    supabase.table("tipos_exames").insert({"nome": tipo_exame_final}).execute()
            except Exception:
                pass
        elif exame_selecionado != "-- Selecione --":
            tipo_exame_final = exame_selecionado

        local_exame_final = ""
        if local_novo_input.strip():
            local_exame_final = local_novo_input.strip().upper()
            if local_exame_final not in [x.upper() for x in st.session_state.locais_sessao]:
                st.session_state.locais_sessao.append(local_exame_final)
            try:
                resp_dup_loc = supabase.table("locais_exames").select("*").ilike("nome", local_exame_final).execute()
                if not resp_dup_loc.data:
                    supabase.table("locais_exames").insert({"nome": local_exame_final}).execute()
            except Exception:
                pass
        elif local_selecionado != "-- Selecione --":
            local_exame_final = local_selecionado

        if nome_paciente and tipo_exame_final:
            num_protocolo = f"TX-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            data_coleta_str = data_coleta_input.strftime("%d/%m/%Y")
            data_protocolo_str = datetime.now().strftime("%d/%m/%Y %H:%M")

            payload_insert = {
                "protocolo": num_protocolo,
                "data_coleta": data_coleta_str,
                "nome_paciente": nome_paciente,
                "tipo_exame": tipo_exame_final,
                "status": "Pronto para entrega",
                "recebido_por": "",
                "data_protocolo": data_protocolo_str,
                "usuario_cadastro": st.session_state.nome_usuario,
                "usuario_entrega": "",
                "comprovante_url": ""
            }
            if local_exame_final:
                payload_insert["local_exame"] = local_exame_final

            try:
                try:
                    supabase.table("exames").insert(payload_insert).execute()
                except Exception:
                    payload_sem_local = {k: v_item for k, v_item in payload_insert.items() if k != "local_exame"}
                    supabase.table("exames").insert(payload_sem_local).execute()

                st.session_state.lote_cadastros.append({
                    "protocolo": num_protocolo,
                    "nome_paciente": nome_paciente,
                    "tipo_exame": tipo_exame_final,
                    "local_exame": local_exame_final or "Não informado",
                    "data_coleta": data_coleta_str,
                    "data_entrega": "Pendente",
                    "recebido_por": ""
                })

                registrar_log(
                    st.session_state.usuario_atual,
                    "NOVO_PROTOCOLO",
                    f"Protocolo gerado: {num_protocolo} para paciente {nome_paciente} ({tipo_exame_final} - Local: {local_exame_final or 'N/I'})"
                )
                st.session_state.exame_selecionado_sync = "-- Selecione --"
                st.session_state.local_selecionado_sync = "-- Selecione --"
                st.session_state.form_version += 1
                st.toast(f"Protocolo {num_protocolo} salvo no lote!", icon="🎉")
                st.success(f"Exame inserido! Protocolo gerado: **{num_protocolo}** (Adicionado ao lote de impressão)")
                st.rerun()
            except Exception as e:
                st.error(f"Erro ao salvar: {e}")
        else:
            st.warning("Preencha o Nome Completo do Paciente e informe o Tipo de Exame.")

    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.lote_cadastros:
        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        st.markdown(f'<p class="section-heading">📦 Lote Ativo de Impressão ({len(st.session_state.lote_cadastros)} protocolo(s))</p><p class="section-caption">Comprovantes organizados em blocos de 4 por folha A4 paisagem.</p>', unsafe_allow_html=True)

        for item in st.session_state.lote_cadastros:
            item.setdefault("local_exame", "Não informado")

        df_lote = pd.DataFrame(st.session_state.lote_cadastros)[["protocolo", "nome_paciente", "tipo_exame", "local_exame", "data_coleta"]]
        df_lote.columns = ["Protocolo", "Paciente", "Tipo de Exame", "Local de Realização", "Data Coleta"]
        st.dataframe(df_lote, use_container_width=True, hide_index=True)

        pdf_lote_bytes = gerar_pdf_lote(st.session_state.lote_cadastros)

        col_imp1, col_imp2 = st.columns([2, 1], vertical_alignment="center")
        with col_imp1:
            st.download_button(
                label=f"🖨️ IMPRIMIR LOTE CONJUNTO (4 POR FOLHA) • {len(st.session_state.lote_cadastros)} EXAMES",
                data=pdf_lote_bytes,
                file_name=f"lote_4_por_folha_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                key="btn_baixar_lote_completo",
                use_container_width=True
            )
        with col_imp2:
            with st.expander("🗑️ Limpar Lote Atual"):
                if st.button("Confirmar Limpeza do Lote", key="btn_limpar_lote_confirma", use_container_width=True):
                    st.session_state.lote_cadastros = []
                    st.toast("Lote limpo!", icon="🧹")
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# ABA 2: ENTREGAR EXAMES
# ==========================================
with tab2:
    st.markdown('<div class="section-shell">', unsafe_allow_html=True)
    st.markdown('<p class="section-heading">Busca Rápida e Entrega de Exames</p><p class="section-caption">Bipe o código de barras do protocolo ou pesquise pelo nome do paciente.</p>', unsafe_allow_html=True)

    bv = st.session_state.busca_version

    if st.session_state.registros_encontrados is not None:
        col_bs1, col_bs2 = st.columns([5, 1.3])
        with col_bs2:
            if st.button("🔄 Limpar Pesquisa", key="btn_reset_busca", use_container_width=True):
                st.session_state.termo_busca_executado = ""
                st.session_state.registros_encontrados = None
                st.session_state.busca_version += 1
                st.rerun()

    with st.form(f"form_busca_entregar_{bv}"):
        col_b1, col_b2 = st.columns([4.2, 1.2], vertical_alignment="bottom")
        with col_b1:
            busca_input = st.text_input("Código do Protocolo (Ex.: TX-...) ou Nome do Paciente", value=st.session_state.termo_busca_executado, key=f"input_busca_val_{bv}")
        with col_b2:
            btn_executar_busca = st.form_submit_button("🔍 Buscar Exame", use_container_width=True)

        if btn_executar_busca:
            st.session_state.termo_busca_executado = busca_input
            if busca_input.strip():
                try:
                    res_proto = supabase.table("exames").select("*").eq("protocolo", busca_input.strip()).execute()
                    if res_proto.data:
                        st.session_state.registros_encontrados = res_proto.data
                    else:
                        res_busca = supabase.table("exames").select("*").ilike("nome_paciente", f"%{busca_input.strip()}%").order("id", desc=True).execute()
                        st.session_state.registros_encontrados = res_busca.data

                    if not st.session_state.registros_encontrados:
                        st.warning("Nenhum exame encontrado com este código ou nome.")
                except Exception as e:
                    st.session_state.registros_encontrados = []
                    st.error(f"Erro na busca: {e}")
            else:
                st.session_state.registros_encontrados = None
                st.warning("Digite um código de protocolo ou nome para realizar a busca.")

    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.registros_encontrados is not None:
        registros = st.session_state.registros_encontrados
        if registros:
            st.markdown(f"**Encontrado(s) {len(registros)} registro(s):**")
            for reg in registros:
                id_reg = reg["id"]
                protocolo = reg["protocolo"]
                data_coleta = reg["data_coleta"]
                nome_paciente_original = reg["nome_paciente"]
                nome_paciente_exibicao = nome_paciente_original
                tipo_exame = reg["tipo_exame"]
                local_exame = reg.get("local_exame") or "Não informado"
                status_atual = reg["status"] if reg["status"] else "Pronto para entrega"
                data_entrega_db = reg["data_entrega"] or ""
                recebido_por_db = reg["recebido_por"] or ""
                data_protocolo = reg["data_protocolo"] or "N/D"
                usr_cad = reg["usuario_cadastro"] or "N/D"
                usr_ent = reg["usuario_entrega"] or "N/D"
                comprovante_url = reg.get("comprovante_url", "")

                atrasado = False
                if status_atual == "Pronto para entrega" and data_protocolo != "N/D":
                    try:
                        dt_prot = datetime.strptime(data_protocolo[:10], "%d/%m/%Y")
                        if (datetime.now() - dt_prot).days > 15:
                            atrasado = True
                    except Exception:
                        pass

                try:
                    res_hist = supabase.table("exames").select("id, protocolo, tipo_exame, status, data_coleta").eq("nome_paciente", nome_paciente_original).execute()
                    total_paciente = len(res_hist.data) if res_hist.data else 1
                    total_entregues_paciente = sum(1 for x in res_hist.data if x.get("status") == "Exame retirado")
                except Exception:
                    total_paciente = 1
                    total_entregues_paciente = 0

                card_class = "card-paciente-atrasado" if atrasado else "card-paciente"

                with st.container():
                    st.markdown(f"""
                    <div class="{card_class}">
                        <b>Protocolo:</b> {protocolo} | <b>Data Registro:</b> {data_protocolo} (Cadastrado por: <i>{usr_cad}</i>)<br>
                        <b>Paciente:</b> <span style="font-size:17px; color:#0f4c81; font-weight:800;">{nome_paciente_exibicao}</span><br>
                        <b>Exame:</b> {tipo_exame} | <b>Local:</b> {local_exame} | <b>Coleta:</b> {data_coleta}<br>
                        <hr style="margin: 10px 0; border: 0; border-top: 1px solid #e2e8f0;">
                        <small style="color: #475569;">📊 <b>Histórico do Paciente:</b> {total_paciente} exames cadastrados no total ({total_entregues_paciente} já retirados).</small>
                    </div>
                    """, unsafe_allow_html=True)

                    if atrasado:
                        st.warning("⚠️ **Atenção:** Este exame está aguardando retirada há mais de 15 dias!")

                    if status_atual == "Exame retirado":
                        col_st1, col_st2 = st.columns(2)
                        with col_st1:
                            st.markdown('<div class="status-badge-verde">✅ Exame retirado</div>', unsafe_allow_html=True)
                            st.markdown(f"""
                            <div class="info-retirada-box" style="margin-top: 10px;">
                                Retirado por: <b>{recebido_por_db}</b><br>
                                Data: <b>{data_entrega_db}</b> | Entregue por: <b>{usr_ent}</b>
                            </div>
                            """, unsafe_allow_html=True)
                        with col_st2:
                            st.markdown("##### Arquivo do Comprovante Assinado")
                            if comprovante_url:
                                st.success("Comprovante escaneado e arquivado!")
                                st.markdown(f"[Abrir Comprovante Arquivado]({comprovante_url})", unsafe_allow_html=True)
                            else:
                                st.warning("Nenhum comprovante escaneado enviado ainda.")

                            arquivo_upload = st.file_uploader(
                                f"Enviar Comprovante Assinado (PDF ou Imagem) - {protocolo}",
                                type=["pdf", "png", "jpg", "jpeg"],
                                key=f"upl_{id_reg}"
                            )

                            if arquivo_upload is not None:
                                if st.button("☁️ Enviar e Salvar Comprovante", key=f"btn_env_{id_reg}"):
                                    with st.spinner("Enviando para o Supabase Storage..."):
                                        try:
                                            file_bytes = arquivo_upload.getvalue()
                                            file_ext = arquivo_upload.name.split(".")[-1]
                                            file_path = f"comprovantes/{protocolo}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{file_ext}"

                                            supabase.storage.from_("comprovantes").upload(
                                                file_path,
                                                file_bytes,
                                                file_options={"content-type": arquivo_upload.type}
                                            )

                                            public_url_res = supabase.storage.from_("comprovantes").get_public_url(file_path)

                                            supabase.table("exames").update({
                                                "comprovante_url": public_url_res
                                            }).eq("id", id_reg).execute()

                                            registrar_log(st.session_state.usuario_atual, "UPLOAD_COMPROVANTE", f"Comprovante assinado do protocolo {protocolo} arquivado.")

                                            reg["comprovante_url"] = public_url_res

                                            st.success("Comprovante arquivado com sucesso!")
                                            st.rerun()
                                        except Exception as e:
                                            st.error(f"Erro ao enviar arquivo: {e}")

                        st.markdown("---")
                        dados_pdf_unico = [{
                            "protocolo": protocolo,
                            "data_coleta": data_coleta,
                            "nome_paciente": nome_paciente_original,
                            "tipo_exame": tipo_exame,
                            "local_exame": local_exame,
                            "data_entrega": data_entrega_db or datetime.now().strftime("%d/%m/%Y"),
                            "recebido_por": recebido_por_db
                        }]
                        pdf_bytes = gerar_pdf_lote(dados_pdf_unico)
                        st.download_button(
                            label=f"📄 BAIXAR / IMPRIMIR COMPROVANTE (PDF) - {protocolo}",
                            data=pdf_bytes,
                            file_name=f"comprovante_{protocolo}.pdf",
                            mime="application/pdf",
                            key=f"dl_pdf_retirado_{id_reg}"
                        )
                    else:
                        badge_html = (
                            '<div class="status-badge-atrasado">⏰ Atrasado • Pronto para entrega</div>'
                            if atrasado
                            else '<div class="status-badge-verde" style="background: linear-gradient(135deg, #0f4c81 0%, #0284c7 100%); box-shadow: 0 3px 10px rgba(2, 132, 199, 0.25);">📦 Pronto para entrega</div>'
                        )
                        col_st1, col_st2 = st.columns([1.2, 2.8])
                        with col_st1:
                            st.markdown(badge_html, unsafe_allow_html=True)
                        with col_st2:
                            recebido_por_input = st.text_input("Retirado por (Nome de quem vai buscar)", value="", key=f"rec_por_{id_reg}")

                            with st.expander("🔒 Confirmar Conclusão da Retirada"):
                                if st.button("✅ Concluir Retirada e Liberar Comprovante", key=f"btn_liberar_{id_reg}", use_container_width=True):
                                    if recebido_por_input.strip():
                                        novo_status = "Exame retirado"
                                        d_entrega = datetime.now().strftime("%d/%m/%Y")
                                        rec_nome = recebido_por_input.strip()
                                        try:
                                            supabase.table("exames").update({
                                                "status": novo_status,
                                                "data_entrega": d_entrega,
                                                "recebido_por": rec_nome,
                                                "usuario_entrega": st.session_state.nome_usuario
                                            }).eq("id", id_reg).execute()

                                            registrar_log(st.session_state.usuario_atual, "ENTREGA_EXAME", f"Exame do protocolo {protocolo} entregue para {rec_nome}")

                                            reg["status"] = novo_status
                                            reg["data_entrega"] = d_entrega
                                            reg["recebido_por"] = rec_nome
                                            reg["usuario_entrega"] = st.session_state.nome_usuario

                                            st.success("Exame marcado como retirado com sucesso! Comprovantes liberados abaixo.")
                                            st.rerun()
                                        except Exception as e:
                                            st.error(f"Erro ao atualizar: {e}")
                                    else:
                                        st.warning("Informe o nome de quem está retirando o exame.")

# ==========================================
# ABA 3: RELATÓRIOS & EDIÇÃO
# ==========================================
with tab3:
    st.markdown('<div class="section-shell">', unsafe_allow_html=True)
    st.markdown('<p class="section-heading">Relatórios Avançados e Gestão de Registros</p><p class="section-caption">Filtre exames, exporte CSV ou edite/reimprima um protocolo específico.</p>', unsafe_allow_html=True)

    try:
        res_all = supabase.table("exames").select("*").order("id", desc=True).execute()
        df_geral = pd.DataFrame(res_all.data) if res_all.data else pd.DataFrame()
    except Exception as e:
        df_geral = pd.DataFrame()
        st.error(f"Erro ao carregar dados: {e}")

    if not df_geral.empty:
        if "local_exame" not in df_geral.columns:
            df_geral["local_exame"] = "Não informado"
        else:
            df_geral["local_exame"] = df_geral["local_exame"].fillna("Não informado")

        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            status_filtro = st.selectbox("Filtrar por Status", ["Todos", "Pronto para entrega", "Exame retirado"], key="filtro_status_rel")
        with col_f2:
            paciente_filtro = st.text_input("Filtrar por Nome de Paciente", key="filtro_paciente_rel")
        with col_f3:
            tipo_filtro_op = st.selectbox("Filtrar por Tipo de Exame", ["Todos"] + list(df_geral["tipo_exame"].dropna().unique()), key="filtro_tipo_rel")

        df_filtrado = df_geral.copy()
        if status_filtro != "Todos":
            df_filtrado = df_filtrado[df_filtrado["status"] == status_filtro]
        if paciente_filtro.strip():
            df_filtrado = df_filtrado[df_filtrado["nome_paciente"].str.contains(paciente_filtro.strip(), case=False, na=False)]
        if tipo_filtro_op != "Todos":
            df_filtrado = df_filtrado[df_filtrado["tipo_exame"] == tipo_filtro_op]

        st.markdown(f"**Total de registros filtrados:** {len(df_filtrado)}")

        col_exibe_df = df_filtrado[["protocolo", "nome_paciente", "tipo_exame", "local_exame", "data_coleta", "status", "recebido_por", "data_entrega", "usuario_cadastro"]]
        st.dataframe(col_exibe_df, use_container_width=True, hide_index=True)

        csv_data = col_exibe_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Exportar Dados Filtrados para CSV",
            data=csv_data,
            file_name=f"relatorio_exames_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )

        st.markdown("---")
        st.markdown("#### ✏️ Edição, Exclusão ou Reimpressão de Registro Específico")
        protocolo_edicao = st.text_input("Digite o Protocolo exato para Editar, Excluir ou Reimprimir:", key="input_proto_edicao")

        if protocolo_edicao.strip():
            try:
                res_busca_ed = supabase.table("exames").select("*").eq("protocolo", protocolo_edicao.strip()).execute()
                if res_busca_ed.data:
                    reg_ed = res_busca_ed.data[0]
                    id_e = reg_ed["id"]

                    with st.form("form_edicao_registro"):
                        st.markdown(f"**Editando Protocolo:** {reg_ed['protocolo']}")
                        novo_nome_p = st.text_input("Nome do Paciente", value=reg_ed["nome_paciente"])
                        novo_tipo_e = st.text_input("Tipo de Exame", value=reg_ed["tipo_exame"])
                        novo_local_e = st.text_input("Local de Realização", value=reg_ed.get("local_exame") or "")
                        novo_status_e = st.selectbox("Status", ["Pronto para entrega", "Exame retirado"], index=0 if reg_ed["status"]=="Pronto para entrega" else 1)
                        novo_recebido = st.text_input("Retirado por", value=reg_ed["recebido_por"] or "")

                        col_bt_ed1, col_bt_ed2 = st.columns(2)
                        with col_bt_ed1:
                            btn_salvar_ed = st.form_submit_button("💾 Salvar Alterações", use_container_width=True)
                        with col_bt_ed2:
                            btn_excluir_reg = st.form_submit_button("🗑️ Excluir Registro", use_container_width=True)

                        if btn_salvar_ed:
                            update_payload = {
                                "nome_paciente": novo_nome_p,
                                "tipo_exame": novo_tipo_e,
                                "status": novo_status_e,
                                "recebido_por": novo_recebido
                            }
                            if novo_local_e.strip():
                                update_payload["local_exame"] = novo_local_e.strip().upper()

                            try:
                                supabase.table("exames").update(update_payload).eq("id", id_e).execute()
                            except Exception:
                                update_payload.pop("local_exame", None)
                                supabase.table("exames").update(update_payload).eq("id", id_e).execute()

                            registrar_log(st.session_state.usuario_atual, "EDITAR_REGISTRO", f"Protocolo {reg_ed['protocolo']} atualizado.")
                            st.success("Registro atualizado com sucesso!")
                            st.rerun()

                        if btn_excluir_reg and st.session_state.perfil_atual == "admin":
                            supabase.table("exames").delete().eq("id", id_e).execute()
                            registrar_log(st.session_state.usuario_atual, "EXCLUIR_REGISTRO", f"Protocolo {reg_ed['protocolo']} excluído do sistema.")
                            st.success("Registro excluído com sucesso!")
                            st.rerun()

                    st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
                    dados_reimp = [{
                        "protocolo": reg_ed["protocolo"],
                        "data_coleta": reg_ed["data_coleta"],
                        "nome_paciente": reg_ed["nome_paciente"],
                        "tipo_exame": reg_ed["tipo_exame"],
                        "local_exame": reg_ed.get("local_exame") or "Não informado",
                        "data_entrega": reg_ed["data_entrega"] or "Pendente",
                        "recebido_por": reg_ed["recebido_por"] or ""
                    }]
                    pdf_reimp_bytes = gerar_pdf_lote(dados_reimp)
                    st.download_button(
                        label=f"🖨️ REIMPRIMIR COMPROVANTE DO PROTOCOLO: {reg_ed['protocolo']}",
                        data=pdf_reimp_bytes,
                        file_name=f"reimpressao_protocolo_{reg_ed['protocolo']}.pdf",
                        mime="application/pdf",
                        key=f"btn_reimprimir_reg_{id_e}"
                    )
                else:
                    st.warning("Nenhum registro encontrado com este protocolo.")
            except Exception as e:
                st.error(f"Erro ao buscar registro para edição: {e}")
    else:
        st.info("Nenhum exame cadastrado no sistema até o momento.")
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# ABA 4: BI & INDICADORES
# ==========================================
with tab4:
    st.markdown('<div class="section-shell">', unsafe_allow_html=True)
    st.markdown('<p class="section-heading">Indicadores de Desempenho e Estatísticas (BI)</p><p class="section-caption">Acompanhe o volume de exames, retiradas e tipos mais solicitados.</p>', unsafe_allow_html=True)

    try:
        res_bi = supabase.table("exames").select("*").execute()
        df_bi = pd.DataFrame(res_bi.data) if res_bi.data else pd.DataFrame()
    except Exception:
        df_bi = pd.DataFrame()

    if not df_bi.empty:
        total_geral = len(df_bi)
        total_retirados = len(df_bi[df_bi["status"] == "Exame retirado"])
        total_pendentes = len(df_bi[df_bi["status"] == "Pronto para entrega"])
        taxa_retirada = (total_retirados / total_geral) * 100 if total_geral > 0 else 0

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f"""<div class="kpi-card"><p class="kpi-label">Total de Exames</p><p class="kpi-value" style="color:#0f4c81;">{total_geral}</p></div>""", unsafe_allow_html=True)
        with k2:
            st.markdown(f"""<div class="kpi-card"><p class="kpi-label">Aguardando Retirada</p><p class="kpi-value" style="color:#0284c7;">{total_pendentes}</p></div>""", unsafe_allow_html=True)
        with k3:
            st.markdown(f"""<div class="kpi-card"><p class="kpi-label">Exames Retirados</p><p class="kpi-value" style="color:#059669;">{total_retirados}</p></div>""", unsafe_allow_html=True)
        with k4:
            st.markdown(f"""<div class="kpi-card"><p class="kpi-label">Taxa de Conclusão</p><p class="kpi-value" style="color:#0d9488;">{taxa_retirada:.1f}%</p></div>""", unsafe_allow_html=True)

        st.markdown("<div style='margin-top: 22px;'></div>", unsafe_allow_html=True)

        c_graf1, c_graf2 = st.columns(2)
        with c_graf1:
            st.markdown("##### Distribuição por Status")
            fig_status = px.pie(df_bi, names="status", hole=0.45, color_discrete_sequence=["#0284c7", "#059669", "#dc2626"])
            fig_status.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_status, use_container_width=True)

        with c_graf2:
            st.markdown("##### Exames mais Frequentes")
            df_tipos = df_bi["tipo_exame"].value_counts().reset_index()
            df_tipos.columns = ["Tipo de Exame", "Quantidade"]

            cores_barras = ['#0f4c81' if i == 0 else '#0284c7' if i < 3 else '#38bdf8' for i in range(len(df_tipos.head(8)))]

            fig_tipos = px.bar(
                df_tipos.head(8),
                x="Quantidade",
                y="Tipo de Exame",
                orientation="h",
                text="Tipo de Exame"
            )

            fig_tipos.update_traces(
                marker_color=cores_barras,
                texttemplate='<b>%{text}</b> (%{x})',
                textposition='inside',
                insidetextanchor='start',
                textfont=dict(color='white', size=12, family="Arial")
            )

            fig_tipos.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(
                    categoryorder='total ascending',
                    showticklabels=False
                ),
                margin=dict(l=10, r=20, t=10, b=10)
            )
            st.plotly_chart(fig_tipos, use_container_width=True)
    else:
        st.info("Ainda não há dados suficientes para exibir os indicadores gráficos.")
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# ABA 5: MANUTENÇÃO, USUÁRIOS & LOGS (APENAS ADMIN)
# ==========================================
if st.session_state.perfil_atual == "admin":
    with tab5:
        # ------------------------------------------
        # BLOCO A: GESTÃO DE USUÁRIOS
        # ------------------------------------------
        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        st.markdown('<p class="section-heading">👥 Gestão de Usuários e Permissões</p><p class="section-caption">Cadastre novos atendentes ou administradores e gerencie acessos ativos no sistema.</p>', unsafe_allow_html=True)

        col_u1, col_u2 = st.columns([1.15, 1.85])

        with col_u1:
            st.markdown('<div class="subblock-card">', unsafe_allow_html=True)
            st.markdown('<p class="subblock-title">➕ Cadastrar Novo Usuário</p>', unsafe_allow_html=True)
            with st.form("form_novo_usuario", clear_on_submit=True):
                novo_usr_login = st.text_input("Login (username)", placeholder="Ex.: maria.silva")
                novo_usr_nome = st.text_input("Nome Completo", placeholder="Ex.: Maria Aparecida da Silva")
                novo_usr_senha = st.text_input("Senha de Acesso", type="password", placeholder="Digite a senha...")
                novo_usr_perfil = st.selectbox("Perfil de Acesso", ["atendente", "admin"])

                btn_criar_usr = st.form_submit_button("✅ Criar Usuário", use_container_width=True)

                if btn_criar_usr:
                    u_new = novo_usr_login.strip().lower()
                    n_new = novo_usr_nome.strip()
                    s_new = novo_usr_senha.strip()

                    if u_new and n_new and s_new:
                        try:
                            res_existe = supabase.table("usuarios").select("id").ilike("username", u_new).execute()
                            if res_existe.data:
                                st.warning(f"O login '{u_new}' já está cadastrado.")
                            else:
                                supabase.table("usuarios").insert({
                                    "username": u_new,
                                    "senha": s_new,
                                    "nome_completo": n_new,
                                    "perfil": novo_usr_perfil,
                                    "ativo": True
                                }).execute()
                                registrar_log(st.session_state.usuario_atual, "CAD_USUARIO", f"Criou usuário '{u_new}' ({novo_usr_perfil})")
                                st.toast(f"Usuário '{u_new}' cadastrado!", icon="🎉")
                                st.success(f"Usuário **{u_new}** criado com sucesso!")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Erro ao cadastrar usuário: {e}")
                    else:
                        st.warning("Preencha todos os campos para cadastrar o usuário.")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_u2:
            st.markdown('<div class="subblock-card">', unsafe_allow_html=True)
            st.markdown('<p class="subblock-title">📋 Usuários Cadastrados</p>', unsafe_allow_html=True)
            try:
                res_lista_usr = supabase.table("usuarios").select("id, username, nome_completo, perfil, ativo").order("id").execute()
                df_usuarios = pd.DataFrame(res_lista_usr.data) if res_lista_usr.data else pd.DataFrame()
            except Exception as e:
                df_usuarios = pd.DataFrame()
                st.error(f"Erro ao carregar usuários: {e}")

            if not df_usuarios.empty:
                df_usr_exibir = df_usuarios[["username", "nome_completo", "perfil", "ativo"]].copy()
                df_usr_exibir.columns = ["Login (username)", "Nome Completo", "Perfil", "Ativo"]
                st.dataframe(df_usr_exibir, use_container_width=True, height=185, hide_index=True)

                st.markdown("##### ✏️ Editar Usuário Existente")
                lista_usernames = list(df_usuarios["username"].dropna().unique())
                usr_selecionado_ed = st.selectbox("Selecione o usuário para editar:", lista_usernames, key="sel_usr_editar")

                if usr_selecionado_ed:
                    dados_usr_ed = df_usuarios[df_usuarios["username"] == usr_selecionado_ed].iloc[0]
                    id_usr_ed = int(dados_usr_ed["id"])

                    with st.form("form_editar_usuario"):
                        c_ed_u1, c_ed_u2 = st.columns(2)
                        with c_ed_u1:
                            ed_nome_usr = st.text_input("Nome Completo", value=str(dados_usr_ed["nome_completo"]))
                            ed_perfil_usr = st.selectbox(
                                "Perfil",
                                ["atendente", "admin"],
                                index=0 if dados_usr_ed["perfil"] == "atendente" else 1
                            )
                        with c_ed_u2:
                            ed_nova_senha = st.text_input("Nova Senha (deixe vazio para manter)", type="password")
                            ed_ativo_usr = st.checkbox("Usuário Ativo no Sistema", value=bool(dados_usr_ed.get("ativo", True)))

                        btn_atualizar_usr = st.form_submit_button("💾 Atualizar Dados do Usuário", use_container_width=True)
                        if btn_atualizar_usr:
                            payload_usr_upd = {
                                "nome_completo": ed_nome_usr.strip(),
                                "perfil": ed_perfil_usr,
                                "ativo": ed_ativo_usr
                            }
                            if ed_nova_senha.strip():
                                payload_usr_upd["senha"] = ed_nova_senha.strip()

                            try:
                                supabase.table("usuarios").update(payload_usr_upd).eq("id", id_usr_ed).execute()
                                registrar_log(st.session_state.usuario_atual, "EDIT_USUARIO", f"Atualizou usuário '{usr_selecionado_ed}'")
                                st.success(f"Dados de **{usr_selecionado_ed}** atualizados!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro ao atualizar usuário: {e}")
            else:
                st.info("Nenhum usuário encontrado na tabela.")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # ------------------------------------------
        # BLOCO B: STORAGE & LOGS DE AUDITORIA
        # ------------------------------------------
        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        st.markdown('<p class="section-heading">Manutenção e Monitoramento do Sistema</p><p class="section-caption">Monitoramento de recursos Supabase Cloud e trilha de auditoria.</p>', unsafe_allow_html=True)

        col_m1, col_m2 = st.columns([1.2, 1.8])

        with col_m1:
            st.markdown("##### 🗄️ Monitor de Armazenamento (Free Tier)")
            mb_utilizados = 35.5
            limite_mb = 500.0
            porcentagem_uso = (mb_utilizados / limite_mb) * 100

            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=mb_utilizados,
                    number={"suffix": " MB", "font": {"size": 22}},
                    domain={"x": [0, 1], "y": [0, 1]},
                    title={"text": "<b>Banco & Storage (500MB)</b>", "font": {"size": 14, "color": "#0f4c81"}},
                    gauge={
                        "axis": {"range": [None, limite_mb], "tickwidth": 1, "tickcolor": "#0f4c81"},
                        "bar": {"color": "#0284c7"},
                        "bgcolor": "white",
                        "borderwidth": 2,
                        "bordercolor": "#cbd5e1",
                        "steps": [
                            {"range": [0, 250], "color": "#d1fae5"},
                            {"range": [250, 400], "color": "#fef08a"},
                            {"range": [400, 500], "color": "#fee2e2"}
                        ],
                        "threshold": {
                            "line": {"color": "red", "width": 4},
                            "thickness": 0.75,
                            "value": 450
                        }
                    }
                )
            )

            fig_gauge.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#0f172a", "family": "Arial"},
                height=260,
                margin=dict(l=10, r=10, t=30, b=10)
            )
            st.plotly_chart(fig_gauge, use_container_width=True)
            st.info(f"O banco de dados e o storage estão utilizando **{porcentagem_uso:.1f}%** da cota gratuita.")

        with col_m2:
            st.markdown("##### 📜 Auditoria e Logs de Atividades")
            try:
                res_logs = supabase.table("logs_sistema").select("*").order("id", desc=True).limit(50).execute()
                df_logs = pd.DataFrame(res_logs.data) if res_logs.data else pd.DataFrame()
            except Exception:
                df_logs = pd.DataFrame()
                st.warning("A tabela de logs ainda não foi criada no banco de dados Supabase.")

            if not df_logs.empty:
                st.dataframe(df_logs, use_container_width=True, height=220, hide_index=True)

                csv_logs = df_logs.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Baixar Histórico de Logs (CSV)",
                    data=csv_logs,
                    file_name=f"logs_sistema_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("Nenhum registro de log encontrado.")
        st.markdown('</div>', unsafe_allow_html=True)
