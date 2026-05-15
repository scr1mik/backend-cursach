from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from app.models import Post, User
from app.routers import notifications as notifications_router
from app.routers import posts as posts_router
from app.routers import users as users_router
from app.schemas.common import ProfilePhotoUpdate


class FakeCursor:
    def __init__(self, items):
        self.items = items

    def sort(self, *_args, **_kwargs):
        return self

    def limit(self, *_args, **_kwargs):
        return self

    def __aiter__(self):
        self._iterator = iter(self.items)
        return self

    async def __anext__(self):
        try:
            return next(self._iterator)
        except StopIteration as exc:
            raise StopAsyncIteration from exc


class FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def scalar_one(self):
        return self._value

    def scalar_one_or_none(self):
        return self._value


class NotificationsAndFollowTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.current_user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="secret",
        )

    async def test_notifications_endpoint_returns_actor_username(self):
        db = AsyncMock()
        db.execute.return_value = SimpleNamespace(all=lambda: [(2, "bob")])

        notification_items = [
            {
                "_id": "notif-1",
                "user_id": 1,
                "actor_id": 2,
                "type": "like",
                "post_id": 7,
                "created_at": datetime(2026, 5, 4, 19, 24, 6, tzinfo=timezone.utc),
            }
        ]

        with patch(
            "app.routers.notifications.mongo_db",
            SimpleNamespace(notifications=SimpleNamespace(find=lambda *_args, **_kwargs: FakeCursor(notification_items))),
        ):
            notifications = await notifications_router.get_notifications(db, self.current_user)

        payload = [item.model_dump(mode="json") for item in notifications]
        self.assertEqual(
            payload,
            [
                {
                    "id": "notif-1",
                    "user_id": 1,
                    "actor_id": 2,
                    "actor_username": "bob",
                    "type": "like",
                    "post_id": 7,
                    "created_at": "2026-05-04T19:24:06Z",
                }
            ],
        )

    async def test_follow_by_username_route_uses_username_lookup(self):
        db = SimpleNamespace(
            execute=AsyncMock(
                side_effect=[
                    FakeScalarResult(
                        User(
                            id=2,
                            username="bob",
                            email="bob@example.com",
                            password="secret",
                        )
                    ),
                    FakeScalarResult(None),
                ]
            ),
            add=Mock(),
            commit=AsyncMock(),
        )
        follow_user_by_username = getattr(users_router, "follow_user_by_username", None)
        if follow_user_by_username is None:
            self.fail("follow_user_by_username route is missing")

        with patch("app.routers.users.create_notification", new=AsyncMock()) as create_notification:
            response = await follow_user_by_username("bob", db, self.current_user)

        self.assertEqual(response, {"message": "Followed successfully"})
        added_follow = db.add.call_args.args[0]
        self.assertEqual(added_follow.follower_id, 1)
        self.assertEqual(added_follow.following_id, 2)
        db.commit.assert_awaited_once()
        create_notification.assert_awaited_once_with(
            user_id=2,
            actor_id=1,
            notification_type="follow",
        )

    async def test_post_output_includes_author_profile_image_url(self):
        db = AsyncMock()
        db.execute.side_effect = [
            SimpleNamespace(scalar_one=lambda: 3),
            FakeScalarResult(
                User(
                    id=2,
                    username="bob",
                    email="bob@example.com",
                    password="secret",
                    profile_photo_id="media-42",
                )
            ),
        ]

        post = Post(id=11, author_id=2, content="hello")
        post.created_at = datetime(2026, 5, 6, 12, 0, 0, tzinfo=timezone.utc)

        payload = (await posts_router._post_to_out(db, post)).model_dump(mode="json")
        self.assertEqual(payload["author_profile_image_url"], "/api/media/media-42")
        self.assertEqual(payload["author_username"], "bob")
        self.assertEqual(payload["likes_count"], 3)

    async def test_upload_profile_photo_invalidates_feed_cache(self):
        db = SimpleNamespace(commit=AsyncMock())
        payload = ProfilePhotoUpdate(image_base64="ZmFrZQ==", image_mime_type="image/png")

        with (
            patch("app.routers.users.save_base64_image", new=AsyncMock(return_value="new-media")) as save_base64_image,
            patch("app.routers.users.invalidate_feed_cache", new=AsyncMock()) as invalidate_feed_cache,
        ):
            response = await users_router.upload_profile_photo(payload, db, self.current_user)

        self.assertEqual(self.current_user.profile_photo_id, "new-media")
        self.assertEqual(response["profile_image_url"], "/api/media/new-media")
        save_base64_image.assert_awaited_once_with("ZmFrZQ==", "image/png")
        db.commit.assert_awaited_once()
        invalidate_feed_cache.assert_awaited_once()
