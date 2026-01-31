from fastapi import APIRouter
from ..schemas import PresignIn, PresignOut
from ..services.s3_uploads import presign_put_object

router = APIRouter(prefix="/uploads", tags=["uploads"])

@router.post("/presign", response_model=PresignOut)
def presign(payload: PresignIn):
    upload_url, public_url = presign_put_object(payload.filename)
    return PresignOut(upload_url=upload_url, public_url=public_url)
