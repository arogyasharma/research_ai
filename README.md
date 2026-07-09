# ⬡ ResearchOS: Multi-Agent AI Research System

ResearchOS is a powerful, automated research pipeline powered by **LangChain**, **LangGraph**, and **Gemini 2.0 Flash**. It coordinates multiple specialised AI agents to perform deep research on any topic, synthesize findings, and provide a critical evaluation—all within a stunning, industrial-themed Streamlit interface.

!\[ResearchOS UI Mockup](https://raw.githubusercontent.com/Kaushal-1925/Multi-Agent-Ai-Research-System/main/screenshot\_placeholder.png) *(Replace with your actual screenshot)*

## 🚀 Features

* **Multi-Agent Orchestration**: Four specialised agents working in a sequential pipeline.
* **Live Web Search**: Powered by **Tavily** for real-time, accurate information retrieval.
* **Deep Scrapping**: Automatic content extraction and noise removal from web pages.
* **Automated Report Generation**: Professional research reports with structured findings and citations.
* **Built-in Critic Pass**: Independent AI scoring and feedback for quality assurance.
* **Dynamic UI**: A premium dark-themed Streamlit dashboard with **Three.js Antigravity** animations.

## 🛠️ Architecture

1. **Search Agent**: Scans the web for the top 5 most relevant and recent sources.
2. **Reader Agent**: Scrapes the most promising URL to extract deep information.
3. **Writer Chain**: Synthesizes all gathered data into a structured report.
4. **Critic Chain**: Evaluates the report, providing a score (1-10) and improvement suggestions.

## 📋 Prerequisites

* Python 3.10+
* A Google Gemini API Key (from [Google AI Studio](https://aistudio.google.com/))
* A Tavily API Key (from [tavily.com](https://tavily.com/))

## ⚙️ Installation \& Setup

1. **Clone the repository:**

&#x20;   ```bash
    git clone https://github.com/Kaushal-1925/Multi-Agent-Ai-Research-System.git
    cd Multi-Agent-Ai-Research-System
    ```

2. **Create a virtual environment:**

&#x20;   ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows use: .venv\\Scripts\\activate
    ```

3. **Install dependencies:**

&#x20;   ```bash
    pip install -r requirements.txt
    ```

4. **Configure environment variables:**
Copy `.env.example` to `.env` and fill in your API keys:

&#x20;   ```bash
    cp .env.example .env
    ```

   *Note: The `.env` file is included in `.gitignore` and will never be pushed to GitHub to protect your keys.*

## 🏃 Running the Application

Launch the Streamlit dashboard:

```bash
streamlit run app.py
```

## 🔐 Security Note

The project is configured to be **safe for public repositories**:

* `.env` is listed in `.gitignore` to prevent API key leaks.
* `.venv` and temporary log files are excluded.
* A `.env.example` is provided for guidance.

\---



