from typing import Dict, Any
from .theme_manager import ThemeType, ColorScheme, Typography
from .component_registry import ComponentType, ComponentDefinition
from .layout_manager import LayoutType, Layout, LayoutProperties, LayoutConstraints

# Default theme configuration
DEFAULT_THEME = {
    "type": ThemeType.LIGHT,
    "colors": ColorScheme(
        primary="#007AFF",
        secondary="#5856D6",
        accent="#FF9500",
        background="#FFFFFF",
        surface="#F2F2F7",
        error="#FF3B30",
        text_primary="#000000",
        text_secondary="#6D6D70",
        text_hint="#8E8E93"
    ),
    "typography": Typography(
        font_family="system-ui, -apple-system, sans-serif",
        font_size_base=16,
        font_weight_regular=400,
        font_weight_medium=500,
        font_weight_bold=700,
        line_height=1.5,
        letter_spacing=0.0,
        heading_scales={
            "h1": 2.5,
            "h2": 2.0,
            "h3": 1.5,
            "h4": 1.25,
            "h5": 1.125,
            "h6": 1.0
        }
    )
}

# Default component configurations
DEFAULT_COMPONENTS = {
    "button": ComponentDefinition(
        name="Default Button",
        type=ComponentType.BUTTON,
        description="Standard button component",
        author="UI System",
        properties={
            "variant": "filled",
            "size": "medium",
            "radius": "medium"
        },
        accessibility={
            "role": "button",
            "tabIndex": 0,
            "ariaPressed": False
        }
    ),
    "input": ComponentDefinition(
        name="Default Input",
        type=ComponentType.INPUT,
        description="Standard input field",
        author="UI System",
        properties={
            "variant": "outlined",
            "size": "medium",
            "clearable": True
        },
        accessibility={
            "role": "textbox",
            "tabIndex": 0
        }
    )
}

# Default layout configurations
DEFAULT_LAYOUTS = {
    "main": Layout(
        name="Main Layout",
        properties=LayoutProperties(
            type=LayoutType.GRID,
            constraints=LayoutConstraints(
                min_width=320,
                max_width=1200,
                margin={"x": 16, "y": 16}
            )
        ),
        author="system"
    ),
    "dashboard": Layout(
        name="Dashboard Layout",
        properties=LayoutProperties(
            type=LayoutType.RESPONSIVE,
            constraints=LayoutConstraints(
                min_width=768,
                max_width=1440,
                margin={"x": 24, "y": 24}
            )
        ),
        author="system"
    )
    # Add more default layouts...
}

# Platform-specific configurations
PLATFORM_CONFIGS = {
    "web": {
        "viewport_meta": "width=device-width, initial-scale=1.0",
        "responsive_breakpoints": {
            "sm": 640,
            "md": 768,
            "lg": 1024,
            "xl": 1280
        }
    },
    "mobile": {
        "safe_area_insets": True,
        "touch_target_min": 44,
        "native_components": True
    },
    "desktop": {
        "window_min_size": {"width": 800, "height": 600},
        "density_scaling": True
    }
}
