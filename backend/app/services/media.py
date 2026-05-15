import base64
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException

from app.db.session import mongo_db


def build_media_url(media_id: str | None) -> str | None:
    if not media_id:
        return None
    return f"/api/media/{media_id}"


async def save_base64_image(image_base64: str, image_mime_type: str) -> str:
    try:
        base64.b64decode(image_base64, validate=True)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid image_base64 payload") from exc

    if not image_mime_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="image_mime_type must start with image/")

    result = await mongo_db.media.insert_one(
        {
            "data": image_base64,
            "mime_type": image_mime_type,
            "created_at": datetime.now(timezone.utc),
        }
    )
    return str(result.inserted_id)


async def get_media_document(media_id: str) -> dict:
    try:
        object_id = ObjectId(media_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Image not found") from exc

    media = await mongo_db.media.find_one({"_id": object_id})
    if not media:
        raise HTTPException(status_code=404, detail="Image not found")
    return media
