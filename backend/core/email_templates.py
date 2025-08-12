from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from datetime import datetime
import jinja2
import json
import os

class EmailTemplate(BaseModel):
    id: str
    name: str
    description: str
    subject_template: str
    body_template: str
    html_template: Optional[str] = None
    variables: List[str]
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    
class EmailSchedule(BaseModel):
    id: str
    template_id: str
    provider: str
    sender: str
    recipients: List[str]
    cc: Optional[List[str]] = []
    bcc: Optional[List[str]] = []
    variables: Dict[str, Any]
    scheduled_time: datetime
    status: str = "pending"  # pending, sent, failed
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()

class TemplateManager:
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        self.env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(template_dir),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
        os.makedirs(template_dir, exist_ok=True)
        
    async def create_template(self, template: EmailTemplate) -> bool:
        """Create a new email template"""
        try:
            template_path = os.path.join(self.template_dir, f"{template.id}.json")
            with open(template_path, 'w') as f:
                json.dump(template.dict(), f, default=str)
            return True
        except Exception as e:
            print(f"Error creating template: {str(e)}")
            return False
            
    async def get_template(self, template_id: str) -> Optional[EmailTemplate]:
        """Get an email template by ID"""
        try:
            template_path = os.path.join(self.template_dir, f"{template_id}.json")
            with open(template_path, 'r') as f:
                data = json.load(f)
            return EmailTemplate(**data)
        except Exception as e:
            print(f"Error getting template: {str(e)}")
            return None
            
    async def list_templates(self) -> List[EmailTemplate]:
        """List all email templates"""
        templates = []
        try:
            for filename in os.listdir(self.template_dir):
                if filename.endswith('.json'):
                    template_path = os.path.join(self.template_dir, filename)
                    with open(template_path, 'r') as f:
                        data = json.load(f)
                    templates.append(EmailTemplate(**data))
        except Exception as e:
            print(f"Error listing templates: {str(e)}")
        return templates
            
    async def update_template(self, template: EmailTemplate) -> bool:
        """Update an existing email template"""
        return await self.create_template(template)
            
    async def delete_template(self, template_id: str) -> bool:
        """Delete an email template"""
        try:
            template_path = os.path.join(self.template_dir, f"{template_id}.json")
            os.remove(template_path)
            return True
        except Exception as e:
            print(f"Error deleting template: {str(e)}")
            return False
            
    async def render_template(self, template_id: str, variables: Dict[str, Any]) -> tuple:
        """Render an email template with variables"""
        try:
            template = await self.get_template(template_id)
            if not template:
                return None, None, None
                
            # Render subject
            subject = jinja2.Template(template.subject_template).render(**variables)
            
            # Render body
            body = jinja2.Template(template.body_template).render(**variables)
            
            # Render HTML if available
            html = None
            if template.html_template:
                html = jinja2.Template(template.html_template).render(**variables)
                
            return subject, body, html
            
        except Exception as e:
            print(f"Error rendering template: {str(e)}")
            return None, None, None
