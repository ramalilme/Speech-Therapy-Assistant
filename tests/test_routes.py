import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import io
import flask_app


@pytest.fixture
def client():
    flask_app.app.config["TESTING"] = True

    with flask_app.app.test_client() as test_client:
        yield test_client


def test_homepage_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")


def test_history_page_loads(client):
    response = client.get("/history")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")


def test_dashboard_page_loads(client):
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")


def test_unknown_route_returns_404(client):
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404

def test_home_post_processes_upload_and_displays_result(
    client, tmp_path, monkeypatch
):
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    flask_app.app.config["UPLOAD_FOLDER"] = str(upload_dir)

    saved_results = []

    monkeypatch.setattr(
        flask_app, "transcribe", lambda filepath: "Apple"
    )
    monkeypatch.setattr(
        flask_app, "calculate_score", lambda target, spoken: 100.0
    )
    monkeypatch.setattr(
        flask_app,
        "compare_phonemes",
        lambda target, spoken: ([], [], []),
    )
    monkeypatch.setattr(
        flask_app, "generate_phoneme_feedback", lambda mistakes: []
    )
    monkeypatch.setattr(
        flask_app,
        "save_result",
        lambda target, spoken, score: saved_results.append(
            (target, spoken, score)
        ),
    )

    response = client.post(
        "/",
        data={
            "target": "Apple",
            "audio": (io.BytesIO(b"fake audio bytes"), "practice.wav"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    assert b"Transcription Similarity:" in response.data
    assert b"100.0%" in response.data
    assert saved_results == [("Apple", "Apple", 100.0)]
    assert (upload_dir / "practice.wav").exists()


def test_home_post_rejects_missing_audio(client):
    response = client.post("/", data={"target": "Apple"})

    assert response.status_code == 400


def test_home_post_rejects_invalid_target(client):
    response = client.post(
        "/",
        data={"target": "NotAWord"},
    )

    assert response.status_code == 400


def test_home_post_handles_transcription_failure(
    client, tmp_path, monkeypatch
):
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    flask_app.app.config["UPLOAD_FOLDER"] = str(upload_dir)

    def fail_transcription(filepath):
        raise RuntimeError("Mock transcription failure")

    monkeypatch.setattr(
        flask_app, "transcribe", fail_transcription
    )

    response = client.post(
        "/",
        data={
            "target": "Apple",
            "audio": (io.BytesIO(b"fake audio bytes"), "practice.wav"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 500
    assert b"Audio processing failed" in response.data
