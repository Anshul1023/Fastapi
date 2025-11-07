from fastapi import APIRouter

router = APIRouter()

@router.get("/healthz", tags=["_system"])
async def healthz():
    return {"ok": True}
