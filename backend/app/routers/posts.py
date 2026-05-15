from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Comment, Like, Post, User
from app.schemas.common import CommentCreate, CommentOut, PostCreate, PostOut
from app.services.deps import get_current_user
from app.services.feed_cache import get_cached_feed, invalidate_feed_cache, set_cached_feed
from app.services.media import build_media_url, save_base64_image
from app.services.notifications import create_notification

router = APIRouter(tags=["posts"])


async def _post_to_out(db: AsyncSession, post: Post) -> PostOut:
    likes = await db.execute(select(func.count(Like.id)).where(Like.post_id == post.id))
    author_result = await db.execute(select(User).where(User.id == post.author_id))
    author = author_result.scalar_one()
    return PostOut(
        id=post.id,
        author_id=post.author_id,
        author_username=author.username,
        author_profile_image_url=build_media_url(author.profile_photo_id),
        content=post.content,
        image_url=build_media_url(post.image_id),
        created_at=post.created_at,
        likes_count=likes.scalar_one(),
    )


@router.post("/posts", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if bool(payload.image_base64) != bool(payload.image_mime_type):
        raise HTTPException(
            status_code=400,
            detail="image_base64 and image_mime_type must be provided together",
        )
    image_id = None
    if payload.image_base64 and payload.image_mime_type:
        image_id = await save_base64_image(payload.image_base64, payload.image_mime_type)
    post = Post(author_id=current_user.id, content=payload.content, image_id=image_id)
    db.add(post)
    await db.commit()
    await db.refresh(post)
    await invalidate_feed_cache()
    return await _post_to_out(db, post)


@router.get("/posts", response_model=list[PostOut])
async def list_posts(db: AsyncSession = Depends(get_db)):
    cached = await get_cached_feed()
    if cached is not None:
        try:
            return [PostOut(**item) for item in cached]
        except Exception:
            await invalidate_feed_cache()

    result = await db.execute(select(Post).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    output = [await _post_to_out(db, post) for post in posts]
    await set_cached_feed([item.model_dump(mode="json") for item in output])
    return output


@router.get("/posts/{post_id}", response_model=PostOut)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return await _post_to_out(db, post)


@router.get("/users/{user_id}/posts", response_model=list[PostOut])
async def get_user_posts(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.author_id == user_id).order_by(Post.created_at.desc()))
    return [await _post_to_out(db, post) for post in result.scalars().all()]


@router.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="No permission to delete this post")
    await db.delete(post)
    await db.commit()
    await invalidate_feed_cache()
    return {"message": "Post deleted"}


@router.post("/posts/{post_id}/like")
async def like_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post_result = await db.execute(select(Post).where(Post.id == post_id))
    post = post_result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    existing = await db.execute(
        select(Like).where(Like.post_id == post_id, Like.user_id == current_user.id)
    )
    if existing.scalar_one_or_none():
        return {"message": "Already liked"}

    db.add(Like(post_id=post_id, user_id=current_user.id))
    await db.commit()
    await invalidate_feed_cache()
    await create_notification(
        user_id=post.author_id,
        actor_id=current_user.id,
        notification_type="like",
        post_id=post_id,
    )
    return {"message": "Liked"}


@router.delete("/posts/{post_id}/like")
async def unlike_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Like).where(Like.post_id == post_id, Like.user_id == current_user.id)
    )
    like = result.scalar_one_or_none()
    if not like:
        return {"message": "Not liked"}
    await db.delete(like)
    await db.commit()
    await invalidate_feed_cache()
    return {"message": "Like removed"}


@router.post("/posts/{post_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
async def create_comment(
    post_id: int,
    payload: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post_result = await db.execute(select(Post).where(Post.id == post_id))
    post = post_result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    comment = Comment(post_id=post_id, author_id=current_user.id, content=payload.content)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    await create_notification(
        user_id=post.author_id,
        actor_id=current_user.id,
        notification_type="comment",
        post_id=post_id,
    )
    return CommentOut(
        id=comment.id,
        post_id=comment.post_id,
        author_id=comment.author_id,
        author_username=current_user.username,
        content=comment.content,
        created_at=comment.created_at,
    )


@router.get("/posts/{post_id}/comments", response_model=list[CommentOut])
async def list_comments(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Comment, User)
        .join(User, User.id == Comment.author_id)
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at.desc())
    )
    comments: list[CommentOut] = []
    for comment, user in result.all():
        comments.append(
            CommentOut(
                id=comment.id,
                post_id=comment.post_id,
                author_id=comment.author_id,
                author_username=user.username,
                content=comment.content,
                created_at=comment.created_at,
            )
        )
    return comments


@router.delete("/comments/{comment_id}")
async def delete_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="No permission to delete this comment")
    await db.execute(delete(Comment).where(Comment.id == comment_id))
    await db.commit()
    return {"message": "Comment deleted"}
