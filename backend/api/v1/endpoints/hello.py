from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class HelloWorldResponse(BaseModel):
    message: str
    status: str

@router.get("/hello", response_model=HelloWorldResponse)
async def hello_world():
    """Simple hello world endpoint"""
    return HelloWorldResponse(
        message="Hello World from Backend!",
        status="success"
    )

@router.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Backend API is running"}
