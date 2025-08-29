from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime

# Configuration de la base de données
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tiktok_generator.db")

# Pour PostgreSQL sur Render, l'URL doit commencer par postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Création du moteur de base de données
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class VideoProcessingRecord(Base):
    """Modèle pour enregistrer les traitements vidéo"""
    __tablename__ = "video_processing_records"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(50), unique=True, index=True)
    source_url = Column(Text, nullable=False)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    progress = Column(Float, default=0.0)
    
    # Options de traitement
    max_duration = Column(Integer, default=60)
    crop_type = Column(String(20), default="auto")
    filter_type = Column(String(20), default="none")
    brightness = Column(Float, default=1.0)
    contrast = Column(Float, default=1.0)
    saturation = Column(Float, default=1.0)
    add_text = Column(Text, nullable=True)
    text_position = Column(String(20), default="bottom")
    
    # Fichiers
    input_file_path = Column(String(255), nullable=True)
    output_file_path = Column(String(255), nullable=True)
    output_file_size = Column(Integer, nullable=True)  # en bytes
    
    # Métadonnées
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Informations vidéo source
    source_duration = Column(Float, nullable=True)
    source_width = Column(Integer, nullable=True)
    source_height = Column(Integer, nullable=True)
    source_fps = Column(Float, nullable=True)

class UserStats(Base):
    """Modèle pour les statistiques d'utilisation"""
    __tablename__ = "user_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), index=True)  # IPv6 compatible
    date = Column(DateTime, default=datetime.utcnow)
    videos_processed = Column(Integer, default=0)
    total_duration_processed = Column(Float, default=0.0)  # en secondes
    last_activity = Column(DateTime, default=datetime.utcnow)

def get_db():
    """Générateur de session de base de données"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Créer toutes les tables"""
    Base.metadata.create_all(bind=engine)

def get_database_info():
    """Informations sur la base de données"""
    return {
        "database_url": DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else DATABASE_URL,
        "engine": str(engine.url),
        "tables": [table.name for table in Base.metadata.tables.values()]
    }