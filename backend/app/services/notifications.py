from datetime import datetime, timezone

from app.db.session import mongo_db


async def create_notification(
    user_id: int,
    actor_id: int,
    notification_type: str,
    post_id: int | None = None,
) -> None:
    if user_id == actor_id:
        return
    await mongo_db.notifications.insert_one(
        {
            "user_id": user_id,
            "actor_id": actor_id,
            "type": notification_type,
            "post_id": post_id,
            "created_at": datetime.now(timezone.utc),
        }
    )
