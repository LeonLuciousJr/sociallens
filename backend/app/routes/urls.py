from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenRefreshView

from app.routes.auth import LoginView, RegisterView
from app.routes.post_views import PostListCreateView
from app.routes.media_views import ImageUploadView
from app.routes.social_views import LikeView, FollowView



class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


urlpatterns = [
    path("auth/login", LoginView.as_view(), name="login"),
    path("auth/register", RegisterView.as_view(), name="register"),
    path("posts", PostListCreateView.as_view(), name="list-create-post"),
    path("media", ImageUploadView.as_view(), name="media-upload"),
    path("like", LikeView.as_view(), name="like-post"),
    path("follow", FollowView.as_view(), name="follow-user"),
    path("token/refresh", RefreshView.as_view(), name="token_refresh"),
]
