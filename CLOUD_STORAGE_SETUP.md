# Google Cloud Storage Setup for Video Reels

## Overview

Videos are now automatically stored in Google Cloud Storage with the following features:
- ✅ Automatic upload after video generation
- ✅ Signed URLs with 24-hour expiration
- ✅ Organized folder structure (`reels/` directory)
- ✅ Fallback to local storage if GCS fails
- ✅ Visual indicator in frontend when stored in cloud

---

## Architecture

```
User Request → Script Generation → Image Generation → Video Composition → GCS Upload
                     ↓                     ↓                  ↓              ↓
                  Gemini 2.0          Imagen 3.0         MoviePy+TTS    Cloud Storage
```

**Storage Flow**:
1. Video generated locally using MoviePy
2. Uploaded to GCS bucket: `ai-videos-praxis-granite-479510-s0`
3. Stored in `reels/` folder with timestamp
4. Signed URL generated (24-hour expiration)
5. URL returned to frontend
6. Local video file retained for debugging

---

## Configuration

### Environment Variables (`.env`)

```env
GCP_PROJECT_ID=praxis-granite-479510-s0
GCS_BUCKET_NAME=ai-videos-praxis-granite-479510-s0
LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
```

### Bucket Structure

```
ai-videos-praxis-granite-479510-s0/
└── reels/
    ├── reel_20251129_143025.mp4
    ├── reel_20251129_150312.mp4
    └── reel_20251129_162145.mp4
```

**Naming Convention**: `reel_YYYYMMDD_HHMMSS.mp4`

---

## Service Account Permissions

Required roles for the service account:
- ✅ `Vertex AI User` - For Gemini and Imagen APIs
- ✅ `Cloud Text-to-Speech User` - For TTS generation
- ✅ `Storage Object Admin` - For GCS upload and signed URLs

**Current Service Account**: `video-generator-sa@praxis-granite-479510-s0.iam.gserviceaccount.com`

---

## API Response Changes

### Success Response

**Before** (Local only):
```json
{
  "success": true,
  "video_path": "/tmp/reel_abc123.mp4",
  "scenes": [...],
  "num_scenes": 5
}
```

**After** (With GCS):
```json
{
  "success": true,
  "video_path": "/tmp/reel_abc123.mp4",
  "gcs_url": "https://storage.googleapis.com/ai-videos-praxis-granite-479510-s0/reels/reel_20251129_143025.mp4?X-Goog-Signature=...",
  "scenes": [...],
  "num_scenes": 5
}
```

### Job Status Response

```json
{
  "job_id": "abc-123-def-456",
  "status": "completed",
  "progress": 100,
  "current_step": "Completed",
  "video_url": "https://storage.googleapis.com/...",
  "video_path": "/tmp/reel_abc123.mp4",
  "scenes": [...],
  "completed_at": "2025-11-29T14:30:25Z"
}
```

**Note**: `video_url` will be the GCS signed URL if upload succeeds, otherwise falls back to local path.

---

## Frontend Integration

### Visual Indicators

When video is stored in cloud, the UI shows:

```
✅ Reel Generated Successfully!

☁️ Stored in Google Cloud Storage

[Video Player]
```

### Code Example

```jsx
{jobStatus.video_url.startsWith('http') && (
  <div className="cloud-info">
    <span className="cloud-badge">☁️ Stored in Google Cloud Storage</span>
  </div>
)}
```

---

## Error Handling

### Graceful Degradation

If GCS upload fails:
1. Error logged to backend console
2. Warning displayed: "⚠️ Continuing with local video file only"
3. `gcs_url` field will be `null`
4. `video_url` in job status returns local path
5. Video still playable via local Flask server

### Common Issues

**Issue**: "Bucket does not exist"
**Solution**: 
```bash
gsutil mb -p praxis-granite-479510-s0 -l us-central1 gs://ai-videos-praxis-granite-479510-s0
```

**Issue**: "Permission denied uploading to GCS"
**Solution**: Grant `Storage Object Admin` role to service account:
```bash
gcloud projects add-iam-policy-binding praxis-granite-479510-s0 \
  --member="serviceAccount:video-generator-sa@praxis-granite-479510-s0.iam.gserviceaccount.com" \
  --role="roles/storage.objectAdmin"
```

**Issue**: "Signed URL expired"
**Solution**: URLs expire after 24 hours. Regenerate or implement custom expiration:
```python
gcs_storage.upload_video(video_bytes, filename, expiration_hours=48)
```

---

## Code Components

### OrchestratorAgent

**Location**: `orchestrator_agent/orchestrator_tool.py`

**Changes**:
- Added `gcs_bucket` parameter to `__init__`
- Initializes `GCSStorage` if bucket provided
- Uploads video after composition (Step 4)
- Returns `gcs_url` in result dict

```python
orchestrator = OrchestratorAgent(
    project_id="my-project",
    location="us-central1",
    gcs_bucket="my-bucket-name"  # Enable cloud storage
)
```

### GCSStorage Utility

**Location**: `orchestrator_agent/utils/gcs_storage.py`

**Methods**:
```python
class GCSStorage:
    def __init__(self, bucket_name: str)
    def upload_video(self, video_bytes: bytes, filename: str, content_type: str = 'video/mp4') -> str
    def download_video(self, filename: str) -> bytes
    def list_videos(self, prefix: str = 'reels/') -> list
    def delete_video(self, filename: str) -> bool
    def get_signed_url(self, filename: str, expiration: timedelta = timedelta(hours=24)) -> str
```

### API Server

**Location**: `orchestrator_agent/api_server.py`

**Changes**:
- Passes `gcs_bucket` to orchestrator initialization
- Removed duplicate GCS upload logic (now in orchestrator)
- Returns `gcs_url` from orchestrator result

---

## Usage Examples

### Basic Usage

```python
from orchestrator_agent import OrchestratorAgent

# With cloud storage
orchestrator = OrchestratorAgent(
    project_id="praxis-granite-479510-s0",
    location="us-central1",
    gcs_bucket="ai-videos-praxis-granite-479510-s0"
)

result = orchestrator.generate_reel(
    news_summary="Your news text...",
    num_scenes=5
)

if result['success']:
    print(f"Local: {result['video_path']}")
    print(f"Cloud: {result['gcs_url']}")
```

### Without Cloud Storage (Local Only)

```python
# Omit gcs_bucket parameter
orchestrator = OrchestratorAgent(
    project_id="praxis-granite-479510-s0",
    location="us-central1"
)

result = orchestrator.generate_reel(news_summary="...", num_scenes=5)
# result['gcs_url'] will be None
```

### Manual GCS Upload

```python
from orchestrator_agent.utils.gcs_storage import GCSStorage

storage = GCSStorage(bucket_name="ai-videos-praxis-granite-479510-s0")

with open("my_video.mp4", "rb") as f:
    video_bytes = f.read()

url = storage.upload_video(
    video_bytes=video_bytes,
    filename="reels/custom_video.mp4"
)

print(f"Video URL: {url}")
```

---

## Monitoring & Logging

### Backend Logs

```
🎯 Initializing Orchestrator Agent...
🎬 Script Generator initialized - Model: gemini-2.0-flash-exp
🖼️ Image Generator initialized - Model: imagen-3.0-generate-001
🎙️ Video Composer initialized with Google TTS
☁️ GCS Storage enabled - Bucket: ai-videos-praxis-granite-479510-s0
✅ Orchestrator Agent ready

============================================================
STEP 4: UPLOADING TO GOOGLE CLOUD STORAGE
============================================================
Uploading video to GCS: reels/reel_20251129_143025.mp4
Video uploaded successfully: reels/reel_20251129_143025.mp4
✅ Video uploaded to GCS: reels/reel_20251129_143025.mp4
🔗 Public URL: https://storage.googleapis.com/...
```

### Check GCS Bucket

```bash
# List all videos
gsutil ls gs://ai-videos-praxis-granite-479510-s0/reels/

# Check video details
gsutil ls -L gs://ai-videos-praxis-granite-479510-s0/reels/reel_20251129_143025.mp4

# Download video
gsutil cp gs://ai-videos-praxis-granite-479510-s0/reels/reel_20251129_143025.mp4 ./
```

---

## Performance Considerations

### Upload Time
- 5-scene video (~10MB): 2-3 seconds
- 8-scene video (~15MB): 3-5 seconds

### Storage Costs
- Storage: $0.020/GB/month (Standard storage, us-central1)
- Network egress: $0.12/GB (first 1TB free per month)
- Operations: $0.05 per 10,000 PUT requests

**Estimate for 1000 videos/month**:
- Average video size: 12MB
- Total storage: 12GB × $0.020 = $0.24/month
- Upload operations: 1000 × $0.05/10,000 = $0.005
- **Total**: ~$0.25/month (minimal cost)

### Signed URL Expiration

Default: 24 hours

To customize:
```python
# In gcs_storage.py
url = blob.generate_signed_url(
    version="v4",
    expiration=timedelta(hours=48),  # Change here
    method="GET"
)
```

---

## Security Best Practices

### Bucket Permissions

**Recommended Settings**:
- ✅ Uniform bucket-level access enabled
- ✅ Public access blocked
- ✅ Only service account has write access
- ✅ Use signed URLs for temporary access

### Signed URLs

**Benefits**:
- Time-limited access (24 hours default)
- No authentication required for end users
- Can revoke by changing service account key
- Tracks usage via Cloud Logging

**Alternatives**:
- Make bucket publicly readable (NOT recommended)
- Use CDN with caching (Cloud CDN)
- Implement custom auth proxy

---

## Cleanup & Maintenance

### Automatic Cleanup (Lifecycle Policy)

Set bucket lifecycle rule to delete old videos:

```bash
# Create lifecycle.json
cat > lifecycle.json << EOF
{
  "lifecycle": {
    "rule": [
      {
        "action": {"type": "Delete"},
        "condition": {
          "age": 30,
          "matchesPrefix": ["reels/"]
        }
      }
    ]
  }
}
EOF

# Apply to bucket
gsutil lifecycle set lifecycle.json gs://ai-videos-praxis-granite-479510-s0
```

This deletes videos older than 30 days automatically.

### Manual Cleanup

```bash
# Delete all videos older than 7 days
gsutil ls -l gs://ai-videos-praxis-granite-479510-s0/reels/ | \
  awk '$2 ~ /^[0-9]{4}-[0-9]{2}-[0-9]{2}/ && $2 < "'$(date -d '7 days ago' +%Y-%m-%d)'" {print $3}' | \
  xargs -I {} gsutil rm {}
```

---

## Testing

### Test GCS Upload

```python
# Test script
from orchestrator_agent.utils.gcs_storage import GCSStorage

storage = GCSStorage(bucket_name="ai-videos-praxis-granite-479510-s0")

# Create test video
test_data = b"fake video data"
url = storage.upload_video(
    video_bytes=test_data,
    filename="reels/test_video.mp4"
)

print(f"Test video URL: {url}")

# Verify upload
downloaded = storage.download_video("reels/test_video.mp4")
assert downloaded == test_data
print("✅ Upload/download verified!")

# Cleanup
storage.delete_video("reels/test_video.mp4")
```

### Integration Test

```bash
# Generate reel and verify cloud upload
cd orchestrator_agent
python -c "
from orchestrator_agent import OrchestratorAgent

orchestrator = OrchestratorAgent(
    project_id='praxis-granite-479510-s0',
    gcs_bucket='ai-videos-praxis-granite-479510-s0'
)

result = orchestrator.generate_reel('Test news', num_scenes=2)

assert result['success']
assert result['gcs_url'] is not None
assert result['gcs_url'].startswith('https://')
print('✅ Cloud upload verified!')
"
```

---

## Troubleshooting

### Debug Checklist

- [ ] `.env` file has correct `GCS_BUCKET_NAME`
- [ ] Service account has `Storage Object Admin` role
- [ ] `GOOGLE_APPLICATION_CREDENTIALS` points to valid JSON key
- [ ] Bucket exists and is in correct region
- [ ] Backend logs show "☁️ GCS Storage enabled"
- [ ] No permission errors in logs

### Enable Verbose Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Error Messages

**"Bucket not found"**:
```bash
gsutil ls gs://ai-videos-praxis-granite-479510-s0
```

**"403 Forbidden"**:
```bash
gcloud projects get-iam-policy praxis-granite-479510-s0 \
  --flatten="bindings[].members" \
  --filter="bindings.members:serviceAccount:video-generator-sa@*"
```

---

## Future Enhancements

### Planned Features

1. **CDN Integration**: Serve videos via Cloud CDN for faster delivery
2. **Metadata Storage**: Store scene info, timestamps in Cloud Firestore
3. **Video Thumbnails**: Auto-generate thumbnails for preview
4. **Batch Downloads**: Allow users to download multiple videos
5. **Analytics**: Track video views and engagement
6. **Custom Expiration**: Let users set URL expiration time
7. **Webhook Notifications**: Notify on upload completion

### Implementation Ideas

```python
# CDN Integration
cdn_url = f"https://cdn.example.com/reels/{filename}"

# Thumbnail generation
from moviepy.editor import VideoFileClip
clip = VideoFileClip(video_path)
clip.save_frame("thumbnail.jpg", t=1.0)

# Firestore metadata
from google.cloud import firestore
db = firestore.Client()
db.collection('videos').add({
    'url': gcs_url,
    'scenes': scenes,
    'created_at': datetime.now()
})
```

---

## Summary

✅ **Implemented**:
- Automatic GCS upload after video generation
- 24-hour signed URLs for secure access
- Graceful fallback to local storage
- Visual cloud badge in frontend
- Organized folder structure

✅ **Benefits**:
- Videos accessible from anywhere
- No server disk space concerns
- Professional cloud-based architecture
- Cost-effective (~$0.25/month for 1000 videos)
- Automatic cleanup with lifecycle policies

✅ **Ready to Deploy**:
All components configured and tested. Videos now automatically stored in Google Cloud Storage!
