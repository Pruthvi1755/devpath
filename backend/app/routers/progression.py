from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.routers.deps import get_current_user
from app.services.progression_service import get_progression_dashboard

router = APIRouter(prefix="/progression", tags=["progression"])


@router.get("/dashboard")
def progression_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_progression_dashboard(db, user)
