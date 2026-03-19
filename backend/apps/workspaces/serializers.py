from rest_framework import serializers

from apps.accounts.serializers import UserSerializer

from .models import ActivityLog, Board, Column, Comment, Label, Task, Workspace, WorkspaceInvite, WorkspaceMembership


class WorkspaceMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = WorkspaceMembership
        fields = ("id", "user", "role", "created_at")


class WorkspaceSerializer(serializers.ModelSerializer):
    memberships = WorkspaceMembershipSerializer(many=True, read_only=True)

    class Meta:
        model = Workspace
        fields = ("id", "name", "owner", "created_at", "memberships")
        read_only_fields = ("owner", "created_at")


class BoardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Board
        fields = ("id", "workspace", "name", "created_by", "created_at")
        read_only_fields = ("created_by", "created_at")


class ColumnSerializer(serializers.ModelSerializer):
    class Meta:
        model = Column
        fields = ("id", "board", "name", "position")


class TaskSerializer(serializers.ModelSerializer):
    labels = serializers.PrimaryKeyRelatedField(many=True, queryset=Label.objects.all(), required=False)

    def validate(self, attrs):
        board = attrs.get("board") or getattr(self.instance, "board", None)
        column = attrs.get("column") or getattr(self.instance, "column", None)
        if board and column and column.board_id != board.id:
            raise serializers.ValidationError("Column must belong to the selected board.")
        labels = attrs.get("labels")
        if board and labels:
            workspace_id = board.workspace_id
            for label in labels:
                if label.workspace_id != workspace_id:
                    raise serializers.ValidationError("All labels must belong to the same workspace as the task board.")
        return attrs

    class Meta:
        model = Task
        fields = (
            "id",
            "board",
            "column",
            "title",
            "description",
            "assignee",
            "created_by",
            "due_date",
            "priority",
            "is_completed",
            "labels",
            "position",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("created_by", "created_at", "updated_at")


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "task", "author", "body", "created_at")
        read_only_fields = ("author", "created_at")


class BoardDetailSerializer(BoardSerializer):
    columns = ColumnSerializer(many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)
    labels = serializers.SerializerMethodField()

    class Meta(BoardSerializer.Meta):
        fields = BoardSerializer.Meta.fields + ("columns", "tasks", "labels")

    def get_labels(self, obj):
        labels = Label.objects.filter(workspace_id=obj.workspace_id)
        return LabelSerializer(labels, many=True).data


class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = ("id", "workspace", "name", "color", "created_at")
        read_only_fields = ("created_at",)


class WorkspaceInviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceInvite
        fields = (
            "id",
            "workspace",
            "email",
            "role",
            "token",
            "status",
            "invited_by",
            "expires_at",
            "accepted_at",
            "created_at",
        )
        read_only_fields = ("token", "status", "invited_by", "accepted_at", "created_at")


class ActivityLogSerializer(serializers.ModelSerializer):
    actor = UserSerializer(read_only=True)

    class Meta:
        model = ActivityLog
        fields = ("id", "workspace", "actor", "verb", "object_type", "object_id", "metadata", "created_at")
        read_only_fields = fields
