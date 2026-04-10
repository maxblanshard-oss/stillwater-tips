from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config import settings

_bearer = HTTPBearer(auto_error=False)

def require_token(
    credentials: HTTPAuthorizationCredentials | None = Security(_bearer),
) -> None:
    """Validates bearer token. Pass-through in development when bearer_token='dev-token'."""
    # Skip auth if no meaningful token is configured
    if settings.bearer_token in ("dev-token", "", None):
        return
    if credentials is None or credentials.credentials != settings.bearer_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing bearer token",
        )
