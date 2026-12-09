from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


def test_unregister_removes_participant(monkeypatch):
    activity = dict(activities["Chess Club"])
    activity["participants"] = ["student@mergington.edu"]
    monkeypatch.setitem(activities, "Chess Club", activity)

    response = client.delete(
        "/activities/Chess%20Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@mergington.edu from Chess Club"
    }
    assert activity["participants"] == []


def test_unregister_returns_404_for_missing_activity_or_participant():
    missing_activity = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@mergington.edu"},
    )
    missing_participant = client.delete(
        "/activities/Chess%20Club/signup",
        params={"email": "not-signed-up@mergington.edu"},
    )

    assert missing_activity.status_code == 404
    assert missing_activity.json()["detail"] == "Activity not found"
    assert missing_participant.status_code == 404
    assert (
        missing_participant.json()["detail"]
        == "Student is not signed up for this activity"
    )
