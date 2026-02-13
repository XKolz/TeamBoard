from django.contrib import admin

from .models import Board, Column, Comment, Task, Workspace, WorkspaceMembership

admin.site.register(Workspace)
admin.site.register(WorkspaceMembership)
admin.site.register(Board)
admin.site.register(Column)
admin.site.register(Task)
admin.site.register(Comment)
