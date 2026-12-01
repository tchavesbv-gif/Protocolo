from datetime import datetime
import os
from fpdf import FPDF
import pandas as pd
import streamlit as st
from supabase import create_client
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 0. CONFIGURAÇÃO GLOBAL E ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="Controle de Exames - Sec. Saúde Teixeiras",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.main { background-color: #f8fafc; }
.header-box-unica {
    background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%);
    padding: 20px 24px;
    border-radius: 12px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.header-title {
    font-size: 28px !important;
    font-weight: 700 !important;
    margin: 0 !important;
    color: #ffffff !important;
}
.header-subtitle {
    font-size: 16px !important;
    color: #e0f2fe !important;
    margin: 4px 0 0 0 !important;
}
.header-user-info {
    font-size: 15px !important;
    color: #f1f5f9 !important;
    text-align: right;
    margin: 0 0 8px 0;
    font-weight: 600;
}
div[data-testid="stButton"] button {
    background-color: #dc2626 !important;
    color: white !important;
    font-weight: 600 !important;
    border-radius: 6px !important;
    padding: 0.3rem 0.8rem !important;
    font-size: 12px !important;
    border: none !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.15) !important;
}
div[data-testid="stButton"] button:hover {
    background-color: #b91c1c !important;
}
label, .stTextInput label, .stSelectbox label {
    font-size: 17px !important;
    font-weight: 700 !important;
    color: #1e3a8a !important;
}
.stTextInput > div > div,
.stDateInput > div > div,
.stSelectbox > div > div,
div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="select"] {
    background-color: #ffffff !important;
    background: #ffffff !important;
    border: 2px solid #1e3a8a !important;
    border-radius: 8px !important;
}
div[data-testid="stTextInput"] input,
div[data-testid="stDateInput"] input {
    font-size: 17px !important;
    font-weight: 600 !important;
    color: #0f172a !important;
    background-color: #ffffff !important;
    background: #ffffff !important;
}
.status-badge-verde {
    background-color: #10b981;
    color: white;
    padding: 6px 12px;
    border-radius: 6px;
    font-weight: 700;
    text-align: center;
    font-size: 13px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    display: inline-block;
}
.status-badge-atrasado {
    background-color: #ef4444;
    color: white;
    padding: 6px 12px;
    border-radius: 6px;
    font-weight: 700;
    text-align: center;
    font-size: 13px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    display: inline-block;
}
.card-paciente {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 5px solid #0284c7;
    padding: 18px;
    border-radius: 8px;
    margin-bottom: 15px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.card-paciente-atrasado {
    background-color: #fff1f2;
    border: 1px solid #fecdd3;
    border-left: 5px solid #ef4444;
    padding: 18px;
    border-radius: 8px;
    margin-bottom: 15px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.info-retirada-box {
    background-color: #f1f5f9;
    border-left: 4px solid #10b981;
    padding: 10px 15px;
    border-radius: 6px;
    margin-top: 8px;
    font-size: 14px;
    color: #1e293b;
}
.kpi-card {
    background-color: white;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 15px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.kpi-value {
    font-size: 24px;
    font-weight: 700;
    margin: 0;
}
.kpi-label {
    font-size: 13px;
    font-weight: 600;
    color: #64748b;
    margin: 0;
}
.stTabs [data-baseweb="tab-list"] { gap: 12px; }
.stTabs [data-baseweb="tab"] {
    background-color: #ffffff;
    border-radius: 8px 8px 0px 0px;
    padding: 10px 20px;
    font-weight: 700;
    color: #475569;
    border: 1px solid #e2e8f0;
    font-size: 16px;
}
.stTabs [aria-selected="true"] {
    background-color: #0284c7 !important;
    color: white !important;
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

if not st.session_state.autenticado:
    col_l1, col_l2, col_l3 = st.columns([1, 1.4, 1])
    with col_l2:
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

        if os.path.exists("logo_prefeitura.jpg"):
            col_img1, col_img2, col_img3 = st.columns([1, 2.2, 1])
            with col_img2:
                st.image("logo_prefeitura.jpg", width=180)

        st.markdown("""
        <div class="header-box-unica" style="flex-direction: column; text-align: center; margin-top: 15px; margin-bottom: 25px;">
            <p class="header-title" style="font-size: 24px !important;">Secretaria Municipal de Saúde de Teixeiras</p>
            <p class="header-subtitle">Acesso Restrito - Nuvem Segura (API Supabase)</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("form_login"):
            st.markdown("### Identificação do Usuário")
            user_input = st.text_input("Usuário")
            senha_input = st.text_input("Senha", type="password")

            st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
            btn_login = st.form_submit_button("Entrar no Sistema", use_container_width=True)

            if btn_login:
                u_limpo = user_input.strip().lower()
                s_limpa = senha_input.strip()

                if u_limpo == "tiago" and s_limpa == "020499":
                    st.session_state.autenticado = True
                    st.session_state.usuario_atual = "Tiago"
                    st.session_state.nome_usuario = "Tiago da Silva Chaves"
                    st.session_state.perfil_atual = "admin"
                    registrar_log("Tiago", "LOGIN", "Usuário acessou o sistema com credenciais definitivas")
                    st.success("Login realizado com sucesso!")
                    st.rerun()
                elif u_limpo == "admin" and s_limpa == "123":
                    st.session_state.autenticado = True
                    st.session_state.usuario_atual = "admin"
                    st.session_state.nome_usuario = "Administrador do Sistema"
                    st.session_state.perfil_atual = "admin"
                    registrar_log("admin", "LOGIN", "Usuário acessou o sistema com credenciais definitivas")
                    st.success("Login realizado com sucesso!")
                    st.rerun()
                elif u_limpo == "lilian" and s_limpa == "123456":
                    st.session_state.autenticado = True
                    st.session_state.usuario_atual = "Lilian"
                    st.session_state.nome_usuario = "Lilian"
                    st.session_state.perfil_atual = "atendente"
                    registrar_log("Lilian", "LOGIN", "Usuário acessou o sistema com credenciais definitivas")
                    st.success("Login realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Usuário ou senha incorretos.")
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
            (10, 10),    # Superior Esquerdo
            (149, 10),   # Superior Direito
            (10, 107),   # Inferior Esquerdo
            (149, 107)   # Inferior Direito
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
# 4. INTERFACE PRINCIPAL DO SISTEMA
# ==========================================
col_logo, col_h1, col_h2 = st.columns([1.2, 5.7, 2.6])
with col_logo:
    if os.path.exists("logo_prefeitura.jpg"):
        st.image("logo_prefeitura.jpg", width=150)
    else:
        st.markdown("")

with col_h1:
    st.markdown("""
    <div class="header-box-unica" style="margin-bottom: 0px;">
        <div>
            <p class="header-title">Secretaria Municipal de Saúde de Teixeiras</p>
            <p class="header-subtitle">Sistema de Controle de Protocolos, Coletas e Entrega de Exames</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_h2:
    icone_perfil = "👑" if st.session_state.perfil_atual == "admin" else "👨‍💼"
    st.markdown(f"""
    <div class="header-box-unica" style="flex-direction: column; align-items: flex-end; text-align: right; margin-bottom: 0px; padding: 14px 20px;">
        <p class="header-user-info">{icone_perfil} <b>{st.session_state.nome_usuario}</b> ({st.session_state.perfil_atual.upper()})</p>
    </div>
    """, unsafe_allow_html=True)

    col_vazia_btn, col_b_sair = st.columns([1.3, 1.2])
    with col_b_sair:
        if st.button("Sair do Sistema", key="btn_sair_sistema", use_container_width=True):
            registrar_log(st.session_state.usuario_atual, "LOGOUT", "Usuário desconectou")
            st.session_state.autenticado = False
            st.session_state.usuario_atual = None
            st.session_state.perfil_atual = None
            st.session_state.nome_usuario = None
            st.session_state.termo_busca_executado = ""
            st.session_state.registros_encontrados = None
            st.session_state.df_relatorio_filtrado = None
            st.rerun()

st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

if st.session_state.perfil_atual == "admin":
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "➕ Novo Protocolo",
        "📦 Entregar Exames",
        "📊 Relatórios & Edição",
        "📈 BI & Indicadores",
        "⚙️ Manutenção & Logs"
    ])
else:
    tab1, tab2, tab3, tab4 = st.tabs([
        "➕ Novo Protocolo",
        "📦 Entregar Exames",
        "📊 Relatórios & Edição",
        "📈 BI & Indicadores"
    ])

# ==========================================
# ABA 1: NOVO PROTOCOLO
# ==========================================
with tab1:
    st.markdown("### Registrar Novo Exame Coletado")

    if "lote_cadastros" not in st.session_state:
        st.session_state.lote_cadastros = []
    if "form_version" not in st.session_state:
        st.session_state.form_version = 0
    if "exame_selecionado_sync" not in st.session_state:
        st.session_state.exame_selecionado_sync = "-- Selecione --"
    if "local_selecionado_sync" not in st.session_state:
        st.session_state.local_selecionado_sync = "-- Selecione --"

    try:
        res_tipos = supabase.table("tipos_exames").select("nome").order("nome").execute()
        lista_exames_cadastrados = [t["nome"] for t in res_tipos.data if t.get("nome")] if res_tipos.data else []
    except Exception as e:
        lista_exames_cadastrados = []
        st.warning(f"Não foi possível carregar os exames cadastrados do Supabase: {e}")

    try:
        res_ex_loc = supabase.table("exames").select("local_exame").execute()
        df_loc_aux = pd.DataFrame(res_ex_loc.data) if res_ex_loc.data else pd.DataFrame()
    except Exception:
        df_loc_aux = pd.DataFrame()

    lista_locais_cadastrados = obter_locais_cadastrados(df_loc_aux)
    v = st.session_state.form_version

    col1, col2 = st.columns(2)
    with col1:
        data_coleta_input = st.date_input("Data da Coleta", datetime.now(), format="DD/MM/YYYY", key=f"data_coleta_{v}")
    with col2:
        nome_paciente = st.text_input("Nome Completo das/o Paciente", key=f"val_nome_{v}")

    st.markdown("---")

    col_ex_main, col_loc_main = st.columns(2)

    with col_ex_main:
        st.markdown("##### Tipo de Exame")
        opcoes_exames = ["-- Selecione --"] + lista_exames_cadastrados
        idx_ex = opcoes_exames.index(st.session_state.exame_selecionado_sync) if st.session_state.exame_selecionado_sync in opcoes_exames else 0
        exame_selecionado = st.selectbox(
            "Selecionar Exame Cadastrado",
            opcoes_exames,
            index=idx_ex,
            key=f"sel_exame_{v}"
        )
        st.session_state.exame_selecionado_sync = exame_selecionado

        col_ex_in, col_ex_btn = st.columns([5, 1])
        with col_ex_in:
            exame_novo_input = st.text_input(
                "Novo Tipo de Exame",
                placeholder="Digite o novo tipo e clique em +",
                label_visibility="collapsed",
                key=f"val_novo_tipo_{v}"
            )
        with col_ex_btn:
            btn_add_tipo = st.button("+", key=f"btn_add_tipo_{v}", help="Cadastrar e selecionar novo tipo de exame", use_container_width=True)

        if btn_add_tipo:
            tipo_limpo = exame_novo_input.strip().upper()
            if tipo_limpo:
                try:
                    resp_dup_t = supabase.table("tipos_exames").select("*").ilike("nome", tipo_limpo).execute()
                    if not resp_dup_t.data:
                        supabase.table("tipos_exames").insert({"nome": tipo_limpo}).execute()
                        registrar_log(st.session_state.usuario_atual, "CAD_TIPO_EXAME", f"Tipo de exame cadastrado: {tipo_limpo}")
                    st.session_state.exame_selecionado_sync = tipo_limpo
                    st.session_state.form_version += 1
                    st.toast(f"Tipo '{tipo_limpo}' adicionado!", icon="✅")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao adicionar tipo de exame: {e}")
            else:
                st.warning("Digite um tipo de exame antes de clicar em +.")

    with col_loc_main:
        st.markdown("##### Local Onde o Exame Foi Realizado")
        opcoes_locais = ["-- Selecione --"] + lista_locais_cadastrados
        idx_loc = opcoes_locais.index(st.session_state.local_selecionado_sync) if st.session_state.local_selecionado_sync in opcoes_locais else 0
        local_selecionado = st.selectbox(
            "Selecionar Local Cadastrado",
            opcoes_locais,
            index=idx_loc,
            key=f"sel_local_{v}"
        )
        st.session_state.local_selecionado_sync = local_selecionado

        col_loc_in, col_loc_btn = st.columns([5, 1])
        with col_loc_in:
            local_novo_input = st.text_input(
                "Novo Local de Realização",
                placeholder="Digite o local e clique em +",
                label_visibility="collapsed",
                key=f"val_novo_local_{v}"
            )
        with col_loc_btn:
            btn_add_local = st.button("+", key=f"btn_add_local_{v}", help="Adicionar e selecionar novo local de realização", use_container_width=True)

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
                st.toast(f"Local '{local_limpo}' adicionado!", icon="✅")
                st.rerun()
            else:
                st.warning("Digite um local antes de clicar em +.")

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)

    if st.button("Salvar e Adicionar ao Lote", key=f"btn_salvar_lote_{v}"):
        tipo_exame_final = ""
        if exame_novo_input.strip():
            tipo_exame_final = exame_novo_input.strip().upper()
            try:
                resp_duplicado = supabase.table("tipos_exames").select("*").ilike("nome", tipo_exame_final).execute()
                if not resp_duplicado.data:
                    supabase.table("tipos_exames").insert({"nome": tipo_exame_final}).execute()
            except Exception as err:
                st.warning(f"Aviso: Não foi possível salvar no catálogo automático ({err}).")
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
                st.success(f"Exame inserido! Protocolo gerado: **{num_protocolo}** (Adicionado ao lote de impressão)")
                st.rerun()
            except Exception as e:
                st.error(f"Erro ao salvar: {e}")
        else:
            st.warning("Preencha o Nome Completo das/o Paciente e informe o Tipo de Exame.")

    if st.session_state.lote_cadastros:
        st.markdown("---")
        st.info(f"📦 **Lote atual:** Existem **{len(st.session_state.lote_cadastros)}** exame(s) aguardando impressão conjunta (4 por folha).")

        for item in st.session_state.lote_cadastros:
            item.setdefault("local_exame", "Não informado")

        df_lote = pd.DataFrame(st.session_state.lote_cadastros)[["protocolo", "nome_paciente", "tipo_exame", "local_exame", "data_coleta"]]
        df_lote.columns = ["Protocolo", "Paciente", "Tipo de Exame", "Local de Realização", "Data Coleta"]
        st.dataframe(df_lote, use_container_width=True)

        pdf_lote_bytes = gerar_pdf_lote(st.session_state.lote_cadastros)

        col_imp1, col_imp2 = st.columns([2, 1])
        with col_imp1:
            st.download_button(
                label=f"🖨 IMPRIMIR LOTE CONJUNTO (4 POR FOLHA) - {len(st.session_state.lote_cadastros)} EXAMES",
                data=pdf_lote_bytes,
                file_name=f"lote_4_por_folha_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                key="btn_baixar_lote_completo"
            )
        with col_imp2:
            with st.expander("🗑️ Limpar Lote Atual"):
                if st.button("Confirmar Limpeza do Lote", key="btn_limpar_lote_confirma"):
                    st.session_state.lote_cadastros = []
                    st.success("Lote limpo com sucesso!")
                    st.rerun()

# ==========================================
# ABA 2: ENTREGAR EXAMES
# ==========================================
with tab2:
    st.markdown("### Busca Global Rápida (Leitor de Código de Barras ou Nome) e Entrega")

    bv = st.session_state.busca_version

    col_bs1, col_bs2 = st.columns([5, 1])
    with col_bs2:
        if st.session_state.registros_encontrados is not None:
            if st.button("Limpar Pesquisa", key="btn_reset_busca", use_container_width=True):
                st
