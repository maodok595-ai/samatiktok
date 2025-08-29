# TikTok Video Generator

## Overview

This is a web-based TikTok video generator built with FastAPI that allows users to download videos from various platforms (YouTube, Vimeo, Instagram, etc.) and automatically optimize them for TikTok format. The application provides a user-friendly interface for inputting video URLs, configuring processing options like duration limits, cropping preferences, and text overlays, then generates TikTok-ready videos with proper aspect ratios and formatting.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **HTML Templates**: Uses Jinja2 templating engine with Bootstrap 5 for responsive UI
- **JavaScript**: Vanilla JavaScript for form handling, real-time validation, and progress tracking
- **CSS**: Custom styling with CSS variables and Bootstrap integration for modern UI design
- **Static File Serving**: FastAPI serves static assets (CSS, JS) directly

### Backend Architecture
- **FastAPI Framework**: Modern Python web framework providing automatic API documentation and async support
- **Async Processing**: Utilizes asyncio for non-blocking video processing operations
- **MVC Pattern**: Clear separation between models (Pydantic), views (templates), and controllers (route handlers)
- **File Management**: Organized directory structure with separate folders for temp files, output files, and static assets

### Video Processing Pipeline
- **yt-dlp Integration**: Handles video downloads from multiple platforms including YouTube, Vimeo, TikTok, Instagram
- **FFmpeg Processing**: Core video processing engine for format conversion, cropping, and optimization
- **Async Task Management**: Background processing with unique task IDs for tracking progress
- **Multiple Crop Options**: Auto-detection and manual cropping (center, top, bottom, left, right)
- **Text Overlay System**: Configurable text positioning and styling options

### Data Models
- **Pydantic Validation**: Strong typing and validation for video requests and processing options
- **Enum Classes**: Type-safe options for crop types, filters, and text positioning
- **Input Sanitization**: URL validation and duration constraints (1-60 seconds max)

### Error Handling & Logging
- **Centralized Logging**: Python logging module with configurable levels
- **Exception Management**: Graceful error handling with cleanup procedures
- **User Feedback**: Detailed error messages and processing status updates

### File Management Strategy
- **Temporary Storage**: Dedicated temp directory for downloaded source videos
- **Output Organization**: Separate output directory for processed videos
- **Cleanup System**: Automatic removal of old files to prevent storage overflow
- **Unique Identifiers**: UUID-based file naming to prevent conflicts

## External Dependencies

### Video Processing Services
- **yt-dlp**: Python library for downloading videos from YouTube and other platforms
- **FFmpeg**: External binary for video processing, encoding, and format conversion

### Web Framework & UI
- **FastAPI**: Core web framework with built-in async support and API documentation
- **Jinja2**: Template engine for server-side HTML rendering
- **Bootstrap 5**: Frontend CSS framework for responsive design
- **Font Awesome**: Icon library for UI enhancement

### Python Libraries
- **Pydantic**: Data validation and settings management using Python type annotations
- **asyncio**: Built-in Python library for asynchronous programming
- **pathlib**: Modern path handling utilities
- **urllib**: URL parsing and validation

### Development Tools
- **Uvicorn**: ASGI server for running FastAPI applications
- **Python Logging**: Built-in logging system for debugging and monitoring

### Platform Support
- **Multi-Platform Downloads**: Supports YouTube, Vimeo, Dailymotion, Facebook, Instagram, Twitter, TikTok, Twitch, Streamable, Reddit
- **Direct Video Files**: Can process direct MP4, AVI, MOV, MKV, WebM, M4V file URLs