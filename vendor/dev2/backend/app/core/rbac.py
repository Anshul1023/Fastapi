from fastapi import Depends, HTTPException, status
from app.api.v1.auth import get_current_user

def require_roles(*roles):
    def dep(user = Depends(get_current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return user
    return dep

def ensure_owner_or_admin(resource_owner_id: int, user) -> None:
    if user.role != "ADMIN" and user.id != resource_owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
