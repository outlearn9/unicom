from enum import Enum
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class ThemeType(str, Enum):
    """Types of UI themes"""
    LIGHT = "light"
    DARK = "dark"
    HIGH_CONTRAST = "high_contrast"
    CUSTOM = "custom"

class ColorScheme(BaseModel):
    """Color scheme definition"""
    primary: str
    secondary: str
    accent: str
    background: str
    surface: str
    error: str
    text_primary: str
    text_secondary: str
    text_hint: str
    custom_colors: Dict[str, str] = Field(default_factory=dict)

class Typography(BaseModel):
    """Typography settings"""
    font_family: str
    font_size_base: int
    font_weight_regular: int
    font_weight_medium: int
    font_weight_bold: int
    line_height: float
    letter_spacing: float
    heading_scales: Dict[str, float]

class ThemeProperties(BaseModel):
    """Theme properties definition"""
    name: str
    type: ThemeType
    colors: ColorScheme
    typography: Typography
    spacing_unit: int = 8
    border_radius: int = 4
    shadows: Dict[str, str] = Field(default_factory=dict)
    animations: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    dark_mode_compatible: bool = True

class Theme(BaseModel):
    """Complete theme definition"""
    theme_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    properties: ThemeProperties
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    version: str = "1.0.0"
    author: str
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    dependencies: Dict[str, str] = Field(default_factory=dict)

class ThemeManager:
    """Manages UI themes"""
    
    def __init__(self):
        self.themes: Dict[str, Theme] = {}
        self.active_theme: Optional[str] = None
        
    def register_theme(self, theme: Theme) -> bool:
        """Register a new theme"""
        if theme.theme_id in self.themes:
            return False
        self.themes[theme.theme_id] = theme
        return True
        
    def activate_theme(self, theme_id: str) -> bool:
        """Activate a specific theme"""
        if theme_id not in self.themes:
            return False
        self.active_theme = theme_id
        return True
        
    def get_active_theme(self) -> Optional[Theme]:
        """Get the currently active theme"""
        if not self.active_theme:
            return None
        return self.themes.get(self.active_theme)
        
    def update_theme(self, theme_id: str, properties: Dict[str, Any]) -> bool:
        """Update theme properties"""
        if theme_id not in self.themes:
            return False
        theme = self.themes[theme_id]
        for key, value in properties.items():
            if hasattr(theme.properties, key):
                setattr(theme.properties, key, value)
        theme.updated_at = datetime.now()
        return True
        
    def export_theme(self, theme_id: str) -> Dict[str, Any]:
        """Export theme as dictionary"""
        if theme_id not in self.themes:
            return {}
        return self.themes[theme_id].dict()
        
    def import_theme(self, theme_data: Dict[str, Any]) -> bool:
        """Import theme from dictionary"""
        try:
            theme = Theme(**theme_data)
            return self.register_theme(theme)
        except Exception:
            return False
