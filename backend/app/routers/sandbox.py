from fastapi import APIRouter, Depends

from app.models.user import User
from app.routers.deps import get_current_user
from app.schemas import SandboxRunRequest, SandboxRunResponse
from app.services.sandbox_service import docker_status, execute_code

router = APIRouter(prefix="/sandbox", tags=["sandbox"])


@router.get("/status")
def get_sandbox_status(_user: User = Depends(get_current_user)):
    return docker_status()


@router.post("/run", response_model=SandboxRunResponse)
def run_code(payload: SandboxRunRequest, _user: User = Depends(get_current_user)):
    result = execute_code(
        language=payload.language,
        code=payload.code,
        stdin=payload.stdin,
        files=payload.files,
    )
    return SandboxRunResponse(**result)
