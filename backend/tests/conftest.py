"""
pytest configuration file for backend testing
"""
import os
import pytest
import asyncio
from typing import Generator, Any
from pathlib import Path

# Root directory
ROOT_DIR = Path(__file__).parent.parent

# Test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "sqlite:///./test.db")

# Test configuration
def pytest_configure(config):
    """Configure test environment"""
    config.addinivalue_line(
        "markers",
        "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers",
        "unit: mark test as unit test"
    )
    config.addinivalue_line(
        "markers",
        "e2e: mark test as end-to-end test"
    )

@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, Any, None]:
    """Create an event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_app():
    """Create test application instance"""
    from fastapi.testclient import TestClient
    from main import app
    
    client = TestClient(app)
    return client

@pytest.fixture(scope="session")
def test_db():
    """Setup test database"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    engine = create_engine(TEST_DATABASE_URL)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create test database and tables
    from core.models import Base
    Base.metadata.create_all(bind=engine)
    
    yield TestingSessionLocal()
    
    # Cleanup
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def mock_ai_service():
    """Mock AI service for testing"""
    from unittest.mock import MagicMock
    from core.ai.llm_manager import AIService
    
    mock_service = MagicMock(spec=AIService)
    return mock_service

@pytest.fixture(scope="function")
def mock_browser_service():
    """Mock browser service for testing"""
    from unittest.mock import MagicMock
    from core.browser.headless import HeadlessBrowserManager
    
    mock_service = MagicMock(spec=HeadlessBrowserManager)
    return mock_service
