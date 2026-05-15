import base64

from fastapi import APIRouter, Response

from app.services.media import get_media_document

router = APIRouter(prefix="/media", tags=["media"])


@router.get("/{media_id}")
async def get_media(media_id: str):
    media = await get_media_document(media_id)
    binary = base64.b64decode(media["data"])
    return Response(content=binary, media_type=media["mime_type"])
