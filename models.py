from pydantic import BaseModel, validator
from typing import Optional
from enum import Enum

class CropType(str, Enum):
    AUTO = "auto"
    CENTER = "center"
    TOP = "top"
    BOTTOM = "bottom"
    LEFT = "left"
    RIGHT = "right"

class FilterType(str, Enum):
    NONE = "none"
    VINTAGE = "vintage"
    BRIGHT = "bright"
    DRAMATIC = "dramatic"
    WARM = "warm"
    COOL = "cool"

class TextPosition(str, Enum):
    TOP = "top"
    BOTTOM = "bottom"
    CENTER = "center"
    TOP_LEFT = "top_left"
    TOP_RIGHT = "top_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_RIGHT = "bottom_right"

class VideoRequest(BaseModel):
    url: str
    max_duration: int = 60
    
    @validator('url')
    def validate_url(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('URL cannot be empty')
        return v.strip()
    
    @validator('max_duration')
    def validate_duration(cls, v):
        if v < 1 or v > 60:
            raise ValueError('Duration must be between 1 and 60 seconds')
        return v

class VideoProcessingOptions(BaseModel):
    max_duration: int = 60
    crop_type: CropType = CropType.AUTO
    add_text: Optional[str] = None
    text_position: TextPosition = TextPosition.BOTTOM
    filter_type: FilterType = FilterType.NONE
    brightness: float = 1.0
    contrast: float = 1.0
    saturation: float = 1.0
    
    @validator('max_duration')
    def validate_duration(cls, v):
        if v < 1 or v > 60:
            raise ValueError('Duration must be between 1 and 60 seconds')
        return v
    
    @validator('brightness', 'contrast', 'saturation')
    def validate_color_values(cls, v):
        if v < 0.1 or v > 3.0:
            raise ValueError('Color adjustment values must be between 0.1 and 3.0')
        return v
    
    @validator('add_text')
    def validate_text(cls, v):
        if v and len(v) > 100:
            raise ValueError('Text cannot be longer than 100 characters')
        return v

class ProcessingStatus(BaseModel):
    task_id: str
    status: str
    progress: float = 0.0
    message: Optional[str] = None
    output_url: Optional[str] = None
    error: Optional[str] = None
