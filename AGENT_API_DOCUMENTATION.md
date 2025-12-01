# Agent API Documentation

Complete input/output specifications for all agents in the video generation orchestrator system.

---

## 1. ScriptGeneratorAgent

**Purpose**: Converts news summaries into structured scene scripts using Gemini AI.

### Initialization

```python
from orchestrator_agent.sub_agents import ScriptGeneratorAgent

agent = ScriptGeneratorAgent(
    project_id="your-gcp-project-id",
    location="us-central1"  # Optional, default: "us-central1"
)
```

**Input Parameters**:
- `project_id` (str, required): Google Cloud Project ID
- `location` (str, optional): GCP region, default "us-central1"

**Environment Requirements**:
- `GOOGLE_APPLICATION_CREDENTIALS` environment variable pointing to service account JSON
- Service account needs `Vertex AI User` role

**Model Used**: `gemini-2.0-flash-exp`

---

### Method: `generate_script()`

Generates structured script from news summary text.

**Input Parameters**:
```python
scenes = agent.generate_script(
    news_summary="Your news text here...",
    num_scenes=5  # Optional, default: 5
)
```

- `news_summary` (str, required): The news article or summary text to convert into scenes
- `num_scenes` (int, optional): Number of scenes to generate, default 5

**Output Format**:
```python
[
    {
        "scene_number": 1,
        "image_prompt": "A detailed visual description for image generation. Example: Modern cityscape at sunset with tall skyscrapers silhouetted against orange sky, busy street with cars, professional news photography style",
        "narration": "The exact text to be spoken in this scene. Example: Breaking news from downtown as city officials announce new infrastructure plans.",
        "duration": 4  # Integer, seconds (typically 3-5)
    },
    {
        "scene_number": 2,
        "image_prompt": "Close-up of construction workers in hard hats examining blueprints, professional lighting, documentary style",
        "narration": "The project will involve major renovations to the city's transportation network.",
        "duration": 5
    },
    # ... more scenes
]
```

**Output Type**: `list[dict]`

**Output Fields**:
- `scene_number` (int): Sequential scene identifier (1-based)
- `image_prompt` (str): Detailed visual description for AI image generation (50-200 characters)
- `narration` (str): Exact text for text-to-speech (typically 10-100 words)
- `duration` (int): Scene duration in seconds (3-5 typical)

**Error Handling**:
- On API failure: Returns fallback script by splitting news_summary into sentences
- On JSON parse error: Returns fallback script
- Never raises exceptions, always returns valid list

**Example Usage**:
```python
agent = ScriptGeneratorAgent(project_id="my-project")

scenes = agent.generate_script(
    news_summary="Tech giant announces revolutionary AI breakthrough. The new system can process millions of data points in seconds.",
    num_scenes=3
)

# Output:
# [
#   {
#     "scene_number": 1,
#     "image_prompt": "Modern tech company headquarters with glass building and logo, futuristic architecture",
#     "narration": "Tech giant announces revolutionary AI breakthrough.",
#     "duration": 3
#   },
#   {
#     "scene_number": 2,
#     "image_prompt": "Abstract visualization of AI neural networks with glowing connections and data streams",
#     "narration": "The new system can process millions of data points in seconds.",
#     "duration": 4
#   }
# ]
```

---

## 2. ImageGeneratorAgent

**Purpose**: Generates 9:16 vertical images using Imagen AI from text prompts.

### Initialization

```python
from orchestrator_agent.sub_agents import ImageGeneratorAgent

agent = ImageGeneratorAgent(
    project_id="your-gcp-project-id",
    location="us-central1"  # Optional, default: "us-central1"
)
```

**Input Parameters**:
- `project_id` (str, required): Google Cloud Project ID
- `location` (str, optional): GCP region, default "us-central1"

**Environment Requirements**:
- `GOOGLE_APPLICATION_CREDENTIALS` environment variable
- Service account needs `Vertex AI User` role

**Model Used**: `imagen-3.0-generate-001`

---

### Method: `generate_image()`

Generates a single 9:16 image from prompt.

**Input Parameters**:
```python
image_bytes = agent.generate_image(
    prompt="Detailed visual description",
    scene_number=1  # For logging purposes
)
```

- `prompt` (str, required): Detailed image description (recommend 20-200 words)
- `scene_number` (int, required): Scene identifier for logging

**Output Format**:
```python
image_bytes  # bytes object containing PNG image data
```

**Output Type**: `bytes`

**Output Details**:
- Format: PNG image
- Resolution: 1080x1920 pixels (9:16 aspect ratio)
- Size: Typically 200KB - 2MB per image
- Color space: RGB

**Fallback Behavior**:
- On API error: Returns placeholder PNG (1080x1920, dark gray with "Scene N - Image Generation Failed" text)
- Placeholder size: ~50-100KB

**Example Usage**:
```python
agent = ImageGeneratorAgent(project_id="my-project")

# Generate single image
img_bytes = agent.generate_image(
    prompt="Modern cityscape at sunset with skyscrapers, orange sky, professional photography",
    scene_number=1
)

# Save to file
with open("scene_1.png", "wb") as f:
    f.write(img_bytes)

# Or use in memory
from PIL import Image
import io
img = Image.open(io.BytesIO(img_bytes))
print(f"Image size: {img.size}")  # Output: (1080, 1920)
```

---

### Method: `generate_images_batch()`

Generates multiple images from scene scripts (batch processing).

**Input Parameters**:
```python
results = agent.generate_images_batch(
    scene_scripts=[
        {
            "scene_number": 1,
            "image_prompt": "Detailed visual description",
            "narration": "Text to be spoken",
            "duration": 4
        },
        # ... more scenes
    ]
)
```

- `scene_scripts` (list[dict], required): List of scene dictionaries from ScriptGeneratorAgent

**Required Fields in scene_scripts**:
- `scene_number` (int): Scene identifier
- `image_prompt` (str): Visual description for image generation
- `narration` (str): Text for TTS (passed through to output)
- `duration` (int): Scene duration in seconds (passed through to output)

**Output Format**:
```python
[
    {
        "scene_number": 1,
        "image_bytes": b'\x89PNG\r\n...',  # PNG image bytes
        "narration": "Text to be spoken for this scene",
        "duration": 4
    },
    {
        "scene_number": 2,
        "image_bytes": b'\x89PNG\r\n...',
        "narration": "More narration text",
        "duration": 5
    },
    # ... more scenes
]
```

**Output Type**: `list[dict]`

**Output Fields**:
- `scene_number` (int): Scene identifier (passed through)
- `image_bytes` (bytes): PNG image data (1080x1920)
- `narration` (str): TTS text (passed through)
- `duration` (int): Scene duration (passed through)

**Example Usage**:
```python
agent = ImageGeneratorAgent(project_id="my-project")

scenes = [
    {
        "scene_number": 1,
        "image_prompt": "Sunset cityscape with skyscrapers",
        "narration": "Breaking news from downtown",
        "duration": 4
    },
    {
        "scene_number": 2,
        "image_prompt": "Construction workers with blueprints",
        "narration": "Major infrastructure project announced",
        "duration": 5
    }
]

results = agent.generate_images_batch(scenes)

# Save all images
for result in results:
    filename = f"scene_{result['scene_number']}.png"
    with open(filename, "wb") as f:
        f.write(result['image_bytes'])
```

---

## 3. VideoComposerAgent

**Purpose**: Composes video reels with synced images and TTS audio using MoviePy.

### Initialization

```python
from orchestrator_agent.sub_agents import VideoComposerAgent

agent = VideoComposerAgent(
    project_id="your-gcp-project-id"
)
```

**Input Parameters**:
- `project_id` (str, required): Google Cloud Project ID for TTS API

**Environment Requirements**:
- `GOOGLE_APPLICATION_CREDENTIALS` environment variable
- Service account needs `Cloud Text-to-Speech User` role
- FFmpeg installed on system PATH

**Dependencies**:
- google-cloud-texttospeech
- moviepy
- PIL (Pillow)
- numpy

---

### Method: `generate_audio()`

Generates audio from text using Google Cloud TTS.

**Input Parameters**:
```python
audio_bytes = agent.generate_audio(
    text="The text to convert to speech",
    scene_number=1  # For logging
)
```

- `text` (str, required): Text to convert to speech (recommend 10-200 words)
- `scene_number` (int, required): Scene identifier for logging

**Output Format**:
```python
audio_bytes  # bytes object containing MP3 audio data
```

**Output Type**: `bytes`

**Output Details**:
- Format: MP3 audio
- Voice: en-US-Neural2-J (professional male voice)
- Sample rate: 24000 Hz (Google TTS default)
- Speaking rate: 1.0 (normal speed)
- Pitch: 0.0 (neutral)
- Typical size: 20-100KB per scene

**TTS Configuration**:
- Language: en-US
- Voice name: en-US-Neural2-J
- Gender: Male
- Quality: Neural2 (high quality)

**Example Usage**:
```python
agent = VideoComposerAgent(project_id="my-project")

audio = agent.generate_audio(
    text="Breaking news from downtown as officials announce new plans.",
    scene_number=1
)

# Save audio
with open("narration_1.mp3", "wb") as f:
    f.write(audio)
```

---

### Method: `compose_video()`

Composes final video with synced images and audio.

**Input Parameters**:
```python
video_path = agent.compose_video(
    scenes=[
        {
            "scene_number": 1,
            "image_bytes": b'\x89PNG\r\n...',
            "narration": "Text to speak",
            "duration": 4
        },
        # ... more scenes
    ],
    output_path="/path/to/output.mp4"  # Optional
)
```

- `scenes` (list[dict], required): List of scene dictionaries (output from ImageGeneratorAgent.generate_images_batch())
- `output_path` (str, optional): Custom output path. If None, generates temp file path

**Required Fields in scenes**:
- `scene_number` (int): Scene identifier for logging
- `image_bytes` (bytes): PNG/JPEG image data (should be 1080x1920)
- `narration` (str): Text to convert to speech
- `duration` (int): Minimum scene duration (actual duration matches audio length if longer)

**Output Format**:
```python
"/full/path/to/generated/video.mp4"  # String
```

**Output Type**: `str` (file path)

**Video Specifications**:
- Container: MP4
- Video codec: H.264 (libx264)
- Audio codec: AAC
- Frame rate: 24 fps
- Resolution: 1080x1920 (9:16 vertical)
- Duration: Sum of all audio clip durations (auto-calculated)

**Processing Details**:
1. Generates TTS audio for each scene's narration
2. Creates image clips with duration matching audio length
3. Concatenates all image clips sequentially
4. Composites all audio clips with proper timing
5. Writes final MP4 with H.264/AAC encoding

**Example Usage**:
```python
agent = VideoComposerAgent(project_id="my-project")

scenes = [
    {
        "scene_number": 1,
        "image_bytes": open("scene1.png", "rb").read(),
        "narration": "Breaking news from downtown as officials announce new infrastructure plans.",
        "duration": 4
    },
    {
        "scene_number": 2,
        "image_bytes": open("scene2.png", "rb").read(),
        "narration": "The project will involve major renovations to the city's transportation network.",
        "duration": 5
    }
]

video_path = agent.compose_video(
    scenes=scenes,
    output_path="./output/news_reel.mp4"
)

print(f"Video created: {video_path}")
# Output: Video created: ./output/news_reel.mp4
```

---

## 4. OrchestratorAgent

**Purpose**: Main orchestrator that coordinates all three sub-agents to generate complete video reels.

### Initialization

```python
from orchestrator_agent import OrchestratorAgent

orchestrator = OrchestratorAgent(
    project_id="your-gcp-project-id",
    location="us-central1"  # Optional, default: "us-central1"
)
```

**Input Parameters**:
- `project_id` (str, required): Google Cloud Project ID
- `location` (str, optional): GCP region, default "us-central1"

**Environment Requirements**:
- `GOOGLE_APPLICATION_CREDENTIALS` environment variable
- Service account needs:
  - `Vertex AI User` role (for Gemini and Imagen)
  - `Cloud Text-to-Speech User` role
  - `Storage Object Admin` role (if using GCS upload)
- FFmpeg installed on system PATH

**Sub-agents Initialized**:
- ScriptGeneratorAgent (Gemini 2.0 Flash)
- ImageGeneratorAgent (Imagen 3.0)
- VideoComposerAgent (Google TTS + MoviePy)

---

### Method: `generate_reel()`

End-to-end video reel generation from news summary.

**Input Parameters**:
```python
result = orchestrator.generate_reel(
    news_summary="Your news article or summary text here...",
    num_scenes=5,  # Optional, default: 5
    output_path="/path/to/output.mp4"  # Optional
)
```

- `news_summary` (str, required): News article or summary text (recommend 50-500 words)
- `num_scenes` (int, optional): Number of scenes to generate, default 5 (recommend 3-7)
- `output_path` (str, optional): Custom output path. If None, generates temp file

**Output Format (Success)**:
```python
{
    "success": True,
    "video_path": "/full/path/to/video.mp4",
    "scenes": [
        {
            "scene_number": 1,
            "image_prompt": "Detailed visual description",
            "narration": "Text that was spoken",
            "duration": 4
        },
        # ... more scenes
    ],
    "num_scenes": 5
}
```

**Output Format (Failure)**:
```python
{
    "success": False,
    "error": "Error message describing what went wrong",
    "error_type": "ExceptionClassName"
}
```

**Output Type**: `dict`

**Success Output Fields**:
- `success` (bool): True
- `video_path` (str): Full path to generated MP4 file
- `scenes` (list[dict]): Original scene scripts from ScriptGeneratorAgent
- `num_scenes` (int): Number of scenes generated

**Failure Output Fields**:
- `success` (bool): False
- `error` (str): Human-readable error message
- `error_type` (str): Python exception class name

**Processing Pipeline**:
1. **Script Generation**: Uses Gemini to create scene-by-scene script
2. **Image Generation**: Uses Imagen to create 9:16 images for each scene
3. **Video Composition**: Uses TTS + MoviePy to create synced video
4. Returns video path and metadata

**Example Usage**:
```python
orchestrator = OrchestratorAgent(
    project_id="my-project",
    location="us-central1"
)

result = orchestrator.generate_reel(
    news_summary="""
    Tech giant announces revolutionary AI breakthrough. 
    The new system can process millions of data points in seconds, 
    marking a significant advancement in machine learning technology. 
    Industry experts predict widespread adoption within the next year.
    """,
    num_scenes=4,
    output_path="./videos/ai_breakthrough.mp4"
)

if result['success']:
    print(f"✅ Video created: {result['video_path']}")
    print(f"📊 Scenes: {result['num_scenes']}")
    for scene in result['scenes']:
        print(f"  Scene {scene['scene_number']}: {scene['narration'][:50]}...")
else:
    print(f"❌ Error: {result['error']}")
```

**Typical Execution Time**:
- 3 scenes: 30-60 seconds
- 5 scenes: 60-120 seconds
- 7 scenes: 120-180 seconds

*(Time varies based on API response times and video rendering)*

---

## Complete Workflow Example

```python
# Option 1: Use OrchestratorAgent (Recommended - Easiest)
from orchestrator_agent import OrchestratorAgent

orchestrator = OrchestratorAgent(project_id="my-project")
result = orchestrator.generate_reel(
    news_summary="Your news text...",
    num_scenes=5
)

if result['success']:
    video_path = result['video_path']
    # Upload to storage, serve to users, etc.


# Option 2: Use Individual Agents (For Custom Workflows)
from orchestrator_agent.sub_agents import (
    ScriptGeneratorAgent,
    ImageGeneratorAgent,
    VideoComposerAgent
)

# Initialize agents
script_gen = ScriptGeneratorAgent(project_id="my-project")
image_gen = ImageGeneratorAgent(project_id="my-project")
video_comp = VideoComposerAgent(project_id="my-project")

# Step 1: Generate script
scenes = script_gen.generate_script(
    news_summary="Your news text...",
    num_scenes=5
)

# Optional: Modify scenes, filter, reorder, etc.
scenes = [s for s in scenes if len(s['narration']) > 20]  # Filter short scenes

# Step 2: Generate images
scene_data = image_gen.generate_images_batch(scenes)

# Optional: Replace specific images with custom ones
scene_data[0]['image_bytes'] = open("custom_intro.png", "rb").read()

# Step 3: Compose video
video_path = video_comp.compose_video(
    scenes=scene_data,
    output_path="./final_video.mp4"
)

print(f"Video ready: {video_path}")
```

---

## Integration with Different Workflows

### Use Case 1: Custom Script Editing
```python
# Generate script with AI, then manually edit
script_gen = ScriptGeneratorAgent(project_id="my-project")
scenes = script_gen.generate_script("News text...", num_scenes=5)

# Edit narration
scenes[0]['narration'] = "Custom intro text"
scenes[-1]['narration'] = "Custom outro text"

# Edit image prompts
scenes[0]['image_prompt'] = "Professional news studio with anchor desk"

# Continue with image generation
image_gen = ImageGeneratorAgent(project_id="my-project")
scene_data = image_gen.generate_images_batch(scenes)
```

### Use Case 2: Pre-generated Images
```python
# Skip image generation, use your own images
scenes = [
    {
        "scene_number": 1,
        "image_bytes": open("my_image_1.png", "rb").read(),
        "narration": "Custom narration for scene 1",
        "duration": 4
    },
    {
        "scene_number": 2,
        "image_bytes": open("my_image_2.png", "rb").read(),
        "narration": "Custom narration for scene 2",
        "duration": 5
    }
]

# Just compose video
video_comp = VideoComposerAgent(project_id="my-project")
video_path = video_comp.compose_video(scenes)
```

### Use Case 3: Custom Audio
```python
# Generate images only, use external TTS or pre-recorded audio
script_gen = ScriptGeneratorAgent(project_id="my-project")
image_gen = ImageGeneratorAgent(project_id="my-project")

scenes = script_gen.generate_script("News...", num_scenes=3)
scene_data = image_gen.generate_images_batch(scenes)

# Save images for external video editing software
for scene in scene_data:
    filename = f"scene_{scene['scene_number']}.png"
    with open(filename, "wb") as f:
        f.write(scene['image_bytes'])
```

### Use Case 4: Parallel Processing
```python
import concurrent.futures

script_gen = ScriptGeneratorAgent(project_id="my-project")
image_gen = ImageGeneratorAgent(project_id="my-project")

scenes = script_gen.generate_script("News...", num_scenes=10)

# Generate images in parallel
def generate_image_for_scene(scene):
    img_bytes = image_gen.generate_image(
        scene['image_prompt'],
        scene['scene_number']
    )
    return {
        'scene_number': scene['scene_number'],
        'image_bytes': img_bytes,
        'narration': scene['narration'],
        'duration': scene['duration']
    }

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    scene_data = list(executor.map(generate_image_for_scene, scenes))

# Sort by scene number
scene_data.sort(key=lambda x: x['scene_number'])

# Compose video
video_comp = VideoComposerAgent(project_id="my-project")
video_path = video_comp.compose_video(scene_data)
```

---

## Error Handling Best Practices

```python
from orchestrator_agent import OrchestratorAgent
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

orchestrator = OrchestratorAgent(project_id="my-project")

try:
    result = orchestrator.generate_reel(
        news_summary="Your news...",
        num_scenes=5
    )
    
    if result['success']:
        video_path = result['video_path']
        # Success handling
        print(f"✅ Video: {video_path}")
    else:
        # API-level failure
        print(f"❌ Error: {result['error']}")
        print(f"Error type: {result['error_type']}")
        
        # Implement retry logic, fallback, or user notification
        
except Exception as e:
    # System-level failure (rare)
    print(f"💥 Critical error: {e}")
    # Log to monitoring system, alert developers
```

---

## Performance Considerations

**Execution Times**:
- Script generation: 2-5 seconds
- Image generation: 3-8 seconds per image
- Audio generation: 1-2 seconds per scene
- Video composition: 5-15 seconds

**Total for 5 scenes**: ~60-120 seconds

**Optimization Tips**:
1. Use smaller `num_scenes` for faster generation (3-5 recommended)
2. Parallelize image generation for 10+ scenes
3. Pre-generate scripts and cache them
4. Use async processing for production systems

**Resource Usage**:
- Memory: ~500MB-1GB during video composition
- Disk: ~5-20MB per scene (temporary files auto-cleaned)
- Network: ~2-5MB upload/download per scene

---

## Environment Setup Checklist

```bash
# 1. Install dependencies
pip install google-cloud-aiplatform google-cloud-texttospeech moviepy pillow

# 2. Install FFmpeg
# Windows: choco install ffmpeg
# Mac: brew install ffmpeg
# Linux: apt-get install ffmpeg

# 3. Set up Google Cloud credentials
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"

# 4. Enable required APIs in GCP Console
# - Vertex AI API
# - Cloud Text-to-Speech API
# - Cloud Storage API (if using GCS upload)

# 5. Grant service account roles
# - Vertex AI User
# - Cloud Text-to-Speech User
# - Storage Object Admin (if using GCS)
```

---

## Common Issues & Solutions

**Issue**: "OAuth invalid_scope" error
**Solution**: Use `vertexai` library, not `google-genai`. Ensure proper initialization.

**Issue**: Placeholder images generated instead of real ones
**Solution**: Check service account has `Vertex AI User` role. Verify `GOOGLE_APPLICATION_CREDENTIALS` is set.

**Issue**: "FFmpeg not found" error
**Solution**: Install FFmpeg and ensure it's in system PATH.

**Issue**: Silent audio in video
**Solution**: Check TTS client initialization. Verify `Cloud Text-to-Speech User` role.

**Issue**: Video file too large
**Solution**: Reduce `num_scenes` or implement video compression post-processing.

---

## API Rate Limits

**Gemini (Script Generation)**:
- Quota: 600 requests per minute
- Throttling: Automatic retry with exponential backoff

**Imagen (Image Generation)**:
- Quota: 600 requests per minute
- Parallel limit: Recommend max 5 concurrent requests

**Google TTS**:
- Quota: 100 requests per second
- Characters: 4M per month (standard tier)

**Recommendations**:
- Implement exponential backoff for 429 errors
- Cache generated scripts when possible
- Monitor quota usage in GCP Console
