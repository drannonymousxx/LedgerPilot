from unittest.mock import MagicMock
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth import get_current_user
from app.core.db import get_db
from app.main import app
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User


def test_join_permissions():
    """Verify that public join requests cannot acquire unauthorized memberships."""
    user = User(id=uuid4(), email="join-security@example.com")
    org = Organization(id=uuid4(), name="Synthetic Workspace", invite_code="test-only-invite")
    db = MagicMock()
    query = db.query.return_value.filter.return_value
    db.refresh.side_effect = lambda member: setattr(member, "id", uuid4())
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            url = "/api/v1/auth/join-org"

            response = client.post(url, json={"invite_code_or_id": org.invite_code, "requested_role": "admin"})
            assert response.status_code == 403
            db.query.assert_not_called()

            query.first.side_effect = [None, org]
            response = client.post(url, json={"invite_code_or_id": org.name})
            assert response.status_code == 403
            db.add.assert_not_called()

            query.first.side_effect = [org, None]
            response = client.post(url, json={"invite_code_or_id": org.invite_code})
            assert response.status_code == 200
            assert response.json()["role"] == "accountant"

            inactive = OrganizationMember(
                id=uuid4(), organization_id=org.id, user_id=user.id, role="viewer", status="inactive"
            )
            db.reset_mock()
            query.first.side_effect = [org, inactive]
            response = client.post(url, json={"invite_code_or_id": org.invite_code})
            assert response.status_code == 403
            db.commit.assert_not_called()
            assert inactive.status == "inactive"
    finally:
        app.dependency_overrides.clear()


if __name__ == "__main__":
    test_join_permissions()
