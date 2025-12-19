 # Deployment Guide (Free Hosting on Render.com)

This guide will help you deploy your Fake News Detector to the web for free.

## 1. Prepare for Deployment
I have already prepared the necessary files for you:
- `requirements.txt`: List of Python libraries.
- `Procfile`: Command to start the server.
- `.gitignore`: Configured to include your trained models (`ml/models/`) but ignore massive raw data files.

## 2. Push to GitHub
1. Create a new repository on GitHub.
2. Push your project code:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   # Replace with your repo URL
   git remote add origin https://github.com/YOUR_USERNAME/fake-news-detector.git
   git push -u origin main
   ```

## 3. Deploy on Render (Free)
1. Go to [dashboard.render.com](https://dashboard.render.com/) and sign up.
2. Click **New +** -> **Web Service**.
3. Use **Connect a repository from GitHub** and select your repo.
4. Configure the service:
   - **Name**: `fake-news-detector` (or similar)
   - **Region**: Closest to you (e.g., Singapore/Ohio)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app`
   - **Instance Type**: **Free**

5. **Advanced**: Click on "Advanced" to add Environment Variables:
   - `NEWSAPI_KEY`: (Your Key)
   - `GOOGLE_FACTCHECK_API_KEY`: (Your Key)
   - `FLASK_DEBUG`: `0`
   - `SECRET_KEY`: (Generate a random string)

6. Click **Create Web Service**.

## 4. Done!
Render will build your app (takes ~5 mins). Once active, you will get a URL like `https://fake-news-detector.onrender.com`.

### Note on Database
This deployment uses ephemeral storage. **Training data uploaded to `data/custom` will vanish if the server restarts.**
To persist data, you would need a persistent disk (paid feature) or use a database service (PostgreSQL).
For a free demo app, just retrain locally and push the new model files to GitHub!
