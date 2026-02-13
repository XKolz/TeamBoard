from django.db.models import Max
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets

from .models import Board, Column, Comment, Task, Workspace, WorkspaceMembership
from .permissions import IsWorkspaceAdminOrOwner, IsWorkspaceMember, IsWorkspaceOwner
from .serializers import (
    BoardDetailSerializer,
    BoardSerializer,
    ColumnSerializer,
    CommentSerializer,
    TaskSerializer,
    WorkspaceSerializer,
)
from .tasks import send_task_notification_email


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["name"]
    ordering_fields = ["created_at", "name"]

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsWorkspaceOwner()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return Workspace.objects.filter(members=self.request.user).distinct().order_by("-created_at")

    def perform_create(self, serializer):
        workspace = serializer.save(owner=self.request.user)
        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=self.request.user,
            role=WorkspaceMembership.Role.OWNER,
        )


class BoardViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["workspace"]
    ordering_fields = ["created_at", "name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsWorkspaceAdminOrOwner()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return Board.objects.filter(workspace__members=self.request.user).distinct().order_by("-created_at")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return BoardDetailSerializer
        return BoardSerializer

    def perform_create(self, serializer):
        board = serializer.save(created_by=self.request.user)
        if board.columns.count() == 0:
            Column.objects.bulk_create(
                [
                    Column(board=board, name="To Do", position=1),
                    Column(board=board, name="In Progress", position=2),
                    Column(board=board, name="Done", position=3),
                ]
            )


class ColumnViewSet(viewsets.ModelViewSet):
    serializer_class = ColumnSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["board"]
    ordering_fields = ["position", "id"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsWorkspaceAdminOrOwner()]
        return [permissions.IsAuthenticated(), IsWorkspaceMember()]

    def get_queryset(self):
        return Column.objects.filter(board__workspace__members=self.request.user).distinct()


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsWorkspaceMember]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["board", "column", "assignee", "priority", "due_date"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "due_date", "priority", "position"]

    def get_queryset(self):
        return Task.objects.filter(board__workspace__members=self.request.user).select_related(
            "board", "column", "assignee", "created_by"
        )

    def perform_create(self, serializer):
        column = serializer.validated_data["column"]
        max_position = Task.objects.filter(column=column).aggregate(max_pos=Max("position"))["max_pos"] or 0
        task = serializer.save(created_by=self.request.user, position=max_position + 1)

        if task.assignee and task.assignee.email:
            send_task_notification_email.delay(task.assignee.email, task.title)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated, IsWorkspaceMember]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["task"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return Comment.objects.filter(task__board__workspace__members=self.request.user).select_related("author", "task")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
