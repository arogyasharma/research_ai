# 🚀 Deploying ResearchOS

This guide will help you deploy your Streamlit multi-agent research system so that anyone can use it. We will focus on **Streamlit Community Cloud**, as it is the easiest and most integrated way to host Streamlit apps for free.

## 📋 Prerequisites

1.  **GitHub Repository**: Your code must be pushed to a public (or private) GitHub repository.
2.  **requirements.txt**: Ensure your repository includes a `requirements.txt` file (I have updated this for you to include `streamlit`).
3.  **API Keys**: Have your `GOOGLE_API_KEY` and `TAVILY_API_KEY` ready.

---

## ☁️ Method 1: Streamlit Community Cloud (Recommended)

This is the fastest way to get your app live.

### 1. Connect to GitHub
- Go to [share.streamlit.io](https://share.streamlit.io/).
- Sign in with your GitHub account.
- Click **"New app"**.

### 2. Configure Deployment
- Select your repository: `Multi-Agent-Ai-Research-System`.
- Select the branch: `main` (or `master`).
- Main file path: `app.py`.

### 3. Setup Secrets (Crucial!) 🔑
Since you (rightly) didn't push your `.env` file to GitHub, you need to tell Streamlit what your API keys are.
- Before clicking "Deploy", click on **"Advanced settings..."**.
- In the **"Secrets"** text area, paste your keys in TOML format like this:

```toml
GOOGLE_API_KEY = "your_gemini_api_key_here"
TAVILY_API_KEY = "your_tavily_api_key_here"
```

- Click **Save**.
- Click **Deploy**.

> [!NOTE]
> Streamlit automatically injects these secrets into your environment. Your code (using `os.getenv`) will pick them up automatically without any changes.

---

## ⚡ Method 2: Render (Alternative)

If you prefer using Render, follow these steps:

1.  **Create a Web Service**: Log in to [Render](https://render.com/) and connect your GitHub.
2.  **Environment**: Select `Python`.
3.  **Build Command**: `pip install -r requirements.txt`
4.  **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5.  **Environment Variables**:
    - Go to the **"Environment"** tab in your Render dashboard.
    - Add `GOOGLE_API_KEY` and `TAVILY_API_KEY` manually.

---

## 🛠️ Maintenance & Updates

- **Automatic Deploys**: Whenever you `git push` to your GitHub repository, Streamlit Cloud will automatically detect the changes and redeploy your app.
- **Privacy**: Your API keys are stored securely in the "Secrets" section and are never exposed to the users of your app. They run entirely in the background.
- **Logs**: If the app fails to start, check the **"Manage app"** console on Streamlit Cloud to see the terminal logs.

---

## 📂 Project Structure Checklist
Ensure your GitHub repo looks like this:
```text
.
├── app.py              # Main Entry Point
├── agents.py           # Agent Logic
├── tools.py            # Tool Definitions
├── antigravity.py      # Animations
├── requirements.txt    # Dependencies (Updated)
└── ...
```

---
**Happy Researching!** ⬡
