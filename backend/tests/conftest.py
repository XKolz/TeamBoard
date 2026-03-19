import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.workspaces.models import Workspace, WorkspaceMembership


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    User = get_user_model()
    return User.objects.create_user(email="owner@example.com", username="owner", password="TestPass123!")


@pytest.fixture
def member_user():
    User = get_user_model()
    return User.objects.create_user(email="member@example.com", username="member", password="TestPass123!")


@pytest.fixture
def workspace(user):
    workspace = Workspace.objects.create(name="Workspace A", owner=user)
    WorkspaceMembership.objects.create(workspace=workspace, user=user, role=WorkspaceMembership.Role.OWNER)
    return workspace


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client
