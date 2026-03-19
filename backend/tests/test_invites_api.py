from apps.workspaces.models import WorkspaceInvite, WorkspaceMembership


def test_invite_accept_flow(api_client, workspace, user, member_user):
    api_client.force_authenticate(user=user)
    create_res = api_client.post(
        "/api/invites/",
        {"workspace": workspace.id, "email": member_user.email, "role": WorkspaceMembership.Role.MEMBER},
        format="json",
    )
    assert create_res.status_code == 201

    invite_id = create_res.data["id"]

    api_client.force_authenticate(user=member_user)
    accept_res = api_client.post(f"/api/invites/{invite_id}/accept/", {}, format="json")
    assert accept_res.status_code == 200

    invite = WorkspaceInvite.objects.get(id=invite_id)
    assert invite.status == WorkspaceInvite.Status.ACCEPTED
    assert WorkspaceMembership.objects.filter(workspace=workspace, user=member_user).exists()
