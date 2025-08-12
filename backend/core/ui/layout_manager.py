from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from enum import Enum

class LayoutType(str, Enum):
    """Types of layouts"""
    GRID = "grid"
    FLEX = "flex"
    RESPONSIVE = "responsive"
    CUSTOM = "custom"

class LayoutConstraints(BaseModel):
    """Layout constraints"""
    min_width: Optional[int] = None
    max_width: Optional[int] = None
    min_height: Optional[int] = None
    max_height: Optional[int] = None
    aspect_ratio: Optional[float] = None
    padding: Union[int, Dict[str, int]] = 0
    margin: Union[int, Dict[str, int]] = 0

class GridProperties(BaseModel):
    """Grid layout properties"""
    columns: int
    rows: Optional[int] = None
    column_gap: int = 0
    row_gap: int = 0
    auto_flow: str = "row"
    template_areas: Optional[List[List[str]]] = None

class FlexProperties(BaseModel):
    """Flex layout properties"""
    direction: str = "row"
    wrap: bool = False
    justify_content: str = "flex-start"
    align_items: str = "stretch"
    align_content: str = "stretch"
    gap: int = 0

class ResponsiveProperties(BaseModel):
    """Responsive layout properties"""
    breakpoints: Dict[str, Dict[str, Any]]
    base_layout: Union[GridProperties, FlexProperties]

class LayoutProperties(BaseModel):
    """Layout properties"""
    type: LayoutType
    constraints: LayoutConstraints
    grid: Optional[GridProperties] = None
    flex: Optional[FlexProperties] = None
    responsive: Optional[ResponsiveProperties] = None
    custom_properties: Dict[str, Any] = Field(default_factory=dict)

class Layout(BaseModel):
    """Complete layout definition"""
    layout_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    properties: LayoutProperties
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    version: str = "1.0.0"
    author: str
    description: Optional[str] = None

class LayoutSlot(BaseModel):
    """Layout slot definition"""
    slot_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    component_type: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    constraints: LayoutConstraints
    children: List[str] = Field(default_factory=list)

class LayoutInstance(BaseModel):
    """Instance of a layout with content"""
    instance_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    layout_id: str
    slots: Dict[str, LayoutSlot] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class LayoutManager:
    """Manages UI layouts"""
    
    def __init__(self):
        self.layouts: Dict[str, Layout] = {}
        self.instances: Dict[str, LayoutInstance] = {}
        
    def register_layout(self, layout: Layout) -> bool:
        """Register a new layout"""
        if layout.layout_id in self.layouts:
            return False
        self.layouts[layout.layout_id] = layout
        return True
        
    def create_instance(self, layout_id: str) -> Optional[LayoutInstance]:
        """Create a new instance of a layout"""
        if layout_id not in self.layouts:
            return None
        
        instance = LayoutInstance(layout_id=layout_id)
        self.instances[instance.instance_id] = instance
        return instance
        
    def add_slot(
        self,
        instance_id: str,
        slot: LayoutSlot,
        parent_slot_id: Optional[str] = None
    ) -> bool:
        """Add a slot to a layout instance"""
        if instance_id not in self.instances:
            return False
            
        instance = self.instances[instance_id]
        instance.slots[slot.slot_id] = slot
        
        if parent_slot_id:
            if parent_slot_id not in instance.slots:
                return False
            instance.slots[parent_slot_id].children.append(slot.slot_id)
            
        instance.updated_at = datetime.now()
        return True
        
    def update_slot(
        self,
        instance_id: str,
        slot_id: str,
        properties: Dict[str, Any]
    ) -> bool:
        """Update slot properties"""
        if instance_id not in self.instances:
            return False
            
        instance = self.instances[instance_id]
        if slot_id not in instance.slots:
            return False
            
        slot = instance.slots[slot_id]
        slot.properties.update(properties)
        instance.updated_at = datetime.now()
        return True
        
    def get_layout(self, layout_id: str) -> Optional[Layout]:
        """Get layout by ID"""
        return self.layouts.get(layout_id)
        
    def get_instance(self, instance_id: str) -> Optional[LayoutInstance]:
        """Get layout instance by ID"""
        return self.instances.get(instance_id)
        
    def validate_layout(self, layout: Layout) -> List[str]:
        """Validate layout configuration"""
        errors = []
        
        # Check layout type specific properties
        if layout.properties.type == LayoutType.GRID and not layout.properties.grid:
            errors.append("Grid layout requires grid properties")
        elif layout.properties.type == LayoutType.FLEX and not layout.properties.flex:
            errors.append("Flex layout requires flex properties")
        elif layout.properties.type == LayoutType.RESPONSIVE and not layout.properties.responsive:
            errors.append("Responsive layout requires responsive properties")
            
        # Validate constraints
        constraints = layout.properties.constraints
        if constraints.min_width and constraints.max_width:
            if constraints.min_width > constraints.max_width:
                errors.append("min_width cannot be greater than max_width")
                
        if constraints.min_height and constraints.max_height:
            if constraints.min_height > constraints.max_height:
                errors.append("min_height cannot be greater than max_height")
                
        return errors