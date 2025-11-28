# Deployment Guide

## 🚀 Quick Deployment Options

### Option 1: Render (Recommended - Free Tier Available)

1. **Prerequisites**
   - GitHub account
   - Render account (https://render.com)
   - Google Gemini API key

2. **Steps**
   ```bash
   # 1. Push your code to GitHub
   git init
   git add .
   git commit -m "Initial commit: Bill extraction API"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   
   # 2. Go to Render Dashboard
   # - Click "New +" → "Web Service"
   # - Connect your GitHub repository
   # - Render will auto-detect render.yaml
   
   # 3. Set Environment Variables in Render Dashboard
   # - GOOGLE_API_KEY: your_actual_api_key
   
   # 4. Deploy!
   # Render will automatically build and deploy
   ```

3. **Your API will be available at:**
   - `https://your-service-name.onrender.com`

4. **Important Notes:**
   - Free tier: API spins down after inactivity (cold start ~30-60 seconds)
   - Install Poppler in render.yaml build command if needed:
     ```yaml
     buildCommand: "apt-get update && apt-get install -y poppler-utils && pip install -r requirements.txt"
     ```

### Option 2: Railway

1. **Prerequisites**
   - GitHub account
   - Railway account (https://railway.app)
   - Google Gemini API key

2. **Steps**
   ```bash
   # 1. Push to GitHub (same as Render)
   
   # 2. Go to Railway Dashboard
   # - Click "New Project"
   # - Select "Deploy from GitHub repo"
   # - Choose your repository
   
   # 3. Set Environment Variables
   # - GOOGLE_API_KEY: your_actual_api_key
   
   # 4. Deploy
   # Railway will auto-detect railway.toml and deploy
   ```

3. **Your API will be available at:**
   - Railway provides a custom URL

### Option 3: Heroku

1. **Prerequisites**
   - Heroku account
   - Heroku CLI installed

2. **Steps**
   ```bash
   # 1. Login to Heroku
   heroku login
   
   # 2. Create app
   heroku create your-bill-extraction-api
   
   # 3. Add buildpack for Poppler (required for PDFs)
   heroku buildpacks:add --index 1 https://github.com/heroku/heroku-buildpack-apt
   
   # 4. Create Aptfile (for Poppler)
   echo "poppler-utils" > Aptfile
   
   # 5. Set environment variable
   heroku config:set GOOGLE_API_KEY=your_actual_api_key
   
   # 6. Deploy
   git push heroku main
   
   # 7. Open
   heroku open
   ```

### Option 4: Google Cloud Run

1. **Prerequisites**
   - Google Cloud account
   - gcloud CLI installed
   - Docker installed

2. **Steps**
   ```bash
   # 1. Create Dockerfile
   # See Dockerfile in repository
   
   # 2. Build and deploy
   gcloud run deploy bill-extraction-api \
     --source . \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars GOOGLE_API_KEY=your_key
   
   # 3. Your API URL will be shown after deployment
   ```

### Option 5: Vercel (Serverless)

1. **Prerequisites**
   - Vercel account (https://vercel.com)
   - Node.js installed (for Vercel CLI)

2. **Steps**
   ```bash
   # 1. Install Vercel CLI
   npm i -g vercel
   
   # 2. Login
   vercel login
   
   # 3. Deploy
   vercel
   
   # 4. Set environment variables in Vercel Dashboard
   # - GOOGLE_API_KEY: your_actual_api_key
   
   # 5. Deploy to production
   vercel --prod
   ```

### Option 6: ngrok (Local Testing/Demo)

For quick testing without actual deployment:

```bash
# 1. Install ngrok
# Download from https://ngrok.com/download

# 2. Run your API locally
python app.py

# 3. In another terminal, expose with ngrok
ngrok http 8000

# 4. Use the ngrok URL (e.g., https://abc123.ngrok.io)
# This URL is temporary and changes each time
```

## 📋 Pre-Deployment Checklist

- [ ] Google Gemini API key obtained
- [ ] All dependencies in requirements.txt
- [ ] .env.example created (don't commit .env)
- [ ] .gitignore includes .env
- [ ] README.md is complete
- [ ] Code tested locally
- [ ] Health check endpoint works
- [ ] Main extraction endpoint tested
- [ ] Git repository initialized
- [ ] Code committed to GitHub

## 🧪 Testing Your Deployed API

```bash
# Health check
curl https://your-api-url.com/health

# Extract bill data
curl -X POST https://your-api-url.com/extract-bill-data \
  -H "Content-Type: application/json" \
  -d '{"document": "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?..."}'
```

## 🐛 Common Deployment Issues

### Issue: Poppler not found (PDF processing fails)
**Solution:** Add Poppler to your deployment:
- **Render**: Update `render.yaml` buildCommand
- **Heroku**: Add Aptfile with `poppler-utils`
- **Docker**: Add to Dockerfile: `RUN apt-get install -y poppler-utils`

### Issue: API key not found
**Solution:** 
- Ensure environment variable `GOOGLE_API_KEY` is set in platform
- Check variable name is exactly `GOOGLE_API_KEY`
- Verify the key is valid at https://makersuite.google.com/app/apikey

### Issue: Cold starts on free tier
**Solution:**
- Free tiers sleep after inactivity
- First request will take 30-60 seconds
- Upgrade to paid tier for always-on
- Or implement a keep-alive ping

### Issue: Timeout on large PDFs
**Solution:**
- Increase timeout in platform settings
- Render: Set `healthCheckPath` with longer timeout
- Consider processing pages in batches

## 💰 Cost Comparison

| Platform | Free Tier | Pros | Cons |
|----------|-----------|------|------|
| Render | 750 hrs/month | Easy setup, auto-deploy | Cold starts |
| Railway | $5 credit | Fast, no cold starts | Limited free tier |
| Heroku | Limited | Mature platform | Requires credit card |
| Cloud Run | 2M requests/month | Scalable, fast | GCP complexity |
| Vercel | Generous limits | Serverless, fast | Function limits |
| ngrok | Free (temp URLs) | Instant, local | Temporary only |

## 📝 Recommended: Render Deployment

For this hackathon, **Render** is recommended because:
1. ✅ Free tier available
2. ✅ Auto-deployment from GitHub
3. ✅ Easy environment variable management
4. ✅ Supports Python with apt packages
5. ✅ Simple configuration (render.yaml)

## 🔗 After Deployment

1. Test your API endpoint thoroughly
2. Update your submission with the deployed URL
3. Keep the API running during evaluation
4. Monitor logs for any issues
5. Have ngrok as backup if needed

## 📞 Support

If you face deployment issues:
1. Check platform-specific logs
2. Verify environment variables
3. Test locally first
4. Check Poppler installation
5. Verify API key is valid
