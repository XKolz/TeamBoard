from rest_framework import permissions

from .models import Board, Comment, Task, Workspace, WorkspaceMembership


def resolve_workspace(obj):
    workspace = getattr(obj, "workspace", None)
    if workspace is None and hasattr(obj, "board"):
        workspace = obj.board.workspace
    if workspace is None and hasattr(obj, "task"):
        workspace = obj.task.board.workspace
    if workspace is None and hasattr(obj, "column"):
        workspace = obj.column.board.workspace
    return workspace


def resolve_workspace_from_request(request):
    workspace_id = request.data.get("workspace")
    board_id = request.data.get("board")
    task_id = request.data.get("task")

    if workspace_id:
        return Workspace.objects.filter(id=workspace_id).first()
    if board_id:
        board = Board.objects.select_related("workspace").filter(id=board_id).first()
        return board.workspace if board else None
    if task_id:
        task = Task.objects.select_related("board__workspace").filter(id=task_id).first()
        return task.board.workspace if task else None
    return None


class IsWorkspaceMember(permissions.BasePermission):
    def has_permission(self, request, view):
        if view.action != "create":
            return True
        workspace = resolve_workspace_from_request(request)
        if workspace is None:
            return False
        return WorkspaceMembership.objects.filter(workspace=workspace, user=request.user).exists()

    def has_object_permission(self, request, view, obj):
        workspace = resolve_workspace(obj)
        if workspace is None:
            return False
        return WorkspaceMembership.objects.filter(workspace=workspace, user=request.user).exists()


class IsWorkspaceAdminOrOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        if view.action != "create":
            return True
        workspace = resolve_workspace_from_request(request)
        if workspace is None:
            return False
        return WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=request.user,
            role__in=[WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN],
        ).exists()

    def has_object_permission(self, request, view, obj):
        workspace = resolve_workspace(obj)
        if workspace is None:
            return False
        return WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=request.user,
            role__in=[WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN],
        ).exists()


class IsWorkspaceOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        workspace = resolve_workspace(obj)
        if workspace is None:
            return False
        return WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=request.user,
            role=WorkspaceMembership.Role.OWNER,
        ).exists()
