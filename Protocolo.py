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

/* Botões padrão com brilho animado ("estilo GIF") e feedback tátil */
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

/* Inputs, Selects e DateInputs */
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
    box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.16
