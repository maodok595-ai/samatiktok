from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request, Depends
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Optional
import asyncio
from datetime import datetime
from models import VideoRequest, VideoProcessingOptions, CropType, TextPosition, FilterType
from video_processor import VideoProcessor
from utils import cleanup_old_files, validate_url
from database import get_db, create_tables, VideoProcessingRecord, UserStats, get_database_info
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        # Initialiser la base de données
        create_tables()
        logger.info("Database tables created successfully")
        
        # Nettoyage des anciens fichiers
        cleanup_old_files("temp", max_age_hours=24)
        cleanup_old_files("output", max_age_hours=72)
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
    
    yield
    
    # Shutdown
    try:
        cleanup_old_files("temp", max_age_hours=0)
        logger.info("Application shutdown cleanup completed")
    except Exception as e:
        logger.error(f"Shutdown cleanup failed: {str(e)}")

app = FastAPI(
    title="TikTok Video Generator",
    description="Generate optimized TikTok videos from video URLs",
    version="1.0.0",
    lifespan=lifespan
)

# Create necessary directories
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("temp", exist_ok=True)
os.makedirs("output", exist_ok=True)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize video processor
video_processor = VideoProcessor()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/process-video")
async def process_video(
    request: Request,
    url: str = Form(...),
    max_duration: int = Form(60),
    crop_type: str = Form("auto"),
    add_text: Optional[str] = Form(None),
    text_position: str = Form("bottom"),
    filter_type: str = Form("none"),
    brightness: float = Form(1.0),
    contrast: float = Form(1.0),
    saturation: float = Form(1.0),
    db: Session = Depends(get_db)
):
    """Process a video from URL with enhancement options"""
    task_id = str(uuid.uuid4())
    
    # Créer l'enregistrement en base de données
    db_record = VideoProcessingRecord(
        task_id=task_id,
        source_url=url,
        status="pending",
        max_duration=max_duration,
        crop_type=crop_type,
        filter_type=filter_type,
        brightness=brightness,
        contrast=contrast,
        saturation=saturation,
        add_text=add_text,
        text_position=text_position
    )
    db.add(db_record)
    db.commit()
    
    try:
        # Validate URL
        if not validate_url(url):
            db_record.status = "failed"
            db_record.error_message = "Invalid URL provided"
            db.commit()
            raise HTTPException(status_code=400, detail="Invalid URL provided")
        
        # Create processing options
        options = VideoProcessingOptions(
            max_duration=max_duration,
            crop_type=CropType(crop_type),
            add_text=add_text,
            text_position=TextPosition(text_position),
            filter_type=FilterType(filter_type),
            brightness=brightness,
            contrast=contrast,
            saturation=saturation
        )
        
        # Mettre à jour le statut
        db_record.status = "processing"
        db_record.started_at = datetime.utcnow()
        db.commit()
        
        # Process video asynchronously
        output_path = await video_processor.process_video_from_url(url, options, task_id)
        
        if not output_path or not os.path.exists(output_path):
            db_record.status = "failed"
            db_record.error_message = "Failed to process video"
            db.commit()
            raise HTTPException(status_code=500, detail="Failed to process video")
        
        # Mettre à jour avec succès
        db_record.status = "completed"
        db_record.completed_at = datetime.utcnow()
        db_record.output_file_path = output_path
        if os.path.exists(output_path):
            db_record.output_file_size = os.path.getsize(output_path)
        db.commit()
        
        # Mettre à jour les statistiques utilisateur
        client_ip = request.client.host if request.client and request.client.host else "unknown"
        user_stat = db.query(UserStats).filter(UserStats.ip_address == client_ip).first()
        if user_stat:
            user_stat.videos_processed = user_stat.videos_processed + 1
            user_stat.last_activity = datetime.utcnow()
        else:
            user_stat = UserStats(ip_address=client_ip, videos_processed=1)
            db.add(user_stat)
        db.commit()
        
        return JSONResponse({
            "success": True,
            "task_id": task_id,
            "download_url": f"/api/download/{task_id}",
            "message": "Video processed successfully"
        })
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error processing video: {error_msg}")
        
        # Mettre à jour l'erreur en base
        db_record.status = "failed"
        db_record.error_message = error_msg
        db.commit()
        
        # Provide user-friendly error messages
        if "Sign in to confirm" in error_msg or "bot" in error_msg:
            user_msg = "Cette vidéo YouTube ne peut pas être téléchargée (restrictions). Essayez avec une autre URL ou une vidéo d'une autre plateforme."
        elif "Failed to download" in error_msg:
            user_msg = "Impossible de télécharger cette vidéo. Vérifiez que l'URL est correcte et que la vidéo est publique."
        elif "Invalid URL" in error_msg:
            user_msg = "URL invalide. Veuillez vérifier l'adresse de la vidéo."
        else:
            user_msg = f"Erreur de traitement: {error_msg}"
            
        raise HTTPException(status_code=500, detail=user_msg)

@app.get("/api/download/{task_id}")
async def download_video(task_id: str):
    """Download the processed video"""
    try:
        output_path = os.path.join("output", f"{task_id}.mp4")
        
        if not os.path.exists(output_path):
            raise HTTPException(status_code=404, detail="Video not found")
        
        return FileResponse(
            output_path,
            media_type="video/mp4",
            filename=f"tiktok_video_{task_id}.mp4",
            headers={"Content-Disposition": f"attachment; filename=tiktok_video_{task_id}.mp4"}
        )
        
    except Exception as e:
        logger.error(f"Error downloading video: {str(e)}")
        raise HTTPException(status_code=500, detail="Download failed")

@app.get("/api/status/{task_id}")
async def get_processing_status(task_id: str):
    """Get the status of video processing"""
    try:
        output_path = os.path.join("output", f"{task_id}.mp4")
        
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            return JSONResponse({
                "status": "completed",
                "file_size": file_size,
                "download_url": f"/api/download/{task_id}"
            })
        else:
            return JSONResponse({
                "status": "processing",
                "message": "Video is still being processed"
            })
            
    except Exception as e:
        logger.error(f"Error checking status: {str(e)}")
        return JSONResponse({
            "status": "error",
            "message": "Failed to check processing status"
        })

@app.delete("/api/cleanup/{task_id}")
async def cleanup_video(task_id: str):
    """Clean up processed video files"""
    try:
        output_path = os.path.join("output", f"{task_id}.mp4")
        
        if os.path.exists(output_path):
            os.remove(output_path)
            return JSONResponse({"success": True, "message": "File cleaned up successfully"})
        else:
            return JSONResponse({"success": False, "message": "File not found"})
            
    except Exception as e:
        logger.error(f"Error cleaning up: {str(e)}")
        raise HTTPException(status_code=500, detail="Cleanup failed")

@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get application statistics"""
    try:
        total_videos = db.query(VideoProcessingRecord).count()
        completed_videos = db.query(VideoProcessingRecord).filter(VideoProcessingRecord.status == "completed").count()
        failed_videos = db.query(VideoProcessingRecord).filter(VideoProcessingRecord.status == "failed").count()
        total_users = db.query(UserStats).count()
        
        return JSONResponse({
            "total_videos_processed": total_videos,
            "successful_videos": completed_videos,
            "failed_videos": failed_videos,
            "total_users": total_users,
            "success_rate": (completed_videos / total_videos * 100) if total_videos > 0 else 0
        })
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")

@app.get("/api/database-info")
async def database_info():
    """Get database connection information"""
    try:
        info = get_database_info()
        return JSONResponse(info)
    except Exception as e:
        logger.error(f"Error getting database info: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get database info")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
