from fastapi import HTTPException, Request, Depends
from fastapi.security import HTTPBearer

security_scheme = HTTPBearer()


def require_auth(request: Request, token=Depends(security_scheme)) -> str:
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user

