import os
import time
import re
from urllib.parse import urlparse
from typing import List
import logging

logger = logging.getLogger(__name__)

def validate_url(url: str) -> bool:
    """Validate if the provided URL is valid"""
    try:
        if not url or len(url.strip()) == 0:
            return False
            
        url = url.strip()
        
        # Basic URL validation
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False
        
        # Check for supported schemes
        if parsed.scheme not in ['http', 'https']:
            return False
        
        # Check for common video platforms (can be extended)
        supported_domains = [
            'youtube.com', 'youtu.be', 'vimeo.com', 'dailymotion.com',
            'facebook.com', 'instagram.com', 'twitter.com', 'tiktok.com',
            'twitch.tv', 'streamable.com', 'reddit.com'
        ]
        
        domain = parsed.netloc.lower()
        # Remove 'www.' prefix for comparison
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # Check if domain is supported or if it's a direct video file
        is_supported_domain = any(supported in domain for supported in supported_domains)
        is_direct_video = url.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.webm', '.m4v'))
        
        return is_supported_domain or is_direct_video
        
    except Exception as e:
        logger.error(f"URL validation error: {str(e)}")
        return False

def cleanup_old_files(directory: str, max_age_hours: int = 24) -> int:
    """Clean up old files in the specified directory"""
    try:
        if not os.path.exists(directory):
            return 0
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        cleaned_count = 0
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            
            try:
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getctime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        cleaned_count += 1
                        logger.info(f"Cleaned up old file: {file_path}")
                        
            except Exception as e:
                logger.error(f"Error cleaning file {file_path}: {str(e)}")
                continue
        
        logger.info(f"Cleaned up {cleaned_count} old files from {directory}")
        return cleaned_count
        
    except Exception as e:
        logger.error(f"Error during cleanup of {directory}: {str(e)}")
        return 0

def get_file_size_mb(file_path: str) -> float:
    """Get file size in megabytes"""
    try:
        if os.path.exists(file_path):
            size_bytes = os.path.getsize(file_path)
            return size_bytes / (1024 * 1024)
        return 0.0
    except Exception:
        return 0.0

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage"""
    # Remove or replace unsafe characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')
    # Limit length
    if len(sanitized) > 100:
        sanitized = sanitized[:100]
    
    return sanitized or "video"

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = int(seconds % 60)
        return f"{minutes}m {remaining_seconds}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

def validate_video_file(file_path: str) -> bool:
    """Validate if file is a valid video file"""
    try:
        if not os.path.exists(file_path):
            return False
        
        # Check file extension
        valid_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.m4v', '.flv']
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension not in valid_extensions:
            return False
        
        # Check file size (should be > 0)
        if os.path.getsize(file_path) == 0:
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Video file validation error: {str(e)}")
        return False

def get_tiktok_optimal_settings() -> dict:
    """Get optimal video settings for TikTok"""
    return {
        'width': 720,
        'height': 1280,
        'fps': 30,
        'bitrate': '2M',
        'audio_bitrate': '128k',
        'format': 'mp4',
        'codec': 'libx264',
        'audio_codec': 'aac'
    }
