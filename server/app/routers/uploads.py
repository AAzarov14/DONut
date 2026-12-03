from fastapi import APIRouter, Depends, File, UploadFile

from app.schemas import UploadOut
from app.security import get_current_admin
from app.services.storage import save_upload_image

router = APIRouter(
    prefix="/admin/uploads",
    tags=["admin: uploads"],
    dependencies=[Depends(get_current_admin)],
)


@router.post("/images", response_model=UploadOut)
def upload_image(file: UploadFile = File(...)):
    return UploadOut(url=save_upload_image(file))