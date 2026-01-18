import streamlit as st
import requests
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import google.generativeai as genai
from openai import OpenAI
from agents.knowledge_agent import KnowledgeAgent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from pipelines.verify_credit import VerificationPipeline

# --- Page Config ---
st.set_page_config(
    page_title="Gaia | Open Climate Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Configuration Management ---
CONFIG_PATH = os.path.join(os.getcwd(), "gaia_ai_config.json")

def load_ai_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_ai_config(config_data):
    with open(CONFIG_PATH, "w") as f:
        json.dump(config_data, f, indent=4)

def fetch_provider_models(provider, api_key):
    if not api_key:
        return []
    if provider == "Google Gemini":
        try:
            genai.configure(api_key=api_key)
            models = genai.list_models()
            return [m.name.replace('models/', '') for m in models if 'generateContent' in m.supported_generation_methods]
        except Exception as e:
            return []
    elif provider == "OpenAI":
        try:
            client = OpenAI(api_key=api_key)
            models = client.models.list()
            return [m.id for m in models.data if 'gpt' in m.id]
        except Exception as e:
            return []
    return []

# --- Modern Professional CSS Palette ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #1E293B;
    }

    /* Global Background */
    .stApp {
        background-color: #F8FAFC !important;
    }
    
    /* Sidebar Overhaul: Modern Slate */
    [data-testid="stSidebar"] {
        background-color: #0F172A !important;
        border-right: 1px solid #1E293B;
    }
    [data-testid="stSidebar"] * {
        color: #F8FAFC !important;
    }
    [data-testid="stSidebar"] h1 {
        color: #10B981 !important;
        font-size: 1.5rem !important;
        font-weight: 700 !important;
    }
    /* Force visibility for all sidebar text nodes - Nuclear approach */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p, 
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span {
        color: #FFFFFF !important;
        opacity: 1.0 !important;
    }
    
    .sidebar-source {
        background-color: #1E293B;
        padding: 10px;
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 0.9rem;
    }
    .sidebar-version {
        color: #FFFFFF !important; 
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        margin-top: -15px !important;
        display: block !important;
    }
    .sidebar-status {
        color: #4ade80 !important; 
        font-weight: 700 !important;
        margin-top: 10px !important;
        display: block !important;
    }
    .sidebar-foundation {
        color: #FFFFFF !important;
        font-size: 0.85rem !important;
        display: block !important;
        line-height: 1.4 !important;
        margin-top: 5px !important;
    }

    /* Professional Mission Box */
    .mission-box {
        background-color: #FFFFFF;
        padding: 2.5rem;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        margin-bottom: 2.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    .mission-title {
        color: #0F172A !important;
        font-weight: 700;
        margin-bottom: 0.5rem;
        font-size: 2rem;
    }
    .mission-statement {
        font-size: 1.25rem;
        font-weight: 600;
        color: #059669 !important;
        margin-bottom: 1rem;
    }
    .mission-description {
        font-size: 1.05rem;
        color: #475569 !important;
        line-height: 1.7;
    }

    /* Buttons */
    .stButton>button {
        background-color: #10B981 !important;
        color: white !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #059669 !important;
        transform: translateY(-1px);
    }

    /* Metrics Cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        padding: 1.25rem !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1) !important;
    }
    [data-testid="stMetricLabel"] {
        color: #64748B !important;
        font-weight: 500 !important;
    }
    [data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-weight: 700 !important;
    }

    /* Tabs Overhaul: Clear High-Contrast Labels */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
        border-bottom: 1px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent !important;
        border: none !important;
        color: #475569 !important; /* Slate 600 for inactive tabs */
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    .stTabs [aria-selected="true"] {
        color: #10B981 !important; /* Emerald 500 for active tab */
        border-bottom: 2px solid #10B981 !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #10B981 !important;
    }

    /* Results & Main Headers Visibility */
    .stMarkdown p, .stMarkdown li, h1, h2, h3, h4 {
        color: #1E293B !important;
    }
    
    /* Specific styling for 'Project Discovery' and other subheaders */
    [data-testid="stSubheader"] {
        color: #0F172A !important;
        font-weight: 700 !important;
        margin-top: 2rem !important;
    }

    /* Fix for Input Visibility (TextArea & Selectbox) */
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        border: 1px solid #E2E8F0 !important;
    }
    .stSelectbox [data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        border: 1px solid #E2E8F0 !important;
    }

    /* Fix for AI Configuration Visibility */
    .stExpander {
        background-color: #F1F5F9 !important;
        border: 1px solid #E2E8F0 !important;
    }
    
    /* Info Box */
    .stAlert {
        border-radius: 8px;
    }

    /* Footer: Minimalist & Corporate */
    .footer-container {
        text-align: center;
        margin-top: 6rem;
        padding: 3rem;
        background-color: #F1F5F9;
        color: #64748B !important;
        font-size: 0.9rem;
        border-radius: 16px 16px 0 0;
    }
    .footer-email {
        color: #10B981 !important;
        font-weight: 600;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'knowledge_agent' not in st.session_state:
    st.session_state.knowledge_agent = KnowledgeAgent()
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = VerificationPipeline()
if 'current_audit' not in st.session_state:
    st.session_state.current_audit = None
if 'ai_config' not in st.session_state:
    st.session_state.ai_config = load_ai_config()

# --- Sidebar ---
with st.sidebar:
    st.markdown("# 🌍 Gaia Intelligence")
    st.markdown('<p class="sidebar-version">Version 1.0.0 | Open Source</p>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### Active Data Sources")
    sources = [
        ("📄 Verra Registry", "Metadata"),
        ("📄 Gold Standard", "Metadata"),
        ("🛰️ ESA Sentinel-2", "Vegetation"),
        ("🔥 NASA FIRMS", "Fire Events"),
        ("🧠 Local Memory", "ChromaDB")
    ]
    for s, desc in sources:
        st.markdown(f'<div class="sidebar-source"><b>{s}</b><br><span style="opacity:0.75; font-size:0.8rem;">{desc}</span></div>', unsafe_allow_html=True)
    
    st.divider()
    st.markdown('<p class="sidebar-status">Status: System Online</p>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-foundation">Build Climate Intelligence with data foundations</p>', unsafe_allow_html=True)

# --- Header & Mission ---
st.markdown(f"""
<div class="mission-box">
    <h1 class="mission-title">Gaia: The Carbon Verification Agent</h1>
    <p class="mission-statement">Empowering climate action through radical transparency and satellite-verified carbon credit integrity.</p>
    <p class="mission-description">
        Gaia combines registry data, satellite verification, and local AI memory to help identify high-quality carbon credits 
        and surface risk signals — without relying on black-box models or centralized data collection. 
        Everything runs locally, keeping your climate analysis private, transparent, and auditable.
    </p>
    <p style="font-weight: 600; color: #64748B; margin-top: 1.5rem; font-size: 0.95rem; border-top: 1px solid #F1F5F9; padding-top: 1rem; letter-spacing: 0.05em;">
        OPEN CLIMATE INTELLIGENCE SYSTEM
    </p>
</div>
""", unsafe_allow_html=True)

# --- Search Section ---
st.subheader("🔍 Project Discovery")
col1, col2 = st.columns([3, 1])
with col1:
    pid_input = st.text_input("Project Registry ID", placeholder="Search via ID (e.g. VCS123, VCS456, GS789)...", label_visibility="collapsed")
with col2:
    reg_val_input = st.selectbox("Market Source", ["Verra", "Gold Standard"], label_visibility="collapsed")

if st.button("Run Gaia Audit", type="primary", use_container_width=True):
    if not pid_input:
        st.error("Please enter a valid Project ID.")
    else:
        with st.spinner("Gaia is synching with satellite constellations..."):
            try:
                r = requests.post("http://localhost:8000/verify", json={"project_id": pid_input, "registry": reg_val_input})
                if r.status_code == 200:
                    st.session_state.current_audit = r.json()
                    st.success(f"Audit Complete: {st.session_state.current_audit['project_name']}")
                else:
                    st.error("Project discovery failed. Verify ID and Market Source.")
            except Exception as e:
                st.error(f"Network error with Gaia Backend ({e})")

# --- Show Persistent Results ---
if st.session_state.current_audit:
    data = st.session_state.current_audit
    
    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Verification Score", f"{data['confidence_score']}%")
    c2.metric("NDVI Delta", f"{data['satellite_findings']['ndvi_change']}")
    c3.metric("Fire Risk Level", "Low" if data['satellite_findings']['fire_events_detected'] == 0 else "High")
    c4.metric("Market Status", data['methodology_results']['additionality_check'])

    t1, t2, t3, t4, t5 = st.tabs(["✨ Highlights", "🚨 Risk Audit", "🛰️ Earth Observation", "🤖 Gaia Intelligence", "📋 Technical JSON"])
    
    with t1:
        st.markdown("### Executive Summary")
        st.write(data['summary'])
        st.markdown("#### Evidence Trail")
        for e in data['evidence']:
            st.markdown(f"- {e}")

    with t2:
        st.markdown("### Verified Risk Signals")
        if not data['flags']:
            st.success("Gaia has validated this project with no significant anomalies.")
        else:
            for f in data['flags']:
                st.error(f"**[{f['severity']}]** {f['description']}")

    with t3:
        st.markdown("### Remote Sensing Results")
        img_col, txt_col = st.columns([2, 1])
        with img_col:
            ndvi = np.array(data['satellite_findings'].get('ndvi_raster', np.random.rand(100,100)))
            fig, ax = plt.subplots(figsize=(6,3.5))
            im = ax.imshow(ndvi, cmap='Greens')
            ax.axis('off')
            st.pyplot(fig)
        with txt_col:
            st.markdown(f"**Vegetation Index:** {data['satellite_findings']['raw_ndvi']}")
            st.markdown(f"**Fires Detected:** {data['satellite_findings']['fire_events_detected']}")
            st.caption("EO Data Source: Sentinel-2 Cloudless")

    with t4:
        st.markdown("### 🤖 Gaia Intelligence Assistant")
        
        chat_col, set_col = st.columns([1.5, 1])
        
        with set_col:
            st.markdown("#### ⚙️ Settings")
            st.info(f"**Storage:** Keys are saved locally at:\n`{CONFIG_PATH}`")
            
            # Provider
            saved_prov = st.session_state.ai_config.get("provider", "Local Intelligence Only")
            prov = st.selectbox("Intelligence Mode", ["Local Intelligence Only", "Google Gemini", "OpenAI"], index=["Local Intelligence Only", "Google Gemini", "OpenAI"].index(saved_prov))
            
            # API Key
            saved_key = st.session_state.ai_config.get("api_key", "")
            key = st.text_input("API Access Key", value=saved_key, type="password")
            
            # Save Logic
            if st.button("💾 Save & Reload Settings"):
                new_config = {"provider": prov, "api_key": key}
                save_ai_config(new_config)
                st.session_state.ai_config = new_config
                st.rerun()
                
            # Dynamic Model List
            if prov != "Local Intelligence Only" and key:
                available_models = fetch_provider_models(prov, key)
                if available_models:
                    saved_model = st.session_state.ai_config.get("model_name")
                    try:
                        idx = available_models.index(saved_model) if saved_model in available_models else 0
                    except:
                        idx = 0
                    selected_model = st.selectbox("Select Model Access", available_models, index=idx)
                    
                    if selected_model != saved_model:
                        st.session_state.ai_config["model_name"] = selected_model
                        save_ai_config(st.session_state.ai_config)
                else:
                    st.warning("No models found. Check your API key access.")
        
        with chat_col:
            st.markdown("#### 💬 Chat")
            default_q = f"Describe the carbon integrity for project {data['project_id']}."
            q = st.text_area("Gaia Prompt", value=default_q, height=100)
            
            if st.button("🚀 Ask Gaia"):
                active_llm = None
                prov_mode = st.session_state.ai_config.get("provider")
                api_token = st.session_state.ai_config.get("api_key")
                model_alias = st.session_state.ai_config.get("model_name")
                
                if prov_mode == "Google Gemini" and api_token:
                    active_llm = ChatGoogleGenerativeAI(model=model_alias or "gemini-1.5-flash", google_api_key=api_token)
                elif prov_mode == "OpenAI" and api_token:
                    active_llm = ChatOpenAI(model=model_alias or "gpt-4o", openai_api_key=api_token)
                
                with st.spinner("Gaia is reasoning over evidence..."):
                    target_id = st.session_state.knowledge_agent.find_project_id_in_query(q)
                    res = st.session_state.knowledge_agent.query_knowledge(q, llm=active_llm)
                    
                    if not res.get("source_available") and target_id:
                        st.info(f"Gaia has discovered a new project: {target_id}. Running automated audit...")
                        st.session_state.pipeline.run(target_id)
                        res = st.session_state.knowledge_agent.query_knowledge(q, llm=active_llm)
                    
                    st.markdown(f"<div style='background-color: white; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0; color: #1E293B;'><b>Gaia Intelligence:</b><br>{res['answer']}</div>", unsafe_allow_html=True)

    with t5:
        st.markdown("### Audit Trail (JSON Data)")
        st.json(data)

# --- Footer ---
st.markdown("""
<div class="footer-container">
    <p><a class="footer-email" href="mailto:rakesh.khanduja-tech@gmail.com">rakesh.khanduja-tech@gmail.com</a> | Interested in building or using Gaia? Reach out.</p>
    <p> Gaia Intelligence Framework | Distributed Open Climate Node | 2026</p>
</div>
""", unsafe_allow_html=True)
