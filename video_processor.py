import os
import subprocess
import tempfile
import yt_dlp
import asyncio
from pathlib import Path
import logging
from typing import Optional, Dict, Any
from models import VideoProcessingOptions
import json
import re

logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self):
        self.temp_dir = "temp"
        self.output_dir = "output"
        os.makedirs(self.temp_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
    
    async def process_video_from_url(self, url: str, options: VideoProcessingOptions, task_id: str) -> Optional[str]:
        """Process video from URL with given options"""
        temp_input = None
        temp_output = None
        
        try:
            # Download video
            temp_input = await self.download_video(url, task_id)
            if not temp_input:
                raise Exception("Failed to download video")
            
            # Get video info
            video_info = await self.get_video_info(temp_input)
            if not video_info:
                raise Exception("Failed to get video information")
            
            # Process video
            temp_output = os.path.join(self.output_dir, f"{task_id}.mp4")
            success = await self.process_video(temp_input, temp_output, options, video_info)
            
            if not success:
                raise Exception("Failed to process video")
            
            return temp_output
            
        except Exception as e:
            logger.error(f"Error in process_video_from_url: {str(e)}")
            # Cleanup on error
            if temp_input and os.path.exists(temp_input):
                os.remove(temp_input)
            if temp_output and os.path.exists(temp_output):
                os.remove(temp_output)
            raise e
        finally:
            # Cleanup temp input file
            if temp_input and os.path.exists(temp_input):
                os.remove(temp_input)
    
    async def download_video(self, url: str, task_id: str) -> Optional[str]:
        """Download video from URL using yt-dlp"""
        try:
            output_path = os.path.join(self.temp_dir, f"{task_id}_input.%(ext)s")
            
            # Configuration optimisée pour YouTube 2025
            ydl_opts = {
                'outtmpl': output_path,
                'format': 'best[height<=720]/best[height<=480]/18/worst',
                'extractaudio': False,
                'writeinfojson': False,
                'writedescription': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
                'ignoreerrors': True,
                'no_warnings': True,
                'quiet': True,
                'no_color': True,
                'extractor_args': {
                    'youtube': {
                        'player_client': ['ios', 'android_embedded', 'android_creator'],
                        'skip': ['dash', 'hls'],
                        'innertube_host': 'youtubei.googleapis.com',
                        'innertube_key': None,
                        'check_formats': None
                    }
                },
                'user_agent': 'com.google.ios.youtube/19.09.3 (iPhone14,3; U; CPU iOS 15_6 like Mac OS X)',
                'http_headers': {
                    'Accept': '*/*',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate',
                    'User-Agent': 'com.google.ios.youtube/19.09.3 (iPhone14,3; U; CPU iOS 15_6 like Mac OS X)'
                },
                'sleep_interval': 1,
                'max_sleep_interval': 3,
                'retries': 3,
                'fragment_retries': 3,
                'socket_timeout': 30
            }
            
            # Run yt-dlp in executor to avoid blocking
            loop = asyncio.get_event_loop()
            
            def download_sync():
                try:
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([url])
                        
                    # Find the downloaded file
                    for file in os.listdir(self.temp_dir):
                        if file.startswith(f"{task_id}_input"):
                            return os.path.join(self.temp_dir, file)
                    return None
                except Exception as e:
                    error_msg = str(e)
                    if "Sign in to confirm" in error_msg or "bot" in error_msg:
                        # Try multiple fallback strategies for YouTube
                        fallback_strategies = [
                            {
                                'format': '18/worst',  # Format 18 = 360p MP4
                                'extractor_args': {'youtube': {'player_client': ['android_testsuite']}},
                                'user_agent': 'com.google.android.youtube/17.36.4 (Linux; U; Android 12; SM-G960F) gzip'
                            },
                            {
                                'format': 'worst[ext=mp4]',
                                'extractor_args': {'youtube': {'player_client': ['mediaconnect']}},
                                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                            },
                            {
                                'format': 'worst',
                                'extractor_args': {'youtube': {'player_client': ['web']}},
                                'user_agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
                            },
                            {
                                'format': 'worst/best[height<=360]',
                                'extractor_args': None,
                                'user_agent': 'YouTubeAndroidTestSuite/1.9'
                            }
                        ]
                        
                        for strategy in fallback_strategies:
                            try:
                                fallback_opts = {
                                    'outtmpl': output_path,
                                    'format': strategy['format'],
                                    'quiet': True,
                                    'no_warnings': True,
                                    'user_agent': strategy['user_agent']
                                }
                                if strategy['extractor_args']:
                                    fallback_opts['extractor_args'] = strategy['extractor_args']
                                
                                with yt_dlp.YoutubeDL(fallback_opts) as ydl_fallback:
                                    ydl_fallback.download([url])
                                    
                                # Find the downloaded file
                                for file in os.listdir(self.temp_dir):
                                    if file.startswith(f"{task_id}_input"):
                                        return os.path.join(self.temp_dir, file)
                            except:
                                continue
                    
                    raise e
            
            result = await loop.run_in_executor(None, download_sync)
            
            if result and os.path.exists(result):
                logger.info(f"Successfully downloaded video: {result}")
                return result
            else:
                logger.error("Download completed but file not found")
                return None
                
        except Exception as e:
            logger.error(f"Error downloading video: {str(e)}")
            return None
    
    async def get_video_info(self, video_path: str) -> Optional[Dict[str, Any]]:
        """Get video information using ffprobe"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path
            ]
            
            loop = asyncio.get_event_loop()
            
            def run_ffprobe():
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    return json.loads(result.stdout)
                return None
            
            info = await loop.run_in_executor(None, run_ffprobe)
            
            if info:
                # Extract video stream info
                video_stream = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
                if video_stream:
                    return {
                        'duration': float(info['format'].get('duration', 0)),
                        'width': int(video_stream.get('width', 0)),
                        'height': int(video_stream.get('height', 0)),
                        'fps': eval(video_stream.get('r_frame_rate', '30/1')),
                        'codec': video_stream.get('codec_name', 'unknown')
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            return None
    
    async def process_video(self, input_path: str, output_path: str, options: VideoProcessingOptions, video_info: Dict[str, Any]) -> bool:
        """Process video with FFmpeg"""
        try:
            # Calculate crop parameters for TikTok format (9:16)
            target_width = 720
            target_height = 1280
            
            # Build FFmpeg filter chain optimisé pour TikTok
            video_filters = []
            audio_filters = []
            
            # Traitement vidéo avec durée limitée
            video_filters.append(f"[0:v]trim=duration={options.max_duration}")
            
            # Scaling et cropping optimisé pour TikTok (9:16)
            if options.crop_type == "auto":
                video_filters.extend([
                    "scale=720:1280:force_original_aspect_ratio=increase",
                    "crop=720:1280"
                ])
            elif options.crop_type == "center":
                video_filters.extend([
                    "scale=720:1280:force_original_aspect_ratio=increase", 
                    "crop=720:1280"
                ])
            else:
                video_filters.extend([
                    "scale=720:1280:force_original_aspect_ratio=increase",
                    "crop=720:1280"
                ])
            
            # Filtres anti-détection TikTok (légers changements)
            video_filters.append("noise=alls=1:allf=t")  # Ajout de bruit minimal
            video_filters.append("unsharp=5:5:0.8:3:3:0.4")  # Léger sharpening
            
            # Ajustements couleur
            if options.brightness != 1.0 or options.contrast != 1.0 or options.saturation != 1.0:
                eq_filter = f"eq=brightness={options.brightness-1}:contrast={options.contrast}:saturation={options.saturation}"
                video_filters.append(eq_filter)
            
            # Application des filtres de style
            if options.filter_type == "vintage":
                video_filters.append("colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131")
            elif options.filter_type == "bright":
                video_filters.append("eq=brightness=0.1:contrast=1.2")
            elif options.filter_type == "dramatic":
                video_filters.append("eq=contrast=1.3:saturation=1.2")
            elif options.filter_type == "warm":
                video_filters.append("colortemperature=3000")
            elif options.filter_type == "cool":
                video_filters.append("colortemperature=7000")
            
            # Ajout d'overlay de texte si spécifié
            if options.add_text:
                text_filter = self.create_text_filter(options.add_text, options.text_position)
                video_filters.append(text_filter)
            
            # Traitement audio avec durée limitée
            audio_filters.append(f"[0:a]atrim=duration={options.max_duration}")
            audio_filters.append("volume=1.0")  # Normalisation volume
            audio_filters.append("aresample=48000")  # Fréquence optimale TikTok
            
            # Construction des filtres
            video_filter_chain = ",".join(video_filters) + "[v]"
            audio_filter_chain = ",".join(audio_filters) + "[a]"
            filter_complex = f"{video_filter_chain};{audio_filter_chain}"
            
            # Commande FFmpeg optimisée pour TikTok
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-filter_complex', filter_complex,
                '-map', '[v]',  # Vidéo traitée
                '-map', '[a]',  # Audio traité
                '-c:v', 'libx264',  # Codec vidéo H.264
                '-preset', 'slow',  # Meilleure qualité
                '-crf', '20',  # Qualité élevée (plus bas = meilleur)
                '-profile:v', 'high',  # Profil H.264 optimal
                '-level', '4.1',  # Niveau H.264 TikTok
                '-pix_fmt', 'yuv420p',  # Format pixel compatible
                '-c:a', 'aac',  # Codec audio AAC
                '-b:a', '128k',  # Bitrate audio optimal
                '-ar', '48000',  # Sample rate audio TikTok
                '-ac', '2',  # Stéréo
                '-movflags', '+faststart',  # Streaming optimal
                '-avoid_negative_ts', 'make_zero',  # Correction timestamps
                '-fflags', '+genpts',  # Génération timestamps
                '-map_metadata', '-1',  # Suppression métadonnées source
                '-metadata', 'title=',  # Suppression titre
                '-metadata', 'comment=',  # Suppression commentaire
                '-metadata', 'description=',  # Suppression description
                '-metadata', 'artist=',  # Suppression artiste
                '-metadata', 'copyright=',  # Suppression copyright
                '-y',  # Écrasement fichier
                output_path
            ]
                
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            # Run FFmpeg
            loop = asyncio.get_event_loop()
            
            def run_ffmpeg():
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                return result.returncode == 0
            
            success = await loop.run_in_executor(None, run_ffmpeg)
            
            if success and os.path.exists(output_path):
                logger.info(f"Successfully processed video: {output_path}")
                return True
            else:
                logger.error("FFmpeg processing failed")
                return False
                
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            return False
    
    def create_text_filter(self, text: str, position: str) -> str:
        """Create FFmpeg text filter"""
        # Escape text for FFmpeg
        escaped_text = text.replace("'", "\\'").replace(":", "\\:")
        
        # Position mapping
        position_map = {
            "top": "x=(w-text_w)/2:y=50",
            "bottom": "x=(w-text_w)/2:y=h-text_h-50",
            "center": "x=(w-text_w)/2:y=(h-text_h)/2",
            "top_left": "x=50:y=50",
            "top_right": "x=w-text_w-50:y=50",
            "bottom_left": "x=50:y=h-text_h-50",
            "bottom_right": "x=w-text_w-50:y=h-text_h-50"
        }
        
        pos = position_map.get(position, position_map["bottom"])
        
        return f"drawtext=text='{escaped_text}':fontsize=48:fontcolor=white:bordercolor=black:borderw=2:{pos}"
