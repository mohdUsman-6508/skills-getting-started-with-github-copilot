from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

import src.app as app_module

client = TestClient(app_module.app)


def activity_signup_path(activity_name):
    return f"/activities/{quote(activity_name, safe='')}/signup"


@pytest.fixture
def isolated_activities(monkeypatch):
    activities_copy = {
        name: {**activity, "participants": list(activity["participants"])}
        for name, activity in app_module.activities.items()
    }
    monkeypatch.setattr(app_module, "activities", activities_copy)
    return activities_copy


def test_get_activities_returns_activity_data(isolated_activities):
    # Arrange
    expected_activities = isolated_activities

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(isolated_activities):
    # Arrange
    activity_name = "Chess Club"
    email = "new-student@mergington.edu"

    # Act
    response = client.post(
        activity_signup_path(activity_name),
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in isolated_activities[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(isolated_activities):
    # Arrange
    activity_name = "Chess Club"
    email = isolated_activities[activity_name]["participants"][0]
    original_participants = list(isolated_activities[activity_name]["participants"])

    # Act
    response = client.post(
        activity_signup_path(activity_name),
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert isolated_activities[activity_name]["participants"] == original_participants


def test_signup_rejects_unknown_activity(isolated_activities):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = client.post(
        activity_signup_path(activity_name),
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(isolated_activities):
    # Arrange
    activity_name = "Chess Club"
    email = "student@mergington.edu"
    isolated_activities[activity_name]["participants"].append(email)

    # Act
    response = client.delete(
        activity_signup_path(activity_name),
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity_name}"}
    assert email not in isolated_activities[activity_name]["participants"]


def test_unregister_rejects_unknown_activity():
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = client.delete(
        activity_signup_path(activity_name),
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_unregistered_participant(isolated_activities):
    # Arrange
    activity_name = "Chess Club"
    email = "not-signed-up@mergington.edu"

    # Act
    response = client.delete(
        activity_signup_path(activity_name),
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
