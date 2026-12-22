import os
os.environ["DATABASE_URL"]="sqlite:///./test_buildstock.db"
os.environ["SECRET_KEY"]="test-secret"
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import engine
from app.models import Base
from app.seed import seed
@pytest.fixture(scope="session")
def client():
    Base.metadata.drop_all(bind=engine);Base.metadata.create_all(bind=engine);seed()
    with TestClient(app) as c: yield c
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_buildstock.db"): os.remove("test_buildstock.db")
