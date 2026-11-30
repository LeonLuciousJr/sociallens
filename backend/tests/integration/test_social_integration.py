from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from app.models import Follow, Like
from app.services import user_service


class SocialViewsIntegrationTests(APITestCase):
    def setUp(self):
        self.like_url = reverse("like-post")
        self.follow_url = reverse("follow-user")
        self.posts_url = reverse("list-create-post")

        self.alice = user_service.register_user(
            email="alice@example.com",
            display_name="Alice",
            password="test-password",
        )
        self.bob = user_service.register_user(
            email="bob@example.com",
            display_name="Bob",
            password="test-password",
        )

        # Create a real post owned by Alice for the like tests.
        self.client.force_authenticate(user=self.alice)
        post_response = self.client.post(
            self.posts_url,
            {
                "title": "Post to like",
                "body": "A real post in the test database.",
                "mediaType": "TEXT",
                "caption": "",
            },
            format="json",
        )
        self.assertEqual(post_response.status_code, status.HTTP_201_CREATED)
        self.post_id = post_response.data["id"]

    # --- /api/like -------------------------------------------------------

    def test_like_post_creates_once_then_is_idempotent(self):
        self.client.force_authenticate(user=self.bob)

        first_like = self.client.post(self.like_url, {"postId": self.post_id}, format="json")
        self.assertEqual(first_like.status_code, status.HTTP_201_CREATED)
        self.assertEqual(first_like.data, {"liked": True, "created": True})

        duplicate_like = self.client.post(self.like_url, {"postId": self.post_id}, format="json")
        self.assertEqual(duplicate_like.status_code, status.HTTP_200_OK)
        self.assertEqual(duplicate_like.data, {"liked": True, "created": False})

        self.assertEqual(Like.objects.filter(user=self.bob, post_id=self.post_id).count(), 1)

    def test_delete_like_removes_relationship_and_is_idempotent(self):
        self.client.force_authenticate(user=self.bob)
        self.client.post(self.like_url, {"postId": self.post_id}, format="json")

        removed = self.client.delete(self.like_url, {"postId": self.post_id}, format="json")
        self.assertEqual(removed.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Like.objects.filter(user=self.bob, post_id=self.post_id).exists())

        repeat_removed = self.client.delete(self.like_url, {"postId": self.post_id}, format="json")
        self.assertEqual(repeat_removed.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_like_when_never_liked_returns_no_content(self):
        self.client.force_authenticate(user=self.bob)

        response = self.client.delete(self.like_url, {"postId": self.post_id}, format="json")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_like_can_be_recreated_after_removal(self):
        self.client.force_authenticate(user=self.bob)
        self.client.post(self.like_url, {"postId": self.post_id}, format="json")
        self.client.delete(self.like_url, {"postId": self.post_id}, format="json")

        like_again = self.client.post(self.like_url, {"postId": self.post_id}, format="json")

        self.assertEqual(like_again.status_code, status.HTTP_201_CREATED)
        self.assertEqual(like_again.data, {"liked": True, "created": True})

    # --- /api/follow -----------------------------------------------------

    def test_follow_creates_once_then_is_idempotent(self):
        self.client.force_authenticate(user=self.alice)

        first_follow = self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json")
        self.assertEqual(first_follow.status_code, status.HTTP_201_CREATED)
        self.assertEqual(first_follow.data, {"followed": True, "created": True})

        duplicate_follow = self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json")
        self.assertEqual(duplicate_follow.status_code, status.HTTP_200_OK)
        self.assertEqual(duplicate_follow.data, {"followed": True, "created": False})

        self.assertEqual(
            Follow.objects.filter(from_user=self.alice, to_user=self.bob).count(), 1
        )

    def test_delete_follow_removes_relationship_and_is_idempotent(self):
        self.client.force_authenticate(user=self.alice)
        self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json")

        removed = self.client.delete(self.follow_url, {"authorId": self.bob.pk}, format="json")
        self.assertEqual(removed.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Follow.objects.filter(from_user=self.alice, to_user=self.bob).exists())

        repeat_removed = self.client.delete(self.follow_url, {"authorId": self.bob.pk}, format="json")
        self.assertEqual(repeat_removed.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_follow_when_not_following_returns_no_content(self):
        self.client.force_authenticate(user=self.alice)

        response = self.client.delete(self.follow_url, {"authorId": self.bob.pk}, format="json")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_follow_can_be_recreated_after_removal(self):
        self.client.force_authenticate(user=self.alice)
        self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json")
        self.client.delete(self.follow_url, {"authorId": self.bob.pk}, format="json")

        follow_again = self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json")

        self.assertEqual(follow_again.status_code, status.HTTP_201_CREATED)
        self.assertEqual(follow_again.data, {"followed": True, "created": True})

    # --- removed endpoints and auth --------------------------------------

    def test_legacy_unlike_and_unfollow_paths_are_gone(self):
        self.client.force_authenticate(user=self.bob)

        unlike = self.client.delete(
            self.like_url.replace("/like", "/unlike"), {"postId": self.post_id}, format="json"
        )
        unfollow = self.client.delete(
            self.follow_url.replace("/follow", "/unfollow"),
            {"authorId": self.alice.pk},
            format="json",
        )

        self.assertEqual(unlike.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(unfollow.status_code, status.HTTP_404_NOT_FOUND)

    def test_social_endpoints_require_authentication(self):
        self.client.force_authenticate(user=None)

        requests = [
            lambda: self.client.post(self.like_url, {"postId": self.post_id}, format="json"),
            lambda: self.client.delete(self.like_url, {"postId": self.post_id}, format="json"),
            lambda: self.client.post(self.follow_url, {"authorId": self.bob.pk}, format="json"),
            lambda: self.client.delete(self.follow_url, {"authorId": self.bob.pk}, format="json"),
        ]

        for make_request in requests:
            with self.subTest():
                response = make_request()
                self.assertIn(
                    response.status_code,
                    (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
                )

    # --- viewer flags on the post list -----------------------------------

    def _post_for_viewer(self, user):
        if user is None:
            self.client.force_authenticate(user=None)
        else:
            self.client.force_authenticate(user=user)
        response = self.client.get(self.posts_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return next(p for p in response.data["results"] if p["id"] == self.post_id)

    def test_post_list_reports_viewer_like_and_follow_state(self):
        self.client.force_authenticate(user=self.bob)
        self.client.post(self.like_url, {"postId": self.post_id}, format="json")
        self.client.post(self.follow_url, {"authorId": self.alice.pk}, format="json")

        bob_view = self._post_for_viewer(self.bob)

        self.assertTrue(bob_view["likedByMe"])
        self.assertTrue(bob_view["followingAuthor"])
        # "likes" serializes the related Like rows as a list; one like means one entry.
        self.assertEqual(len(bob_view["likes"]), 1)

    def test_post_list_flags_are_false_after_removal_and_for_other_viewers(self):
        self.client.force_authenticate(user=self.bob)
        self.client.post(self.like_url, {"postId": self.post_id}, format="json")
        self.client.delete(self.like_url, {"postId": self.post_id}, format="json")

        bob_view = self._post_for_viewer(self.bob)
        author_view = self._post_for_viewer(self.alice)
        anonymous_view = self._post_for_viewer(None)

        self.assertFalse(bob_view["likedByMe"])
        self.assertFalse(bob_view["followingAuthor"])
        self.assertFalse(author_view["likedByMe"])
        self.assertFalse(author_view["followingAuthor"])
        self.assertFalse(anonymous_view["likedByMe"])
        self.assertFalse(anonymous_view["followingAuthor"])
