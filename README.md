# 🔍 TruthLens - AI-Powered Fake News Detector

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![ML](https://img.shields.io/badge/ML-scikit--learn-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**Stop misinformation before it spreads. Analyze any news article in seconds.**

[🚀 Live Demo](https://fake-news-detector-truth-lens.onrender.com) · [📖 Documentation](#-how-it-works) · [🐛 Report Bug](https://github.com/parvyadav5/Fake-news-detector-truth-lens-/issues)

</div>

---

## 📌 What is TruthLens?

**TruthLens** is an intelligent web application that helps you identify fake news and misinformation. Simply paste any news article or headline, and the system will analyze it using multiple verification methods to give you a credibility score.

> 🎯 **Think of it as a "fact-checking assistant"** that combines AI with real-time web verification to help you make informed decisions about what you read online.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI Analysis** | Machine learning model trained on 80,000+ articles |
| 🔍 **Web Verification** | Cross-references with live news sources |
| ✅ **Fact-Check Integration** | Connects to Google Fact Check API |
| 📊 **Explainable Results** | See exactly WHY something is flagged |
| 💡 **User Feedback** | Help improve the model with your corrections |
| 🌐 **URL Support** | Paste a URL and we'll extract the article |

---

## 🎬 How It Works

### Simple Explanation

1. **You paste** a news article or URL
2. **We analyze** it using 6 different methods
3. **You get** a verdict: ✅ REAL, ❌ FAKE, or ⚠️ UNCERTAIN

### The 6 Verification Methods

```
┌─────────────────────────────────────────────────────────────┐
│                    YOUR NEWS ARTICLE                        │
└─────────────────────────────────────────────────────────────┘
                           │
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  🤖 ML      │ │  🌐 Web     │ │  ✓ Fact     │
    │  Analysis   │ │  Search    │ │  Checks     │
    └─────────────┘ └─────────────┘ └─────────────┘
           │               │               │
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  📰 Source  │ │  📅 Fresh-  │ │  ⚠️ Language │
    │  Check      │ │  ness      │ │  Analysis   │
    └─────────────┘ └─────────────┘ └─────────────┘
           │               │               │
           └───────────────┼───────────────┘
                           ▼
              ┌─────────────────────────┐
              │   📊 FINAL VERDICT      │
              │   + Credibility Score   │
              └─────────────────────────┘
```

| Method | What It Does |
|--------|--------------|
| **ML Analysis** | AI model predicts real/fake based on text patterns |
| **Web Search** | Searches for similar articles to confirm the story |
| **Fact Checks** | Looks up existing fact-checks from verified sources |
| **Source Check** | Evaluates if the source is trustworthy |
| **Freshness** | Checks if the article is recent or outdated |
| **Language Analysis** | Detects clickbait, sensationalism, or biased language |

---

## 🏗️ System Architecture

```mermaid
graph TB
    subgraph Frontend
        A[Web Browser] --> B[HTML/CSS/JS]
        B --> C[User Interface]
    end
    
    subgraph Backend
        D[Flask API] --> E[Routes Handler]
        E --> F[Validation]
        F --> G[Analysis Pipeline]
    end
    
    subgraph Analysis Pipeline
        G --> H[ML Predictor]
        G --> I[Web Verifier]
        G --> J[Fact Checker]
        G --> K[Source Analyzer]
        G --> L[Freshness Check]
        G --> M[Language Analyzer]
    end
    
    subgraph ML Engine
        H --> N[TF-IDF Vectorizer]
        N --> O[Logistic Regression]
        O --> P[Prediction + Confidence]
    end
    
    subgraph External APIs
        I --> Q[NewsAPI]
        J --> R[Google Fact Check API]
    end
    
    subgraph Data Layer
        S[(Training Data<br/>81K Articles)]
        T[(User Feedback)]
        U[(Cache)]
    end
    
    C -->|HTTP POST| D
    G --> V[Score Aggregator]
    V --> W[Final Verdict]
    W -->|JSON Response| C
    
    style A fill:#e1f5fe
    style W fill:#c8e6c9
    style S fill:#fff3e0
```

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core programming language |
| **Flask** | Web framework for API |
| **scikit-learn** | Machine learning (TF-IDF + Logistic Regression) |
| **spaCy** | Natural language processing |
| **Gunicorn** | Production WSGI server |

### Frontend
| Technology | Purpose |
|------------|---------|
| **HTML5** | Page structure |
| **CSS3** | Styling with glassmorphism design |
| **JavaScript** | Interactive UI, API calls |

### APIs & Services
| Service | Purpose |
|---------|---------|
| **NewsAPI** | Fetching related news articles |
| **Google Fact Check API** | Finding existing fact-checks |
| **Render** | Cloud hosting (free tier) |

### Data
| Dataset | Size | Purpose |
|---------|------|---------|
| Original Dataset | 45K articles | Base training data |
| LIAR Dataset | 13K claims | Short statement detection |
| FakeNewsNet | 22K headlines | Headline analysis |
| ISOT | 2K articles | Long-form articles |

---

## 📦 Installation

### Prerequisites
- Python 3.9 or higher
- Git
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/parvyadav5/Fake-news-detector-truth-lens-.git
cd Fake-news-detector-truth-lens-
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables
Create a `.env` file in the root directory:
```env
# Required for web verification features
NEWSAPI_KEY=your_newsapi_key_here
GOOGLE_FACTCHECK_API_KEY=your_google_api_key_here

# Optional
FLASK_DEBUG=1
SECRET_KEY=your_secret_key_here
```

> 💡 **Get your API keys:**
> - NewsAPI: [newsapi.org](https://newsapi.org/) (free for development)
> - Google Fact Check: [Google Cloud Console](https://console.cloud.google.com/)

### Step 5: Run the Application
```bash
python run.py
```

🎉 Open your browser and go to: **http://127.0.0.1:5000**

---

## 📖 How to Use

### Basic Usage

1. **Open the app** in your browser
2. **Paste your text** - Either:
   - Full article text
   - Just a headline
   - A URL to an article
3. **Choose verification mode:**
   - ✅ **Web Verification ON** - More accurate but slower (uses APIs)
   - ⚡ **Web Verification OFF** - Instant ML-only analysis
4. **Click "Analyze"**
5. **Read the results:**
   - 🟢 **REAL** - Likely authentic
   - 🔴 **FAKE** - Likely misinformation
   - 🟡 **UNCERTAIN** - Not enough evidence

### Understanding the Results

```
┌────────────────────────────────────────┐
│  Credibility Score: 73/100             │
│  Verdict: ✅ LIKELY REAL               │
├────────────────────────────────────────┤
│  📊 Score Breakdown:                   │
│  • ML Analysis:      78%               │
│  • Source Trust:     65%               │
│  • Web Confirmation: 80%               │
│  • Fact Checks:      70%               │
│  • Freshness:        72%               │
├────────────────────────────────────────┤
│  💡 Key Signals:                       │
│  ✓ Source is in verified database     │
│  ✓ Similar articles found online      │
│  ⚠ No existing fact-checks found      │
└────────────────────────────────────────┘
```

### Providing Feedback

If you disagree with the verdict:
1. Click **"This is wrong"** button
2. Select the correct label (REAL or FAKE)
3. Your feedback helps improve the model!

---

## 🔌 API Documentation

### Analyze Endpoint

**POST** `/api/analyze`

Analyze a news article for authenticity.

**Request Body:**
```json
{
  "text": "Your news article text here...",
  "url": "https://example.com/article",  // Optional, alternative to text
  "use_web_verification": true            // Optional, default: true
}
```

**Response:**
```json
{
  "status": "success",
  "verdict": "REAL",
  "credibility_score": 73,
  "confidence": 0.85,
  "sub_scores": {
    "ml_score": 0.78,
    "source_credibility": 0.65,
    "web_corroboration": 0.80,
    "fact_check_score": 0.70,
    "freshness_score": 0.72
  },
  "explanation": {
    "summary": "This article appears to be authentic...",
    "signals": [...],
    "recommendations": [...]
  }
}
```

### Health Check Endpoint

**GET** `/api/health`

Check if the server is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-20T10:00:00Z"
}
```

### Feedback Endpoint

**POST** `/api/feedback`

Submit user feedback to improve the model.

**Request Body:**
```json
{
  "text": "The article text...",
  "original_verdict": "FAKE",
  "user_verdict": "REAL",
  "is_correction": true
}
```

---

## 🚨 Troubleshooting

### Common Issues

#### 1. "Server not responding" / Slow first load
**Cause:** Free Render hosting puts the server to sleep after 15 minutes of inactivity.

**Solution:** 
- Wait ~50 seconds for the server to wake up
- Or use a service like [cron-job.org](https://cron-job.org) to ping the server every 14 minutes

#### 2. "Web verification not working"
**Cause:** Missing or invalid API keys.

**Solution:**
1. Check your `.env` file has valid API keys
2. Ensure you haven't exceeded API rate limits
3. Try turning OFF web verification for ML-only mode

#### 3. "Short text not analyzed properly"
**Cause:** Very short inputs (< 5 words) have limited signals.

**Solution:**
- Provide more context if possible
- The ML model works best with at least a sentence

#### 4. "Import Error: spacy model not found"
**Cause:** spaCy language model not downloaded.

**Solution:**
```bash
python -m spacy download en_core_web_sm
```

#### 5. "Module not found" errors
**Cause:** Dependencies not installed or wrong Python environment.

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 🔄 Retraining the Model

Want to improve the model with more data? It's easy!

### Add New Datasets

1. **Prepare your CSV** with `text` and `label` columns
   - `label`: 0 = Fake, 1 = Real
2. **Drop it in** `data/custom/` folder
3. **Run the merge script:**
   ```bash
   python ml/merge_datasets.py
   ```
4. **Retrain the model:**
   ```bash
   python ml/trainer.py
   ```

See [RETRAINING.md](RETRAINING.md) for detailed instructions.

---

## 📁 Project Structure

```
Fake-news-detector-truth-lens-/
│
├── app/                      # Flask application
│   ├── routes.py            # API endpoints
│   ├── aggregator.py        # Score combination logic
│   ├── validation.py        # Input validation
│   ├── cache.py             # Response caching
│   └── feedback.py          # User feedback handling
│
├── ml/                       # Machine Learning
│   ├── trainer.py           # Model training script
│   ├── inference.py         # Prediction logic
│   ├── preprocessor.py      # Text preprocessing
│   ├── merge_datasets.py    # Dataset combination
│   └── models/              # Saved model files
│       ├── classifier.pkl
│       └── vectorizer.pkl
│
├── verification/             # External verification
│   ├── web_search.py        # NewsAPI integration
│   ├── fact_checker.py      # Google Fact Check API
│   └── source_checker.py    # Source credibility
│
├── frontend/                 # Web interface
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/style.css
│       └── js/main.js
│
├── data/                     # Training data
│   ├── custom/              # Drop new datasets here
│   └── feedback/            # User corrections
│
├── config/                   # Configuration
│   └── settings.py          # All settings in one place
│
├── run.py                    # Application entry point
├── Procfile                  # Render deployment
├── requirements.txt          # Python dependencies
└── README.md                 # You are here!
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Ideas for Contribution
- [ ] Add more language support
- [ ] Improve UI/UX design
- [ ] Add browser extension
- [ ] Integrate more fact-checking APIs
- [ ] Add social media URL support

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LIAR Dataset** - William Yang Wang, UCSB
- **FakeNewsNet** - Politifact & GossipCop data
- **ISOT Dataset** - University of Victoria
- **NewsAPI** - For news verification
- **Google Fact Check API** - For fact-check lookups

---

## 📬 Contact

**Parv Yadav** - [@parvyadav5](https://github.com/parvyadav5)

Project Link: [https://github.com/parvyadav5/Fake-news-detector-truth-lens-](https://github.com/parvyadav5/Fake-news-detector-truth-lens-)

---

<div align="center">

**⭐ Star this repo if you found it helpful!**

Made with ❤️ to fight misinformation

</div>
