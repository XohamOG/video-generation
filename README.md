# 🎬 AI News Reel Generator

> **Automated multilingual video reels from news summaries**  
> Transform news articles into engaging 9:16 vertical videos with AI-generated visuals, voiceovers, and cloud storage.

[![Telegram Bot](https://img.shields.io/badge/Telegram-@VishwasNetra__bot-blue?logo=telegram)](https://t.me/VishwasNetra_bot)
[![Google Cloud](https://img.shields.io/badge/Google%20Cloud-Vertex%20AI-4285F4?logo=google-cloud)](https://cloud.google.com/vertex-ai)
[![React](https://img.shields.io/badge/React-18.2.0-61DAFB?logo=react)](https://reactjs.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-000000?logo=flask)](https://flask.palletsprojects.com/)

---

## 🚀 Quick Start

```powershell
# Start both backend and frontend
.\start.ps1

# Backend: http://localhost:5000
# Frontend: http://localhost:3000
# Telegram Bot: @VishwasNetra_bot
```

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI-Powered Generation** | Uses Gemini 2.0 Flash for scripts, Imagen 3.0 for images |
| 🌍 **Multilingual Support** | Auto-detects language (Hindi, Marathi, English + more) |
| 🎙️ **Text-to-Speech** | Google Cloud TTS with native voices for each language |
| ☁️ **Cloud Storage** | Automatic upload to Google Cloud Storage with signed URLs |
| 📱 **Telegram Bot** | Generate reels directly via [@VishwasNetra_bot](https://t.me/VishwasNetra_bot) |
| 🔄 **Smart Fallback** | Reuses successful images if generation fails |
| 🎨 **9:16 Vertical Format** | Perfect for Instagram Reels, YouTube Shorts, TikTok |
| ⚡ **Real-time Progress** | Live updates during generation (script → images → video) |

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Telegram Bot   │
│ @VishwasNetra   │ ────┐
└─────────────────┘     │
                        ▼
┌─────────────┐      ┌──────────────────┐      ┌────────────────┐
│   React     │      │   Orchestrator   │      │   Vertex AI    │
│  Frontend   │─────▶│     Agent        │─────▶│                │
│ Port 3000   │      │   (Flask API)    │      │  Gemini 2.0    │
└─────────────┘      │   Port 5000      │      │  Imagen 3.0    │
                     └──────────────────┘      │  Cloud TTS     │
                              │                 └────────────────┘
                              ▼
                     ┌──────────────────┐
                     │ Google Cloud     │
                     │ Storage (GCS)    │
                     │ 24hr Signed URLs │
                     └──────────────────┘
```

**Processing Pipeline:**
```
News Input → Script Generation → Image Generation → Video Composition → Cloud Upload
   (Text)      (Gemini AI)         (Imagen AI)        (MoviePy+TTS)      (GCS)
```

---

## 📦 Project Structure

```
video-generation/
├── orchestrator_agent/          # Main agent system
│   ├── sub_agents/              # Specialized AI agents
│   │   ├── script_generator_agent.py    # Gemini-powered script creation
│   │   ├── image_generator_agent.py     # Imagen-powered image generation
│   │   └── video_composer_agent.py      # TTS + video composition
│   ├── utils/
│   │   └── gcs_storage.py       # Cloud storage handler
│   ├── orchestrator_tool.py     # Main orchestrator
│   ├── api_server.py            # Flask REST API
│   └── .env                     # Environment config
├── reel-frontend/               # React + Vite UI
│   ├── src/
│   │   ├── App.jsx              # Main UI component
│   │   └── App.css              # Styling
│   └── package.json
├── start.ps1                    # Quick start script
└── README.md                    # This file
```

---

## 🎯 Use Cases

### 1. Telegram Bot Integration
Send news to [@VishwasNetra_bot](https://t.me/VishwasNetra_bot) and receive video reels automatically.

```
User: [Sends news text in Hindi/Marathi/English]
Bot:  🎬 Generating reel with 5 scenes...
      ⏳ Script created
      ⏳ Generating images...
      ⏳ Composing video...
      ✅ [Sends video]
```

### 2. Web Interface
Interactive UI at `http://localhost:3000`:
- Paste news summary
- Select number of scenes (3-8)
- Watch real-time progress
- Download or share video

### 3. API Integration
```bash
curl -X POST http://localhost:5000/api/generate_reel \
  -H "Content-Type: application/json" \
  -d '{
    "news_summary": "भारत में नई तकनीक की घोषणा",
    "num_scenes": 5
  }'
```

---

## 🛠️ Setup Guide

### Prerequisites
- ✅ Python 3.9+
- ✅ Node.js 16+
- ✅ Google Cloud account ([Free $300 credit](https://cloud.google.com/free))
- ✅ FFmpeg installed

### 1️⃣ Google Cloud Configuration

**Enable APIs:**
```bash
gcloud services enable aiplatform.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable texttospeech.googleapis.com
```

**Create Service Account:**
```bash
gcloud iam service-accounts create video-generator-sa \
  --display-name="Video Generator Service Account"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:video-generator-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:video-generator-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.objectAdmin"

# Download key
gcloud iam service-accounts keys create service-account-key.json \
  --iam-account=video-generator-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

**Create Storage Bucket:**
```bash
gsutil mb -p YOUR_PROJECT_ID -l us-central1 gs://ai-videos-YOUR_PROJECT_ID
```

### 2️⃣ Backend Setup

```powershell
cd orchestrator_agent

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your credentials

# Run server
python api_server.py
```

**Environment Variables (`.env`):**
```env
GCP_PROJECT_ID=your-project-id
GCS_BUCKET_NAME=ai-videos-your-project-id
LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
```

### 3️⃣ Frontend Setup

```powershell
cd reel-frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

---

## 🌐 Multilingual Support

### Supported Languages

| Language | Code | Auto-Detected | Voice Quality |
|----------|------|---------------|---------------|
| 🇮🇳 Hindi | hi-IN | ✅ | Neural2 (High) |
| 🇮🇳 Marathi | mr-IN | ✅ | Wavenet (High) |
| 🇺🇸 English | en-US | ✅ | Neural2 (High) |
| 🇪🇸 Spanish | es-ES | ✅ | Neural2 (High) |
| 🇫🇷 French | fr-FR | ✅ | Neural2 (High) |
| 🇩🇪 German | de-DE | ✅ | Neural2 (High) |
| 🇯🇵 Japanese | ja-JP | ✅ | Neural2 (High) |
| 🇨🇳 Chinese | zh-CN | ✅ | Wavenet (High) |

**How it works:**
1. System detects input language automatically
2. Generates narration in the same language
3. Selects appropriate TTS voice
4. Image prompts always in English (for AI compatibility)

**Example:**
```python
# Hindi input
Input: "भारत में नई तकनीक"
→ Narration: Hindi (hi-IN-Neural2-B)
→ Image Prompt: "New technology in India" (English)

# Marathi input  
Input: "महाराष्ट्रात नवीन तंत्रज्ञान"
→ Narration: Marathi (mr-IN-Wavenet-A)
→ Image Prompt: "New technology in Maharashtra" (English)
```

---

## 📡 API Reference

### Generate Reel
```http
POST /api/generate_reel
Content-Type: application/json

{
  "news_summary": "Your news text in any language...",
  "num_scenes": 5
}
```

**Response:**
```json
{
  "job_id": "abc-123-def-456",
  "status": "processing",
  "message": "Reel generation started"
}
```

### Check Status
```http
GET /api/job_status/{job_id}
```

**Response:**
```json
{
  "job_id": "abc-123-def-456",
  "status": "completed",
  "progress": 100,
  "video_url": "https://storage.googleapis.com/...",
  "scenes": [
    {
      "scene_number": 1,
      "narration": "Scene text...",
      "duration": 4
    }
  ]
}
```

### Health Check
```http
GET /health
```

---

## 💰 Cost Estimates

| Component | Cost per Reel | Free Tier |
|-----------|---------------|-----------|
| Gemini 2.0 Flash (Script) | ~$0.001 | ✅ Included |
| Imagen 3.0 (5 images) | ~$0.02 | ✅ Included |
| Google TTS (5 scenes) | ~$0.001 | 4M chars/month free |
| Cloud Storage | ~$0.0002/month | 5GB free |
| **Total per Reel** | **~$0.02** | |

**With $300 free credit**: ~15,000 reels 🎉

---

## 🔧 Advanced Features

### Smart Image Fallback
If image generation fails (rate limits, timeouts):
- ✅ Automatically retries 3 times with exponential backoff
- ✅ Reuses previous successful image if all retries fail
- ✅ No placeholder "error" images in final video

### Rate Limiting Protection
- 1.5-second delay between image requests
- Exponential backoff on errors (2s, 4s, 8s)
- Progress tracking for transparency

### Cloud Storage Integration
- Automatic upload to GCS after video generation
- 24-hour signed URLs for secure sharing
- Organized folder structure (`reels/reel_YYYYMMDD_HHMMSS.mp4`)
- Local backup retained for debugging

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [AGENT_API_DOCUMENTATION.md](AGENT_API_DOCUMENTATION.md) | Complete API specs for all agents |
| [CLOUD_STORAGE_SETUP.md](CLOUD_STORAGE_SETUP.md) | GCS integration guide |
| [MULTILINGUAL_FEATURES.md](MULTILINGUAL_FEATURES.md) | Language support details |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Development history & architecture |

---

## 🤖 Telegram Bot Usage

**Bot:** [@VishwasNetra_bot](https://t.me/VishwasNetra_bot)

**Commands:**
```
/start - Get started with the bot
/help  - View usage instructions
```

**Workflow:**
1. Send any news text to the bot (Hindi/Marathi/English)
2. Bot generates a 5-scene video reel automatically
3. Receive video with synced audio and visuals
4. Share directly on social media

---

## 🐛 Troubleshooting

### Common Issues

**❌ "Authentication failed"**
```bash
# Verify credentials
echo $env:GOOGLE_APPLICATION_CREDENTIALS
# Should point to valid JSON key file
```

**❌ "Bucket not found"**
```bash
# Create bucket
gsutil mb -p YOUR_PROJECT_ID gs://ai-videos-YOUR_PROJECT_ID
```

**❌ "FFmpeg not found"**
```powershell
# Windows (using Chocolatey)
choco install ffmpeg

# Verify installation
ffmpeg -version
```

**❌ "Image generation timeout"**
- System automatically retries 3 times
- Falls back to reusing previous successful image
- Check logs for specific error messages

**❌ "CORS error in frontend"**
- Ensure backend is running on port 5000
- Check `vite.config.js` proxy configuration

### Debug Mode

Enable verbose logging:
```python
# In orchestrator_agent/api_server.py
logging.basicConfig(level=logging.DEBUG)
```

---

## 🚢 Production Deployment

### Backend (Google Cloud Run)
```bash
cd orchestrator_agent

gcloud run deploy video-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --timeout 600 \
  --set-env-vars GCP_PROJECT_ID=your-project,GCS_BUCKET_NAME=your-bucket
```

### Frontend (Netlify/Vercel)
```bash
cd reel-frontend
npm run build
netlify deploy --prod --dir=dist
```

### Telegram Bot
Deploy bot service with webhook to your Cloud Run URL.

---

## 🔒 Security Best Practices

⚠️ **Critical:**
- Never commit `service-account-key.json` to Git
- Add to `.gitignore` immediately
- Use environment variables for all secrets
- Enable bucket access controls
- Implement rate limiting for public APIs
- Use signed URLs with short expiration (24hr default)

**Production Checklist:**
- [ ] Enable VPC for Cloud Run
- [ ] Set up Cloud Armor for DDoS protection
- [ ] Configure Cloud CDN for video delivery
- [ ] Implement user authentication
- [ ] Add request throttling
- [ ] Set up monitoring alerts
- [ ] Enable audit logging

---

## 📊 Monitoring

### Logs
```bash
# Backend logs
cd orchestrator_agent
python api_server.py

# Check for:
# ✅ "Orchestrator Agent ready"
# ✅ "GCS Storage enabled"
# ✅ Image generation progress
```

### Metrics to Track
- Video generation success rate
- Average generation time per scene
- Image generation failures (should trigger fallback)
- Cloud storage upload success rate
- Language detection accuracy

---

## 🤝 Contributing

We welcome contributions! Please:
1. Fork the repository
2. Create a feature branch
3. Test thoroughly with multilingual inputs
4. Submit a pull request

---

## 📄 License

MIT License - see LICENSE file for details

---

## 🆘 Support

- **Telegram Bot:** [@VishwasNetra_bot](https://t.me/VishwasNetra_bot)
- **Documentation:** Check docs/ folder
- **Google Cloud:** [Vertex AI Docs](https://cloud.google.com/vertex-ai/docs)
- **Issues:** Open GitHub issue with logs

---

## 🌟 Acknowledgments

Built with:
- **Google Cloud Vertex AI** - Gemini 2.0 Flash & Imagen 3.0
- **Google Cloud TTS** - Multilingual voice synthesis
- **MoviePy** - Video composition
- **Flask** - Backend API
- **React + Vite** - Modern frontend
- **Telegram Bot API** - Messaging integration

---

Made with ❤️ for multilingual news content creators
