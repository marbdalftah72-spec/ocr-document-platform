"""OCR Document Platform."""
__version__="1.0.0"
from .api import OcrPlatform, route_table
from .config import OcrConfig
from .models import Document, Page, Block, Line, Word, BoundingBox
from .pipeline import OcrPipeline
__all__=["OcrPlatform","route_table","OcrConfig","Document","Page","Block","Line","Word","BoundingBox","OcrPipeline","__version__"]
