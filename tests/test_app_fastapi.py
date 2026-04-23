from fastapi.testclient import TestClient

from app_fastapi import app


client = TestClient(app)


def test_home_returns_200():
    response = client.get("/")

    assert response.status_code == 200


def test_ask_without_pdf_shows_error():
    response = client.post(
        "/ask",
        data={
            "pdf_path": "",
            "question": "Quelle est la reponse ?",
            "show_chunks": "on",
        },
    )

    assert response.status_code == 200
    assert "Tu dois d'abord uploader un PDF." in response.text
