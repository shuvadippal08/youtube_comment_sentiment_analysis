# 🔍 SentimentScope — YouTube Comment Sentiment Analyser

A **Flask + Azure AI** web application that fetches YouTube comments and classifies them as **Positive**, **Neutral**, **Negative**, or **Mixed** using **Azure Text Analytics**.

---

## 📁 Project Structure

```
youtube-sentiment/
├── app.py                   # Flask entry-point & routes
├── requirements.txt         # Python dependencies
├── .env                     # 🔐 Your API keys (never commit!)
├── .env.example             # Template — copy to .env
├── .gitignore
│
├── utils/
│   ├── __init__.py
│   ├── youtube.py           # YouTube Data API v3 comment fetcher
│   └── sentiment.py         # Azure Text Analytics sentiment wrapper
│
├── templates/
│   └── index.html           # Jinja2 HTML template (full-page UI)
│
└── static/
    ├── css/
    │   └── style.css        # Dark-theme design system
    └── js/
        └── main.js          # Frontend logic & chart animation
```

---

## ⚙️ Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| pip | latest |
| Azure Account | Free tier works |
| Google Cloud Console | For YouTube API |

---

## 🚀 Setup Guide (Step by Step)

### Step 1 — Clone / download the project

```bash
git clone <your-repo-url>
cd youtube-sentiment
```

### Step 2 — Create a Python virtual environment

```bash
# Windows
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

.venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Get your API keys

#### 🔷 Azure Text Analytics

1. Go to [portal.azure.com](https://portal.azure.com)
2. Click **Create a resource** → search **Language service** → Create
3. Select **Free F0** tier (5,000 transactions/month free)
4. After deployment → **Keys and Endpoint**
5. Copy **Key 1** and **Endpoint**

#### 🔴 YouTube Data API v3

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project → **APIs & Services** → **Enable APIs**
3. Search and enable **YouTube Data API v3**
4. Go to **Credentials** → **Create Credentials** → **API Key**
5. Copy the API key

### Step 5 — Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
AZURE_TEXT_ANALYTICS_ENDPOINT=https://YOUR-RESOURCE-NAME.cognitiveservices.azure.com/
AZURE_TEXT_ANALYTICS_KEY=your_azure_key_here
YOUTUBE_API_KEY=your_youtube_api_key_here
FLASK_DEBUG=True
SECRET_KEY=change-me-in-production
MAX_COMMENTS=100
COMMENT_LANGUAGE=en
```

### Step 6 — Run the application

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🌐 How to Use

1. Paste any YouTube video URL into the input field
2. Choose how many comments to analyse (50 – 500)
3. Click **Analyse**
4. View results:
   - 🎬 Video metadata (title, channel, views, likes)
   - 📊 Animated gauge rings (Positive / Neutral / Negative / Mixed %)
   - 📉 Stacked distribution bar
   - 💬 Filterable comment list with per-comment scores

---

## 🏭 Production Deployment

### Run with Gunicorn (Linux/macOS)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Deploy to Azure App Service

```bash
# Install Azure CLI, then:
az login
az webapp up --name your-app-name --resource-group your-rg --runtime "PYTHON:3.11"
```

Set environment variables in **Azure Portal → App Service → Configuration → Application Settings**.

---

## 🔒 Security Notes

- **Never** commit your `.env` file — it's in `.gitignore`
- Rotate API keys if accidentally exposed
- In production set `FLASK_DEBUG=False` and use a strong `SECRET_KEY`
- Consider adding rate limiting (e.g. `flask-limiter`) for public deployments

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework |
| `python-dotenv` | Load `.env` file |
| `google-api-python-client` | YouTube Data API v3 |
| `azure-ai-textanalytics` | Azure sentiment analysis |
| `gunicorn` | Production WSGI server |

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| `YOUTUBE_API_KEY not set` | Check `.env` file and that `load_dotenv()` runs |
| `Comments are disabled` | Video owner disabled comments — try another video |
| `azure.core.exceptions.HttpResponseError` | Check Azure endpoint URL format includes trailing `/` |
| Port 5000 in use | `python app.py` binds to 5000; change in `app.py` if needed |
| No comments returned | Video may have very few comments or be age-restricted |

---

## 📄 License

MIT — feel free to use, modify, and distribute.
