from django.contrib import admin

from .models import ActivityLog, Board, Column, Comment, Label, Task, Workspace, WorkspaceInvite, WorkspaceMembership

admin.site.register(Workspace)
admin.site.register(WorkspaceMembership)
admin.site.register(Board)
admin.site.register(Column)
admin.site.register(Task)
admin.site.register(Comment)
admin.site.register(Label)
admin.site.register(WorkspaceInvite)
admin.site.register(ActivityLog)
