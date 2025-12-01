"""
Flask API Server for News Reel Generation
Orchestrates AI agents to create video reels from news summaries
"""

import os
import logging
import uuid
from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pathlib import Path
import sys

# Add orchestrator_agent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator_agent import OrchestratorAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Configuration
GCP_PROJECT_ID = os.getenv('GCP_PROJECT_ID')
GCS_BUCKET_NAME = os.getenv('GCS_BUCKET_NAME')
LOCATION = os.getenv('LOCATION', 'us-central1')

# Initialize orchestrator with GCS storage
orchestrator = OrchestratorAgent(
    project_id=GCP_PROJECT_ID,
    location=LOCATION,
    gcs_bucket=GCS_BUCKET_NAME  # Enable cloud storage
)

# Job tracking (in-memory for simplicity)
jobs = {}

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'news-reel-generator',
        'timestamp': datetime.now(timezone.utc).isoformat()
    })

@app.route('/api/generate_reel', methods=['POST'])
def generate_reel():
    """
    Generate a news reel from a summary
    
    Request body:
    {
        "news_summary": "Your news text...",
        "num_scenes": 5  // optional, default 5
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'news_summary' not in data:
            return jsonify({'error': 'Missing news_summary in request body'}), 400
        
        news_summary = data['news_summary']
        num_scenes = data.get('num_scenes', 5)
        
        # Validate inputs
        if not isinstance(news_summary, str) or len(news_summary.strip()) == 0:
            return jsonify({'error': 'news_summary must be a non-empty string'}), 400
        
        if not isinstance(num_scenes, int) or num_scenes < 1 or num_scenes > 10:
            return jsonify({'error': 'num_scenes must be an integer between 1 and 10'}), 400
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Initialize job status
        jobs[job_id] = {
            'job_id': job_id,
            'status': 'processing',
            'progress': 0,
            'current_step': 'Initializing...',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'news_summary': news_summary[:100] + '...' if len(news_summary) > 100 else news_summary,
            'num_scenes': num_scenes
        }
        
        logger.info(f"🎬 Starting reel generation job {job_id}")
        logger.info(f"📰 Summary: {news_summary[:100]}...")
        logger.info(f"🎞️ Scenes: {num_scenes}")
        
        # Start generation in background (for now, synchronous - we'll make it async later)
        import threading
        thread = threading.Thread(
            target=process_reel_generation,
            args=(job_id, news_summary, num_scenes)
        )
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'status': 'processing',
            'message': 'Reel generation started'
        }), 202
        
    except Exception as e:
        logger.error(f"❌ Error in generate_reel endpoint: {e}")
        return jsonify({'error': str(e)}), 500

def process_reel_generation(job_id: str, news_summary: str, num_scenes: int):
    """Background process for reel generation"""
    try:
        # Update job status - Script Generation
        jobs[job_id].update({
            'status': 'processing',
            'progress': 10,
            'current_step': 'Generating script with Gemini...'
        })
        
        # Generate reel using orchestrator
        result = orchestrator.generate_reel(
            news_summary=news_summary,
            num_scenes=num_scenes
        )
        
        if not result.get('success'):
            jobs[job_id].update({
                'status': 'failed',
                'progress': 0,
                'error': result.get('error', 'Unknown error'),
                'current_step': 'Failed'
            })
            return
        
        # Update progress - Video Generated
        jobs[job_id].update({
            'progress': 90,
            'current_step': 'Video generation complete!'
        })
        
        # Get video URL (either GCS or local)
        video_url = result.get('gcs_url') or result['video_path']
        
        # Update job status - Complete
        jobs[job_id].update({
            'status': 'completed',
            'progress': 100,
            'current_step': 'Completed',
            'video_url': video_url,
            'video_path': result['video_path'],
            'scenes': result['scenes'],
            'completed_at': datetime.now(timezone.utc).isoformat()
        })
        
        logger.info(f"✅ Job {job_id} completed successfully")
        logger.info(f"📹 Video URL: {video_url}")
        
    except Exception as e:
        logger.error(f"❌ Error processing job {job_id}: {e}")
        jobs[job_id].update({
            'status': 'failed',
            'progress': 0,
            'error': str(e),
            'current_step': 'Failed'
        })

@app.route('/api/job_status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get the status of a generation job"""
    job = jobs.get(job_id)
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(job)

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all jobs"""
    return jsonify({
        'jobs': list(jobs.values()),
        'total': len(jobs)
    })

if __name__ == '__main__':
    logger.info("🚀 Starting News Reel Generator API...")
    logger.info(f"📦 Project ID: {GCP_PROJECT_ID}")
    logger.info(f"🪣 GCS Bucket: {GCS_BUCKET_NAME}")
    logger.info(f"🌍 Location: {LOCATION}")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
