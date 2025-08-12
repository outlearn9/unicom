from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from enum import Enum

class ComponentType(str, Enum):
    """Types of UI components"""
    CONTAINER = "container"
    TEXT = "text"
    BUTTON = "button"
    INPUT = "input"
    IMAGE = "image"
    VIDEO = "video"
    LIST = "list"
    TABLE = "table"
    CHART = "chart"
    FORM = "form"
    MENU = "menu"
    CARD = "card"
    MODAL = "modal"
    CUSTOM = "custom"

class ComponentEvent(str, Enum):
    """Component event types"""
    CLICK = "click"
    CHANGE = "change"
    SUBMIT = "submit"
    FOCUS = "focus"
    BLUR = "blur"
    HOVER = "hover"
    LOAD = "load"
    ERROR = "error"
    CUSTOM = "custom"

class ComponentState(BaseModel):
    """Component state definition"""
    enabled: bool = True
    visible: bool = True
    loading: bool = False
    error: Optional[str] = None
    data: Dict[str, Any] = Field(default_factory=dict)
    style: Dict[str, Any] = Field(default_factory=dict)
    custom_states: Dict[str, Any] = Field(default_factory=dict)

class ComponentValidator(BaseModel):
    """Component validation rules"""
    required: bool = False
    type: str
    pattern: Optional[str] = None
    min_value: Optional[Union[int, float]] = None
    max_value: Optional[Union[int, float]] = None
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    custom_validator: Optional[str] = None
    error_message: Optional[str] = None

class ComponentDefinition(BaseModel):
    """Component definition"""
    component_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: ComponentType
    description: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    events: List[ComponentEvent] = Field(default_factory=list)
    validators: Dict[str, ComponentValidator] = Field(default_factory=dict)
    default_state: ComponentState = Field(default_factory=ComponentState)
    style_schema: Dict[str, Any] = Field(default_factory=dict)
    accessibility: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    version: str = "1.0.0"
    author: str
    dependencies: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)

class ComponentInstance(BaseModel):
    """Instance of a component"""
    instance_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    component_id: str
    state: ComponentState = Field(default_factory=ComponentState)
    parent_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class ComponentRegistry:
    """Manages UI components"""
    
    def __init__(self):
        self.components: Dict[str, ComponentDefinition] = {}
        self.instances: Dict[str, ComponentInstance] = {}
        
    def register_component(self, component: ComponentDefinition) -> bool:
        """Register a new component definition"""
        if component.component_id in self.components:
            return False
        self.components[component.component_id] = component
        return True
        
    def create_instance(
        self,
        component_id: str,
        initial_state: Optional[ComponentState] = None,
        parent_id: Optional[str] = None
    ) -> Optional[ComponentInstance]:
        """Create a new instance of a component"""
        if component_id not in self.components:
            return None
            
        instance = ComponentInstance(
            component_id=component_id,
            state=initial_state or ComponentState(),
            parent_id=parent_id
        )
        self.instances[instance.instance_id] = instance
        return instance
        
    def update_instance_state(
        self,
        instance_id: str,
        state_updates: Dict[str, Any]
    ) -> bool:
        """Update component instance state"""
        if instance_id not in self.instances:
            return False
            
        instance = self.instances[instance_id]
        instance.state.data.update(state_updates.get('data', {}))
        instance.state.style.update(state_updates.get('style', {}))
        instance.state.custom_states.update(state_updates.get('custom_states', {}))
        
        if 'enabled' in state_updates:
            instance.state.enabled = state_updates['enabled']
        if 'visible' in state_updates:
            instance.state.visible = state_updates['visible']
        if 'loading' in state_updates:
            instance.state.loading = state_updates['loading']
        if 'error' in state_updates:
            instance.state.error = state_updates['error']
            
        instance.updated_at = datetime.now()
        return True
        
    def validate_instance(
        self,
        instance_id: str,
        validation_data: Dict[str, Any]
    ) -> List[str]:
        """Validate component instance data"""
        if instance_id not in self.instances:
            return ["Instance not found"]
            
        instance = self.instances[instance_id]
        component = self.components[instance.component_id]
        errors = []
        
        for field, validator in component.validators.items():
            if field not in validation_data:
                if validator.required:
                    errors.append(f"Required field '{field}' is missing")
                continue
                
            value = validation_data[field]
            
            # Type validation
            if not isinstance(value, eval(validator.type)):
                errors.append(f"Field '{field}' must be of type {validator.type}")
                
            # Pattern validation
            if validator.pattern and isinstance(value, str):
                import re
                if not re.match(validator.pattern, value):
                    errors.append(
                        validator.error_message or
                        f"Field '{field}' does not match required pattern"
                    )
                    
            # Range validation
            if validator.min_value is not None and value < validator.min_value:
                errors.append(
                    f"Field '{field}' must be greater than {validator.min_value}"
                )
            if validator.max_value is not None and value > validator.max_value:
                errors.append(
                    f"Field '{field}' must be less than {validator.max_value}"
                )
                
            # Length validation
            if hasattr(value, '__len__'):
                if (validator.min_length is not None and 
                    len(value) < validator.min_length):
                    errors.append(
                        f"Field '{field}' must have at least "
                        f"{validator.min_length} items"
                    )
                if (validator.max_length is not None and 
                    len(value) > validator.max_length):
                    errors.append(
                        f"Field '{field}' must have at most "
                        f"{validator.max_length} items"
                    )
                    
            # Custom validation
            if validator.custom_validator:
                try:
                    custom_func = eval(validator.custom_validator)
                    if not custom_func(value):
                        errors.append(
                            validator.error_message or
                            f"Field '{field}' failed custom validation"
                        )
                except Exception as e:
                    errors.append(f"Custom validation error: {str(e)}")
                    
        return errors
        
    def get_component(self, component_id: str) -> Optional[ComponentDefinition]:
        """Get component definition by ID"""
        return self.components.get(component_id)
        
    def get_instance(self, instance_id: str) -> Optional[ComponentInstance]:
        """Get component instance by ID"""
        return self.instances.get(instance_id)
        
    def get_instances_by_component(
        self,
        component_id: str
    ) -> List[ComponentInstance]:
        """Get all instances of a component"""
        return [
            instance for instance in self.instances.values()
            if instance.component_id == component_id
        ]
        
    def get_child_instances(self, parent_id: str) -> List[ComponentInstance]:
        """Get all child instances of a parent instance"""
        return [
            instance for instance in self.instances.values()
            if instance.parent_id == parent_id
        ]
