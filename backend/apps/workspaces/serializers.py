from rest_framework import serializers

from apps.accounts.serializers import UserSerializer

from .models import Board, Column, Comment, Task, Workspace, WorkspaceMembership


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
    def validate(self, attrs):
        board = attrs.get("board") or getattr(self.instance, "board", None)
        column = attrs.get("column") or getattr(self.instance, "column", None)
        if board and column and column.board_id != board.id:
            raise serializers.ValidationError("Column must belong to the selected board.")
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

    class Meta(BoardSerializer.Meta):
        fields = BoardSerializer.Meta.fields + ("columns", "tasks")
