# 🚀 Quick Start Guide - AI News Reel Generator

## System Overview

**Architecture:**
```
User Input (News Summary)
    ↓
React Frontend (Port 3000)
    ↓ Axios HTTP Request
Flask API Server (Port 5000)
    ↓
Orchestrator Agent
    ├→ Script Generator Agent (Gemini 2.0 Flash)
    ├→ Image Generator Agent (Imagen 4.0 Fast - 9:16)
    ├→ Video Composer Agent (MoviePy + Google TTS)
    └→ Cloud Storage (GCS)
    ↓
MP4 Reel (9:16 vertical video)
```

## Prerequisites

✅ **Installed:**
- Python 3.8+ with venv
- Node.js 18+
- FFmpeg (for video processing)

✅ **Google Cloud:**
- Project ID: `praxis-granite-479510-s0`
- APIs Enabled:
  - Vertex AI API
  - Cloud Storage API
  - Text-to-Speech API
- Service Account: `video-generator-sa`
- GCS Bucket: `ai-videos-praxis-granite-479510-s0`
- Service Account Key: `service-account-key.json`

## 🎬 Installation Complete

### Backend Dependencies ✅
```
google-cloud-aiplatform==1.38.1
google-cloud-storage==2.10.0
google-cloud-texttospeech==2.14.1
google-genai==0.2.2
flask==3.0.0
flask-cors==4.0.0
python-dotenv==1.0.0
Pillow==10.1.0
moviepy==1.0.3
pydub==0.25.1
imageio-ffmpeg==0.4.9
```

### Frontend Dependencies ✅
```
react@18.2.0
react-dom@18.2.0
axios@1.6.2
vite@5.0.8
@vitejs/plugin-react@4.2.1
```

## 🚀 How to Run

### Terminal 1 - Backend (Flask API)
```powershell
cd "d:\video generation\orchestrator_agent"
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Expected Output:**
```
🚀 Starting News Reel Generator API...
📦 Project ID: praxis-granite-479510-s0
🪣 GCS Bucket: ai-videos-praxis-granite-479510-s0
🌍 Location: us-central1
🎬 Script Generator initialized - Model: gemini-2.0-flash-exp
🖼️ Image Generator initialized - Model: imagen-4.0-fast-generate-001
🎙️ Video Composer initialized with Google TTS
✅ Orchestrator Agent ready
 * Running on http://127.0.0.1:5000
```

### Terminal 2 - Frontend (React + Vite)
```powershell
cd "d:\video generation\reel-frontend"
npm run dev
```

**Expected Output:**
```
VITE v5.0.8  ready in XXXms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

## 📝 Testing the System

### Test 1: Health Check
```powershell
# In Terminal 3
curl http://localhost:5000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "news-reel-generator",
  "timestamp": "2025-11-29T..."
}
```

### Test 2: Generate Sample Reel

1. **Open Frontend**: http://localhost:3000
2. **Click "Load Sample"** - This loads a test news summary
3. **Select Scene Count**: Choose 3-5 scenes (fewer = faster testing)
4. **Click "Generate Reel"**

**Expected Flow:**
```
Step 1: Generating script with Gemini...       (Progress: 10%)
Step 2: Generating images with Imagen...       (Progress: 50%)
Step 3: Creating video with TTS audio...       (Progress: 80%)
Step 4: Uploading to Cloud Storage...          (Progress: 90%)
Complete!                                       (Progress: 100%)
```

### Test 3: Manual API Test
```powershell
# Test via PowerShell
$body = @{
    news_summary = "Breaking news: AI technology revolutionizes content creation industry."
    num_scenes = 3
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/generate_reel" -Method POST -Body $body -ContentType "application/json"
```

**Expected Response:**
```json
{
  "job_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "processing",
  "message": "Reel generation started"
}
```

**Check Job Status:**
```powershell
# Replace JOB_ID with actual ID from previous response
Invoke-RestMethod -Uri "http://localhost:5000/api/job_status/JOB_ID"
```

## 🎯 Expected Results

### Successful Generation:
1. **Script Generated**: 3-8 scenes with image prompts, narration, and duration
2. **Images Created**: High-quality 1080x1920 (9:16) PNG images
3. **Audio Synced**: TTS narration perfectly aligned with images
4. **Video Output**: MP4 file with:
   - Resolution: 1080x1920 (vertical)
   - Duration: Total of all scene durations (typically 15-30 seconds)
   - Audio: Synchronized voiceover
   - Format: H.264 video + AAC audio

### Sample Output Structure:
```
Scene 1: [Image 1] + [Audio 1] → 4 seconds
Scene 2: [Image 2] + [Audio 2] → 5 seconds  
Scene 3: [Image 3] + [Audio 3] → 4 seconds
Total Duration: ~13 seconds
```

## 🐛 Troubleshooting

### Backend Won't Start
```powershell
# Check virtual environment
cd "d:\video generation\orchestrator_agent"
.\venv\Scripts\Activate.ps1

# Verify dependencies
pip list | Select-String "google-cloud"

# Check service account key
Test-Path .\service-account-key.json
```

### Frontend Won't Start
```powershell
# Reinstall dependencies
cd "d:\video generation\reel-frontend"
Remove-Item -Recurse node_modules, package-lock.json
npm install
npm run dev
```

### FFmpeg Missing
```powershell
# Check FFmpeg installation
ffmpeg -version

# If not found, download from: https://ffmpeg.org/download.html
# Or install via chocolatey:
choco install ffmpeg
```

### API Errors
- **403 Forbidden**: Check service account permissions (Vertex AI User, Storage Admin)
- **404 Not Found**: Verify Vertex AI API is enabled
- **Import Error**: Run `pip install -r requirements.txt` again

### Video Generation Fails
- Check backend logs for specific error messages
- Verify all APIs are enabled in Google Cloud Console
- Ensure service account has correct roles
- Check GCS bucket exists and is accessible

## 📊 Monitoring Progress

### Backend Logs
Watch for these emoji markers:
- 🎬 = Script Generation
- 🖼️ = Image Generation  
- 🎙️ = Audio Generation
- 💾 = Video Saving
- ✅ = Success
- ❌ = Error

### Frontend Progress Bar
- 0-10%: Initializing
- 10-40%: Script generation
- 40-70%: Image generation
- 70-90%: Video composition
- 90-100%: Uploading to storage

## 🎉 Success Indicators

1. ✅ Backend shows "Orchestrator Agent ready"
2. ✅ Frontend loads without errors
3. ✅ Health check returns status: healthy
4. ✅ Video player shows generated reel
5. ✅ Download button works
6. ✅ Scene breakdown displays correctly
7. ✅ GCS bucket contains video file

## 📁 File Locations

- **Backend Code**: `d:\video generation\orchestrator_agent\`
- **Frontend Code**: `d:\video generation\reel-frontend\`
- **Backend Logs**: Console output
- **Generated Videos**: GCS bucket + temporary local files
- **Service Account**: `d:\video generation\orchestrator_agent\service-account-key.json`

## 🔥 Next Steps

After successful test:
1. Try different news summaries
2. Adjust number of scenes (3-8 recommended)
3. Review scene breakdown for quality
4. Check video quality and audio sync
5. Test download functionality
6. Verify videos in GCS bucket

## 📞 Support

If issues persist:
1. Check all prerequisites are met
2. Verify Google Cloud APIs are enabled
3. Ensure service account has correct permissions
4. Review backend logs for specific errors
5. Check FFmpeg is installed and accessible

---

**System Ready for Testing! 🚀**
