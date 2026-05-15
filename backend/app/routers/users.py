from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Follow, User
from app.schemas.common import FollowOut, ProfilePhotoUpdate, UserOut, UserUpdate
from app.services.deps import get_current_user
from app.services.feed_cache import invalidate_feed_cache
from app.services.media import build_media_url, save_base64_image
from app.services.notifications import create_notification

router = APIRouter(tags=["users"])


async def _follow_target_user(
    target_user: User,
    db: AsyncSession,
    current_user: User,
):
    if target_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot follow yourself")

    existing = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id, Follow.following_id == target_user.id
        )
    )
    if existing.scalar_one_or_none():
        return {"message": "Already following"}

    db.add(Follow(follower_id=current_user.id, following_id=target_user.id))
    await db.commit()
    await create_notification(user_id=target_user.id, actor_id=current_user.id, notification_type="follow")
    return {"message": "Followed successfully"}


@router.get("/users/{user_id}", response_model=UserOut)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserOut(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        bio=user.bio,
        profile_image_url=build_media_url(user.profile_photo_id),
        created_at=user.created_at,
    )


@router.put("/users/me", response_model=UserOut)
async def update_me(
    payload: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.full_name = payload.full_name
    current_user.bio = payload.bio
    await db.commit()
    await db.refresh(current_user)
    return UserOut(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        bio=current_user.bio,
        profile_image_url=build_media_url(current_user.profile_photo_id),
        created_at=current_user.created_at,
    )


@router.post("/users/me/photo")
async def upload_profile_photo(
    payload: ProfilePhotoUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    media_id = await save_base64_image(payload.image_base64, payload.image_mime_type)
    current_user.profile_photo_id = media_id
    await db.commit()
    await invalidate_feed_cache()
    return {"message": "Profile photo updated", "profile_image_url": build_media_url(media_id)}


@router.post("/users/{user_id}/follow")
async def follow_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = await db.execute(select(User).where(User.id == user_id))
    target_user = target.scalar_one_or_none()
    if not target_user:
        raise HTTPException(status_code=404, detail="Target user not found")
    return await _follow_target_user(target_user, db, current_user)


@router.post("/users/by-username/{username}/follow")
async def follow_user_by_username(
    username: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = await db.execute(select(User).where(User.username == username))
    target_user = target.scalar_one_or_none()
    if not target_user:
        raise HTTPException(status_code=404, detail="Target user not found")
    return await _follow_target_user(target_user, db, current_user)


@router.delete("/users/{user_id}/follow")
async def unfollow_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id, Follow.following_id == user_id
        )
    )
    follow = result.scalar_one_or_none()
    if not follow:
        return {"message": "Not following"}
    await db.delete(follow)
    await db.commit()
    return {"message": "Unfollowed successfully"}


@router.get("/users/{user_id}/followers", response_model=list[FollowOut])
async def list_followers(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).join(Follow, Follow.follower_id == User.id).where(Follow.following_id == user_id)
    )
    return result.scalars().all()


@router.get("/users/{user_id}/following", response_model=list[FollowOut])
async def list_following(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).join(Follow, Follow.following_id == User.id).where(Follow.follower_id == user_id)
    )
    return result.scalars().all()
