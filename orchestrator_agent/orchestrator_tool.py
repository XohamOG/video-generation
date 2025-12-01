"""
Orchestrator Agent - Main orchestration logic
"""

import logging
import os
from datetime import datetime
from .sub_agents import ScriptGeneratorAgent, ImageGeneratorAgent, VideoComposerAgent
from .utils.gcs_storage import GCSStorage

logger = logging.getLogger(__name__)

class OrchestratorAgent:
    """Main orchestrator that coordinates all sub-agents"""
    
    def __init__(self, project_id: str, location: str = "us-central1", gcs_bucket: str = None):
        """
        Initialize the Orchestrator Agent
        
        Args:
            project_id: Google Cloud project ID
            location: Google Cloud region
            gcs_bucket: Google Cloud Storage bucket name (optional, for video storage)
        """
        self.project_id = project_id
        self.location = location
        self.gcs_bucket = gcs_bucket
        
        # Initialize all sub-agents
        logger.info("🎯 Initializing Orchestrator Agent...")
        
        self.script_generator = ScriptGeneratorAgent(project_id, location)
        self.image_generator = ImageGeneratorAgent(project_id, location)
        self.video_composer = VideoComposerAgent(project_id)
        
        # Initialize GCS storage if bucket provided
        self.gcs_storage = None
        if gcs_bucket:
            try:
                self.gcs_storage = GCSStorage(gcs_bucket)
                logger.info(f"☁️ GCS Storage enabled - Bucket: {gcs_bucket}")
            except Exception as e:
                logger.warning(f"⚠️ GCS Storage initialization failed: {e}")
                logger.warning("Videos will only be saved locally")
        
        logger.info("✅ Orchestrator Agent ready")
    
    def generate_reel(self, news_summary: str, num_scenes: int = 5, output_path: str = None) -> dict:
        """
        Generate a complete news reel from a summary
        
        Args:
            news_summary: The news summary text
            num_scenes: Number of scenes to generate (default: 5)
            output_path: Optional output path for video
            
        Returns:
            Dictionary with 'success', 'video_path', 'scenes', and 'error' keys
        """
        logger.info("=" * 60)
        logger.info("🚀 STARTING NEWS REEL GENERATION")
        logger.info("=" * 60)
        logger.info(f"📰 News Summary: {news_summary[:100]}...")
        logger.info(f"🎬 Target Scenes: {num_scenes}")
        
        try:
            # Step 1: Generate script with Gemini
            logger.info("\n" + "=" * 60)
            logger.info("STEP 1: SCRIPT GENERATION")
            logger.info("=" * 60)
            
            scenes = self.script_generator.generate_script(news_summary, num_scenes)
            
            if not scenes:
                raise Exception("Script generation failed - no scenes generated")
            
            logger.info(f"✅ Script generated with {len(scenes)} scenes")
            
            # Step 2: Generate images with Imagen
            logger.info("\n" + "=" * 60)
            logger.info("STEP 2: IMAGE GENERATION")
            logger.info("=" * 60)
            
            scene_data = self.image_generator.generate_images_batch(scenes)
            
            if not scene_data:
                raise Exception("Image generation failed - no images generated")
            
            logger.info(f"✅ Generated {len(scene_data)} images")
            
            # Step 3: Compose video with TTS audio
            logger.info("\n" + "=" * 60)
            logger.info("STEP 3: VIDEO COMPOSITION")
            logger.info("=" * 60)
            
            video_path = self.video_composer.compose_video(scene_data, output_path)
            
            # Step 4: Upload to Google Cloud Storage (if enabled)
            gcs_url = None
            if self.gcs_storage:
                logger.info("\n" + "=" * 60)
                logger.info("STEP 4: UPLOADING TO GOOGLE CLOUD STORAGE")
                logger.info("=" * 60)
                
                try:
                    # Read video file
                    with open(video_path, 'rb') as f:
                        video_bytes = f.read()
                    
                    # Generate unique filename
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    gcs_filename = f"reels/reel_{timestamp}.mp4"
                    
                    # Upload to GCS
                    gcs_url = self.gcs_storage.upload_video(
                        video_bytes=video_bytes,
                        filename=gcs_filename,
                        content_type='video/mp4'
                    )
                    
                    logger.info(f"✅ Video uploaded to GCS: {gcs_filename}")
                    logger.info(f"🔗 Public URL: {gcs_url}")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to upload to GCS: {e}")
                    logger.warning("⚠️ Continuing with local video file only")
            
            logger.info("\n" + "=" * 60)
            logger.info("🎉 NEWS REEL GENERATION COMPLETE")
            logger.info("=" * 60)
            logger.info(f"📹 Local Path: {video_path}")
            if gcs_url:
                logger.info(f"☁️ Cloud URL: {gcs_url}")
            logger.info(f"🎬 Total Scenes: {len(scenes)}")
            logger.info("=" * 60 + "\n")
            
            return {
                'success': True,
                'video_path': video_path,
                'gcs_url': gcs_url,
                'scenes': scenes,
                'num_scenes': len(scenes)
            }
            
        except Exception as e:
            logger.error("\n" + "=" * 60)
            logger.error("❌ NEWS REEL GENERATION FAILED")
            logger.error("=" * 60)
            logger.error(f"Error: {type(e).__name__}: {e}")
            logger.error("=" * 60 + "\n")
            
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
