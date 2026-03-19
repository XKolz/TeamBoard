from apps.workspaces.models import ActivityLog, WorkspaceMembership


def test_owner_can_create_workspace(auth_client):
    res = auth_client.post("/api/workspaces/", {"name": "Team X"}, format="json")
    assert res.status_code == 201
    workspace_id = res.data["id"]
    assert WorkspaceMembership.objects.filter(workspace_id=workspace_id, role=WorkspaceMembership.Role.OWNER).exists()


def test_member_cannot_create_board(api_client, workspace, member_user):
    WorkspaceMembership.objects.create(
        workspace=workspace,
        user=member_user,
        role=WorkspaceMembership.Role.MEMBER,
    )
    api_client.force_authenticate(user=member_user)

    res = api_client.post("/api/boards/", {"name": "Member Board", "workspace": workspace.id}, format="json")
    assert res.status_code == 403


def test_task_create_writes_activity_log(auth_client, workspace):
    board_res = auth_client.post("/api/boards/", {"name": "Board A", "workspace": workspace.id}, format="json")
    assert board_res.status_code == 201

    columns_res = auth_client.get(f"/api/columns/?board={board_res.data['id']}")
    assert columns_res.status_code == 200
    column_id = columns_res.data["results"][0]["id"]

    task_res = auth_client.post(
        "/api/tasks/",
        {"board": board_res.data["id"], "column": column_id, "title": "Task A", "priority": "medium"},
        format="json",
    )
    assert task_res.status_code == 201
    assert ActivityLog.objects.filter(object_type="task", object_id=task_res.data["id"]).exists()
