from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from datetime import datetime

from .....core.email_templates import EmailTemplate, EmailSchedule, TemplateManager
from .....core.email_scheduler import EmailScheduler

router = APIRouter()
template_manager = TemplateManager()
email_scheduler = EmailScheduler(template_manager)

# Template endpoints
@router.post("/templates")
async def create_template(template: EmailTemplate):
    """Create a new email template"""
    success = await template_manager.create_template(template)
    if success:
        return {"status": "created", "template_id": template.id}
    raise HTTPException(status_code=400, detail="Failed to create template")

@router.get("/templates")
async def list_templates() -> List[EmailTemplate]:
    """List all email templates"""
    return await template_manager.list_templates()

@router.get("/templates/{template_id}")
async def get_template(template_id: str) -> EmailTemplate:
    """Get a template by ID"""
    template = await template_manager.get_template(template_id)
    if template:
        return template
    raise HTTPException(status_code=404, detail="Template not found")

@router.put("/templates/{template_id}")
async def update_template(template_id: str, template: EmailTemplate):
    """Update a template"""
    template.id = template_id
    success = await template_manager.update_template(template)
    if success:
        return {"status": "updated"}
    raise HTTPException(status_code=400, detail="Failed to update template")

@router.delete("/templates/{template_id}")
async def delete_template(template_id: str):
    """Delete a template"""
    success = await template_manager.delete_template(template_id)
    if success:
        return {"status": "deleted"}
    raise HTTPException(status_code=400, detail="Failed to delete template")

@router.post("/templates/{template_id}/render")
async def render_template(template_id: str, variables: Dict[str, Any]):
    """Test render a template"""
    subject, body, html = await template_manager.render_template(template_id, variables)
    if subject and body:
        return {
            "subject": subject,
            "body": body,
            "html": html
        }
    raise HTTPException(status_code=400, detail="Failed to render template")

# Scheduling endpoints
@router.post("/schedule")
async def schedule_email(schedule: EmailSchedule):
    """Schedule an email"""
    success = await email_scheduler.schedule_email(schedule)
    if success:
        return {"status": "scheduled", "schedule_id": schedule.id}
    raise HTTPException(status_code=400, detail="Failed to schedule email")

@router.delete("/schedule/{schedule_id}")
async def cancel_schedule(schedule_id: str):
    """Cancel a scheduled email"""
    success = await email_scheduler.cancel_schedule(schedule_id)
    if success:
        return {"status": "cancelled"}
    raise HTTPException(status_code=400, detail="Failed to cancel schedule")

@router.get("/schedule/{schedule_id}")
async def get_schedule(schedule_id: str):
    """Get schedule details"""
    schedule = await email_scheduler.get_schedule(schedule_id)
    if schedule:
        return schedule
    raise HTTPException(status_code=404, detail="Schedule not found")

@router.get("/schedules")
async def list_schedules():
    """List all scheduled emails"""
    return await email_scheduler.list_schedules()
