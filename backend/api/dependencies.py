from typing import Optional

async def get_current_user():
    """Mock current user dependency for testing"""
    return {"id": 1, "username": "test_user"}
