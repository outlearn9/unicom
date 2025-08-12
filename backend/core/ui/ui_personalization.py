from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

from .theme_manager import ThemeManager
from .layout_manager import LayoutManager
from .component_registry import ComponentRegistry
from .default_ui_config import (
    DEFAULT_THEME,
    DEFAULT_COMPONENTS,
    DEFAULT_LAYOUTS,
    PLATFORM_CONFIGS
)

class UserUIPreferences(BaseModel):
    """User's UI preferences"""
    theme_preferences: Dict[str, Any] = Field(default_factory=dict)
    layout_preferences: Dict[str, Any] = Field(default_factory=dict)
    accessibility_settings: Dict[str, Any] = Field(default_factory=dict)
    platform_preferences: Dict[str, Any] = Field(default_factory=dict)
    custom_preferences: Dict[str, Any] = Field(default_factory=dict)

class UIConfiguration(BaseModel):
    """Complete UI configuration"""
    config_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    theme_config: Dict[str, Any]
    layout_config: Dict[str, Any]
    component_config: Dict[str, Any]
    platform_config: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class UIPersonalizationService:
    """Service for managing personalized UIs"""
    
    def __init__(
        self,
        theme_manager: ThemeManager,
        layout_manager: LayoutManager,
        component_registry: ComponentRegistry
    ):
        self.theme_manager = theme_manager
        self.layout_manager = layout_manager
        self.component_registry = component_registry
        self.user_preferences: Dict[str, UserUIPreferences] = {}
        self.ui_configurations: Dict[str, UIConfiguration] = {}
        
    def create_default_ui(self, user_id: str) -> UIConfiguration:
        """Create a default UI configuration for a user"""
        config = UIConfiguration(
            user_id=user_id,
            theme_config=DEFAULT_THEME,
            layout_config=DEFAULT_LAYOUTS,
            component_config=DEFAULT_COMPONENTS,
            platform_config=PLATFORM_CONFIGS
        )
        self.ui_configurations[config.config_id] = config
        return config
        
    def set_user_preferences(
        self,
        user_id: str,
        preferences: UserUIPreferences
    ) -> bool:
        """Set or update user's UI preferences"""
        self.user_preferences[user_id] = preferences
        return self._update_ui_configuration(user_id)
        
    def _update_ui_configuration(self, user_id: str) -> bool:
        """Update UI configuration based on user preferences"""
        preferences = self.user_preferences.get(user_id)
        if not preferences:
            return False
            
        # Find or create user's UI configuration
        config = next(
            (c for c in self.ui_configurations.values() if c.user_id == user_id),
            None
        )
        if not config:
            config = self.create_default_ui(user_id)
            
        # Apply theme preferences
        if preferences.theme_preferences:
            config.theme_config.update(preferences.theme_preferences)
            
        # Apply layout preferences
        if preferences.layout_preferences:
            config.layout_config.update(preferences.layout_preferences)
            
        # Apply accessibility settings
        if preferences.accessibility_settings:
            self._apply_accessibility_settings(
                config,
                preferences.accessibility_settings
            )
            
        # Apply platform preferences
        if preferences.platform_preferences:
            config.platform_config.update(preferences.platform_preferences)
            
        config.updated_at = datetime.now()
        return True
        
    def _apply_accessibility_settings(
        self,
        config: UIConfiguration,
        settings: Dict[str, Any]
    ):
        """Apply accessibility settings to UI configuration"""
        # Update theme for accessibility
        if "contrast" in settings:
            self._adjust_theme_contrast(config.theme_config, settings["contrast"])
            
        if "text_size" in settings:
            self._adjust_text_size(config.theme_config, settings["text_size"])
            
        # Update component settings
        for component in config.component_config.values():
            if "keyboard_navigation" in settings:
                component.accessibility["tabIndex"] = (
                    0 if settings["keyboard_navigation"] else -1
                )
            if "screen_reader" in settings:
                component.accessibility["aria-label"] = component.description
                
    def _adjust_theme_contrast(
        self,
        theme_config: Dict[str, Any],
        contrast_level: str
    ):
        """Adjust theme colors for different contrast levels"""
        if contrast_level == "high":
            theme_config["colors"].update({
                "text": "#000000",
                "background": "#FFFFFF",
                "primary": "#0056B3"  # Darker blue for better contrast
            })
            
    def _adjust_text_size(
        self,
        theme_config: Dict[str, Any],
        size_preference: str
    ):
        """Adjust typography settings for different text sizes"""
        base_sizes = {
            "small": 14,
            "medium": 16,
            "large": 18,
            "x-large": 20
        }
        theme_config["typography"].base_size = base_sizes.get(size_preference, 16)
        
    def get_ui_configuration(
        self,
        user_id: str,
        platform: str = "web"
    ) -> Optional[UIConfiguration]:
        """Get personalized UI configuration for a user"""
        config = next(
            (c for c in self.ui_configurations.values() if c.user_id == user_id),
            None
        )
        if not config:
            config = self.create_default_ui(user_id)
            
        # Apply platform-specific adjustments
        config.platform_config = PLATFORM_CONFIGS.get(platform, PLATFORM_CONFIGS["web"])
        return config
