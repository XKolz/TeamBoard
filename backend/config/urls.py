from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.views import LoginView, RefreshView, RegisterView
from apps.workspaces.views import (
    ActivityLogViewSet,
    BoardViewSet,
    ColumnViewSet,
    CommentViewSet,
    LabelViewSet,
    TaskViewSet,
    WorkspaceInviteViewSet,
    WorkspaceViewSet,
)
from config.health import health_view, readiness_view

router = DefaultRouter()
router.register(r"workspaces", WorkspaceViewSet, basename="workspace")
router.register(r"boards", BoardViewSet, basename="board")
router.register(r"columns", ColumnViewSet, basename="column")
router.register(r"tasks", TaskViewSet, basename="task")
router.register(r"comments", CommentViewSet, basename="comment")
router.register(r"labels", LabelViewSet, basename="label")
router.register(r"invites", WorkspaceInviteViewSet, basename="invite")
router.register(r"activity-logs", ActivityLogViewSet, basename="activity-log")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_view, name="health"),
    path("ready/", readiness_view, name="readiness"),
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", LoginView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", RefreshView.as_view(), name="token_refresh"),
    path("api/", include(router.urls)),
    path("api/v1/auth/register/", RegisterView.as_view(), name="v1-register"),
    path("api/v1/auth/login/", LoginView.as_view(), name="v1-token_obtain_pair"),
    path("api/v1/auth/refresh/", RefreshView.as_view(), name="v1-token_refresh"),
    path("api/v1/", include(router.urls)),
]
