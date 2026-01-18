# Gaia: Carbon Credit Verification Buddy 🌍

A local-first verification tool that uses public satellite data and registry scraping to independently audit carbon credit projects.

## 🌟 Features
- **Independent Scrutiny**: Scrapes public project metadata from Verra and Gold Standard.
- **Geospatial Intelligence**: Analyzes vegetation health (NDVI) and fire events (NASA FIRMS).
- **Gaia AI (Climate Buddy)**: A local-first RAG agent that learns as you verify.
- **Self-Enriching Knowledge Base**: Automated indexing into ChromaDB.
- **Smart Discovery**: If you ask Gaia about a new project, it triggers a satellite audit automatically.
- **Simple UI**: Designed for non-technical users to verify claims in seconds.

## 🚀 Getting Started

### 1. Installation
Ensure you have Python 3.10+ installed.

```bash
cd carbon-credit-verifier
pip install -r requirements.txt
```

### 2. Launching the System
You need to run two services:

**Terminal 1: Backend API**
```bash
python main.py
```

**Terminal 2: User Dashboard**
```bash
python -m streamlit run app.py
```

### 3. Usage & AI Setup
1. Open the dashboard at `http://localhost:8501`.
2. **Setup AI (Optional)**: In the sidebar, select your LLM provider (Gemini or OpenAI) and paste your API key. If left blank, TerraMind will use local-only summaries.
3. **Verify**: Enter a project ID (e.g., `VCS123`).
4. **Chat**: Switch to the **TerraMind Console** tab to ask deep questions about forest health or methodology.

## 🤖 TerraMind Intelligence
- **Memory**: Every verification report is stored in a local `./chroma_db` folder.
- **RAG Logic**: TerraMind uses Retrieval-Augmented Generation to answer based on the evidence collected.
- **Auto-Fetch**: Ask "Tell me about VCS456" — if the data isn't in memory, TerraMind will start the satellite verification pipeline for you.

## ⚠️ Limitations
- **Mock Data**: Satellite imagery is currently mocked for some IDs to ensure the demo works without external cloud API setup.
- **Scraping**: Registry scraping can be fragile; the tool uses fallback metadata templates for stability.
- **No Private Data**: This tool strictly uses public information.

## 🛰️ Data Sources
- **Registry Metadata**: Verra VCS, Gold Standard.
- **Satellite Vegetation**: ESA Copernicus (Sentinel-2).
- **Fire Events**: NASA FIRMS (VIIRS/MODIS).
