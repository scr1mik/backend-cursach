from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db, mongo_db
from app.models import User
from app.schemas.common import NotificationOut
from app.services.deps import get_current_user

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
async def get_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notifications: list[NotificationOut] = []
    raw_items: list[dict] = []
    cursor = (
        mongo_db.notifications.find({"user_id": current_user.id}).sort("created_at", -1).limit(100)
    )
    async for item in cursor:
        raw_items.append(item)

    actor_ids = {item["actor_id"] for item in raw_items}
    usernames_by_id: dict[int, str] = {}
    if actor_ids:
        result = await db.execute(select(User.id, User.username).where(User.id.in_(actor_ids)))
        usernames_by_id = {user_id: username for user_id, username in result.all()}

    for item in raw_items:
        notifications.append(
            NotificationOut(
                id=str(item["_id"]),
                user_id=item["user_id"],
                actor_id=item["actor_id"],
                actor_username=usernames_by_id.get(item["actor_id"]),
                type=item["type"],
                post_id=item.get("post_id"),
                created_at=item["created_at"],
            )
        )
    return notifications
