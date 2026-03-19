from datetime import timedelta

from django.db.models import Max
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import ActivityLog, Board, Column, Comment, Label, Task, Workspace, WorkspaceInvite, WorkspaceMembership
from .permissions import IsWorkspaceAdminOrOwner, IsWorkspaceMember, IsWorkspaceOwner
from .serializers import (
    ActivityLogSerializer,
    BoardDetailSerializer,
    BoardSerializer,
    ColumnSerializer,
    CommentSerializer,
    LabelSerializer,
    TaskSerializer,
    WorkspaceInviteSerializer,
    WorkspaceSerializer,
)
from .tasks import send_task_notification_email, send_workspace_invite_email


def log_activity(*, workspace, actor, verb, object_type, object_id=None, metadata=None):
    ActivityLog.objects.create(
        workspace=workspace,
        actor=actor,
        verb=verb,
        object_type=object_type,
        object_id=object_id,
        metadata=metadata or {},
    )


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
        log_activity(
            workspace=workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.CREATED,
            object_type="workspace",
            object_id=workspace.id,
            metadata={"name": workspace.name},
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
        log_activity(
            workspace=board.workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.CREATED,
            object_type="board",
            object_id=board.id,
            metadata={"name": board.name},
        )

    def perform_update(self, serializer):
        board = serializer.save()
        log_activity(
            workspace=board.workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.UPDATED,
            object_type="board",
            object_id=board.id,
            metadata={"name": board.name},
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
    filterset_fields = ["board", "column", "assignee", "priority", "due_date", "is_completed", "labels"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "due_date", "priority", "position"]

    def get_queryset(self):
        return Task.objects.filter(board__workspace__members=self.request.user).select_related(
            "board", "column", "assignee", "created_by"
        ).prefetch_related("labels")

    def perform_create(self, serializer):
        column = serializer.validated_data["column"]
        max_position = Task.objects.filter(column=column).aggregate(max_pos=Max("position"))["max_pos"] or 0
        task = serializer.save(created_by=self.request.user, position=max_position + 1)

        if task.assignee and task.assignee.email:
            send_task_notification_email.delay(task.assignee.email, task.title)

        log_activity(
            workspace=task.board.workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.CREATED,
            object_type="task",
            object_id=task.id,
            metadata={"title": task.title, "column": task.column_id},
        )

    def perform_update(self, serializer):
        previous_column_id = serializer.instance.column_id
        task = serializer.save()
        verb = ActivityLog.Verb.MOVED if previous_column_id != task.column_id else ActivityLog.Verb.UPDATED
        log_activity(
            workspace=task.board.workspace,
            actor=self.request.user,
            verb=verb,
            object_type="task",
            object_id=task.id,
            metadata={"title": task.title, "from_column": previous_column_id, "to_column": task.column_id},
        )

    def perform_destroy(self, instance):
        workspace = instance.board.workspace
        task_id = instance.id
        title = instance.title
        super().perform_destroy(instance)
        log_activity(
            workspace=workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.DELETED,
            object_type="task",
            object_id=task_id,
            metadata={"title": title},
        )


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated, IsWorkspaceMember]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["task"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return Comment.objects.filter(task__board__workspace__members=self.request.user).select_related("author", "task")

    def perform_create(self, serializer):
        comment = serializer.save(author=self.request.user)
        log_activity(
            workspace=comment.task.board.workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.COMMENTED,
            object_type="comment",
            object_id=comment.id,
            metadata={"task": comment.task_id},
        )


class LabelViewSet(viewsets.ModelViewSet):
    serializer_class = LabelSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["workspace"]
    ordering_fields = ["created_at", "name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsWorkspaceAdminOrOwner()]
        return [permissions.IsAuthenticated(), IsWorkspaceMember()]

    def get_queryset(self):
        return Label.objects.filter(workspace__members=self.request.user)


class WorkspaceInviteViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceInviteSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["workspace", "status", "email"]
    ordering_fields = ["created_at", "expires_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsWorkspaceAdminOrOwner()]
        if self.action == "accept":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsWorkspaceMember()]

    def get_queryset(self):
        return WorkspaceInvite.objects.filter(workspace__members=self.request.user).select_related("workspace", "invited_by")

    def perform_create(self, serializer):
        invite = serializer.save(invited_by=self.request.user, expires_at=timezone.now() + timedelta(days=7))
        send_workspace_invite_email.delay(invite.email, invite.workspace.name, str(invite.token))
        log_activity(
            workspace=invite.workspace,
            actor=self.request.user,
            verb=ActivityLog.Verb.INVITED,
            object_type="workspace_invite",
            object_id=invite.id,
            metadata={"email": invite.email, "role": invite.role},
        )

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        invite = WorkspaceInvite.objects.select_related("workspace").filter(pk=pk).first()
        if not invite:
            return Response({"detail": "Invite not found."}, status=status.HTTP_404_NOT_FOUND)
        invite.mark_expired_if_needed()
        if invite.status != WorkspaceInvite.Status.PENDING:
            return Response({"detail": "Invite is no longer valid."}, status=status.HTTP_400_BAD_REQUEST)

        if request.user.email.lower() != invite.email.lower():
            return Response({"detail": "Invite email does not match current user."}, status=status.HTTP_403_FORBIDDEN)

        membership, _ = WorkspaceMembership.objects.get_or_create(
            workspace=invite.workspace,
            user=request.user,
            defaults={"role": invite.role},
        )
        if membership.role != invite.role:
            membership.role = invite.role
            membership.save(update_fields=["role"])

        invite.status = WorkspaceInvite.Status.ACCEPTED
        invite.accepted_at = timezone.now()
        invite.save(update_fields=["status", "accepted_at"])

        log_activity(
            workspace=invite.workspace,
            actor=request.user,
            verb=ActivityLog.Verb.ACCEPTED_INVITE,
            object_type="workspace_invite",
            object_id=invite.id,
            metadata={"email": invite.email, "role": invite.role},
        )

        return Response({"detail": "Invite accepted."}, status=status.HTTP_200_OK)


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsWorkspaceMember]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["workspace", "verb", "object_type"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return ActivityLog.objects.filter(workspace__members=self.request.user).select_related("actor", "workspace")
