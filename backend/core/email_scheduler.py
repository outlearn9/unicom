from typing import Dict, Any, Optional, List
from datetime import datetime
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from sqlalchemy import create_engine

from .email_templates import EmailSchedule, TemplateManager
from .integrations.email.base import EmailMessage
from .integrations.email.gmail import GmailProvider
from .integrations.email.outlook import OutlookProvider
from .integrations.email.zoho import ZohoMailProvider
from .integrations.email.yahoo import YahooMailProvider
from .integrations.email.icloud import ICloudProvider

class EmailScheduler:
    def __init__(self, template_manager: TemplateManager):
        self.template_manager = template_manager
        self.scheduler = AsyncIOScheduler()
        
        # Configure job stores
        jobstores = {
            'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')
        }
        self.scheduler.configure(jobstores=jobstores)
        
        # Provider mapping
        self.providers = {
            'gmail': GmailProvider(),
            'outlook': OutlookProvider(),
            'zoho': ZohoMailProvider(),
            'yahoo': YahooMailProvider(),
            'icloud': ICloudProvider()
        }
        
        # Start the scheduler
        self.scheduler.start()
        
    async def schedule_email(self, schedule: EmailSchedule) -> bool:
        """Schedule an email to be sent"""
        try:
            # Get the template
            subject, body, html = await self.template_manager.render_template(
                schedule.template_id,
                schedule.variables
            )
            
            if not subject or not body:
                return False
                
            # Create email message
            message = EmailMessage(
                subject=subject,
                body=body,
                html_content=html,
                sender=schedule.sender,
                recipients=schedule.recipients,
                cc=schedule.cc,
                bcc=schedule.bcc
            )
            
            # Add job to scheduler
            self.scheduler.add_job(
                self._send_scheduled_email,
                'date',
                run_date=schedule.scheduled_time,
                args=[schedule.provider, message, schedule.id],
                id=schedule.id
            )
            
            return True
            
        except Exception as e:
            print(f"Error scheduling email: {str(e)}")
            return False
            
    async def _send_scheduled_email(self, provider_name: str, message: EmailMessage, schedule_id: str):
        """Send a scheduled email"""
        try:
            provider = self.providers.get(provider_name)
            if not provider:
                raise ValueError(f"Provider {provider_name} not found")
                
            success = await provider.send_email(message)
            
            # Update schedule status
            # In a real application, you would update this in a database
            if success:
                print(f"Successfully sent scheduled email {schedule_id}")
            else:
                print(f"Failed to send scheduled email {schedule_id}")
                
        except Exception as e:
            print(f"Error sending scheduled email: {str(e)}")
            
    async def cancel_schedule(self, schedule_id: str) -> bool:
        """Cancel a scheduled email"""
        try:
            self.scheduler.remove_job(schedule_id)
            return True
        except Exception as e:
            print(f"Error canceling schedule: {str(e)}")
            return False
            
    async def get_schedule(self, schedule_id: str) -> Optional[Dict[str, Any]]:
        """Get schedule details"""
        try:
            job = self.scheduler.get_job(schedule_id)
            if job:
                return {
                    'id': job.id,
                    'next_run_time': job.next_run_time,
                    'args': job.args
                }
            return None
        except Exception as e:
            print(f"Error getting schedule: {str(e)}")
            return None
            
    async def list_schedules(self) -> List[Dict[str, Any]]:
        """List all scheduled emails"""
        try:
            jobs = self.scheduler.get_jobs()
            return [
                {
                    'id': job.id,
                    'next_run_time': job.next_run_time,
                    'args': job.args
                }
                for job in jobs
            ]
        except Exception as e:
            print(f"Error listing schedules: {str(e)}")
            return []
