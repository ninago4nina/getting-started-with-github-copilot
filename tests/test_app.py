"""Backend tests for the Mergington High School activities API.

Tests are structured using the AAA (Arrange-Act-Assert) pattern.
"""

import copy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src import app as app_module
from src.app import app


@pytest.fixture(autouse=True)
def reset_activities():
    """Restore the in-memory activities data around each test."""
    original = copy.deepcopy(app_module.activities)
    yield
    app_module.activities.clear()
    app_module.activities.update(original)


client = TestClient(app)


def test_get_activities_returns_all_activities():
    # Arrange: no setup needed, the app starts with seeded activities.
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    activities = response.json()
    assert isinstance(activities, dict)
    assert len(activities) >= 4
    assert "Chess Club" in activities
    assert "Soccer Club" in activities
    for activity in activities.values():
        assert "participants" in activity
        assert "max_participants" in activity


def test_signup_adds_student_to_activity():
    # Arrange
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"
    # Act
    response = client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )
    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]
    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]


def test_signup_duplicate_student_returns_400():
    # Arrange
    activity_name = "Chess Club"
    email = "duplicate@mergington.edu"
    client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )
    # Act
    response = client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )
    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_unknown_activity_returns_404():
    # Arrange
    email = "student@mergington.edu"
    # Act
    response = client.post(
        "/activities/Nonexistent%20Club/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]


def test_unregister_removes_student_from_activity():
    # Arrange
    activity_name = "Chess Club"
    email = "leaving@mergington.edu"
    client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )
    # Act
    response = client.delete(
        f"/activities/{quote(activity_name, safe='')}/unregister",
        params={"email": email},
    )
    # Assert
    assert response.status_code == 200
    activities = client.get("/activities").json()
    assert email not in activities[activity_name]["participants"]


def test_unregister_student_not_signed_up_returns_404():
    # Arrange
    activity_name = "Chess Club"
    email = "never-signed-up@mergington.edu"
    # Act
    response = client.delete(
        f"/activities/{quote(activity_name, safe='')}/unregister",
        params={"email": email},
    )
    # Assert
    assert response.status_code == 404
    assert "not signed up" in response.json()["detail"]
