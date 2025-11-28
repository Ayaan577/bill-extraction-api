# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Get Google Gemini API Key (2 minutes)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the API key

### Step 2: Setup Environment (1 minute)

**Windows (PowerShell):**
```powershell
# Run setup script
.\setup.ps1

# Edit .env file and add your API key
notepad .env
```

**Linux/Mac:**
```bash
# Make setup script executable
chmod +x setup.sh

# Run setup script
./setup.sh

# Edit .env file and add your API key
nano .env
```

**Manual Setup (any OS):**
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and edit environment file
cp .env.example .env
# Add your GOOGLE_API_KEY to .env
```

### Step 3: Run the API (30 seconds)

```bash
python app.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 4: Test the API (1 minute)

**Option A: Browser**
- Open http://localhost:8000
- You should see: `{"status":"running",...}`

**Option B: Test Script**
```bash
# In a new terminal
python test_api.py
```

**Option C: cURL**
```bash
curl -X POST http://localhost:8000/extract-bill-data \
  -H "Content-Type: application/json" \
  -d "{\"document\": \"https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?...\"}"
```

## 📋 Checklist

- [ ] Python 3.9+ installed
- [ ] Google Gemini API key obtained
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with `GOOGLE_API_KEY`
- [ ] Poppler installed (for PDF support)
- [ ] API running on localhost:8000
- [ ] Health check endpoint working
- [ ] Test extraction working

## 🔧 Install Poppler (For PDF Processing)

**Windows:**
```powershell
# Option 1: Chocolatey
choco install poppler

# Option 2: Manual
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
# Extract and add bin\ to PATH
```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

## 🐳 Using Docker (Alternative)

If you prefer Docker:

```bash
# Build image
docker build -t bill-extraction-api .

# Run container
docker run -p 8000:8000 -e GOOGLE_API_KEY=your_key_here bill-extraction-api

# Or use docker-compose
docker-compose up
```

## 🌐 Deploy to Render (Recommended)

1. Push code to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com/)
3. Click "New +" → "Web Service"
4. Connect your GitHub repo
5. Render will auto-detect `render.yaml`
6. Add `GOOGLE_API_KEY` in environment variables
7. Click "Create Web Service"
8. Done! Your API is live 🎉

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

## ❓ Troubleshooting

### API won't start
- Check if port 8000 is already in use
- Verify Python version: `python --version` (should be 3.9+)
- Check if virtual environment is activated

### "GOOGLE_API_KEY not found"
- Ensure `.env` file exists in project root
- Check that `GOOGLE_API_KEY=your_key` is in `.env`
- Don't use quotes around the key in `.env`
- Restart the API after editing `.env`

### PDF processing fails
- Install Poppler (see above)
- Verify installation: `pdfinfo -v`

### Module not found errors
- Activate virtual environment
- Reinstall: `pip install -r requirements.txt`

## 📚 Next Steps

1. ✅ Test with training samples in `TRAINING_SAMPLES/` folder
2. ✅ Review the [README.md](README.md) for architecture details
3. ✅ Deploy to Render/Railway (see [DEPLOYMENT.md](DEPLOYMENT.md))
4. ✅ Test your deployed endpoint
5. ✅ Submit your GitHub repo and API endpoint

## 💡 Tips

- Test locally first before deploying
- Use `test_api.py` to validate responses
- Check logs if extraction fails
- Keep API key secret (never commit to Git)
- Monitor token usage in responses

## 🎯 Ready to Submit?

- [ ] API deployed and accessible
- [ ] Endpoint follows exact schema
- [ ] GitHub repo public with good commit history
- [ ] README.md is comprehensive
- [ ] .env not committed to Git
- [ ] Tested with multiple sample bills
- [ ] Response format validated

Good luck! 🚀
