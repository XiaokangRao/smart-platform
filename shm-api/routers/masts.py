from fastapi import APIRouter

router = APIRouter(prefix="/api/masts", tags=["Masts"])

@router.get("")
def get_masts():
    return [
        {
            "id": "mast-001",
            "name": "Test Mast 1",
            "longitude": -1.230,
            "latitude": 53.230,
            "height": 20.0,
            "status": "online",
        }
    ]