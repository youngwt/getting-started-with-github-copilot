from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

BASE_ACTIVITIES = deepcopy(activities)
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(deepcopy(BASE_ACTIVITIES))
    yield
    activities.clear()
    activities.update(deepcopy(BASE_ACTIVITIES))


def test_root_redirects_to_static_frontend():
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_seed_data():
    response = client.get("/activities")

    assert response.status_code == 200
    payload = response.json()

    assert "Chess Club" in payload
    assert payload["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]
    assert payload["Soccer Team"]["participants"] == []


def test_signup_adds_participant_and_duplicate_signup_is_rejected():
    signup_response = client.post(
        "/activities/Soccer Team/signup",
        params={"email": "student@mergington.edu"},
    )

    assert signup_response.status_code == 200
    assert signup_response.json() == {
        "message": "Signed up student@mergington.edu for Soccer Team"
    }
    assert "student@mergington.edu" in activities["Soccer Team"]["participants"]

    duplicate_response = client.post(
        "/activities/Soccer Team/signup",
        params={"email": "student@mergington.edu"},
    )

    assert duplicate_response.status_code == 400
    assert duplicate_response.json() == {
        "detail": "Student is already signed up for this activity"
    }


def test_unregister_removes_signed_up_student_and_rejects_missing_signup():
    unregister_response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "michael@mergington.edu"},
    )

    assert unregister_response.status_code == 200
    assert unregister_response.json() == {
        "message": "Unregistered michael@mergington.edu from Chess Club"
    }
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]

    missing_signup_response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "michael@mergington.edu"},
    )

    assert missing_signup_response.status_code == 400
    assert missing_signup_response.json() == {
        "detail": "Student is not signed up for this activity"
    }
