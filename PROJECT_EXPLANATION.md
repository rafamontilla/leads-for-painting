# 🚀 Mega Lead Hunter - Aço Forte System

## 📋 Project Overview
**Mega Lead Hunter** is a specialized, high-performance B2B lead generation system developed for **Aço Forte**. The system's primary goal is to identify, scrape, and qualify thousands of potential industrial partners who either:
1.  **Generate** electrostatic powder paint residues (suppliers).
2.  **Consume** recycled electrostatic paint (buyers).

The system combines automated web scraping with local Artificial Intelligence to filter and score leads based on their likelihood of conversion.

---

## 🏗️ System Architecture

The project is built using **Python** and consists of three main modular components:

### 1. User Interface (`app_mega.py`)
- **Technology:** [Streamlit](https://streamlit.io/)
- **Function:** Serves as the control dashboard.
- **Features:**
    - Real-time progress tracking.
    - Visual analytics (charts, metrics, maps).
    - Configuration of search parameters (cities, keywords, modes).
    - Data export (CSV, Excel).

### 2. The Engine (`mega_scraper.py`)
- **Technology:** [Playwright](https://playwright.dev/) & [Google Maps](https://maps.google.com/)
- **Function:** Performs the heavy lifting of finding businesses.
- **Strategies:**
    - **Geospatial Grid Search:** Scrapes businesses by crawling specific geographic coordinates in industrial zones (São Paulo, Campinas, etc.).
    - **Keyword Permutations:** Generates hundreds of search combinations (e.g., "Aluminum Extrusion in Guarulhos", "Metal Furniture Factory").
    - **Parallel Processing:** Runs multiple headless browsers concurrently to maximize speed.

### 3. The Brain (`analyzer_local.py`)
- **Technology:** [Hugging Face Transformers](https://huggingface.co/) & [PyTorch](https://pytorch.org/)
- **Model:** `google/gemma-3-4b-it` (Local LLM)
- **Function:** Qualifies leads without external API costs.
- **Logic:**
    - Analyzes business names, categories, and scraped website content.
    - Scores leads from 0-10 based on "Aço Forte" specific criteria.
    - **classifies** leads into:
        - 🔥 **Hot:** High volume potential (e.g., Large appliance factories).
        - 🟡 **Warm:** Probable matches (e.g., General metalworking).
        - ❄️ **Cold:** Unlikely matches (e.g., Retail stores, mechanics).

---

## ✨ Key Features

- **Multi-Mode Search:**
    - 🎯 **Focused:** Quick search for testing (~200 leads).
    - 🌍 **Expanded:** Comprehensive coverage (~1,500 leads).
    - ⚡ **Ultra:** Maximum reach (~5,000+ leads).
- **Local AI Analysis:** Runs completely offline using your GPU, ensuring data privacy and zero API costs.
- **Smart Filtering:** Automatically removes duplicates and irrelevant businesses (e.g., retail shops).
- **Rich Data Export:** Generates detailed Excel reports with contact info, websites, and lead status.

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- CUDA-capable GPU (recommended for AI analysis)
- Google Chrome/Chromium

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Browsers
Playwright requires its own browser binaries:
```bash
playwright install chromium
```

### 3. Run the Application
```bash
streamlit run app_mega.py
```

---

## 📖 Usage Guide

1.  **Launch the Dashboard:** Open the URL provided by Streamlit (usually `http://localhost:8501`).
2.  **Configure Search:**
    - Select a **Search Mode**.
    - (Optional) Add custom cities or keywords in the sidebar.
3.  **Start Capture:** Click **"INICIAR CAPTURA DE LEADS"**.
4.  **Monitor:** Watch the progress bar and live metrics.
5.  **Analyze:** (Optional) Enable AI analysis to score the leads.
    - *Note: The first run will download the ~4GB AI model.*
6.  **Export:** Go to the "Exportar" tab and download your clean, qualified lead list.

---

## 📂 File Structure

| File | Description |
|------|-------------|
| `app_mega.py` | Main entry point. Runs the Streamlit web interface. |
| `mega_scraper.py` | Contains the `MegaLeadScraper` class for browser automation. |
| `analyzer_local.py` | Contains the AI logic using the local Gemma model. |
| `requirements.txt` | Python library dependencies. |

---

*Developed for Aço Forte - 2025*
