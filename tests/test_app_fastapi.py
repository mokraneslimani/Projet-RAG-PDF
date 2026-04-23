from fastapi.testclient import TestClient

from app_fastapi import app


client = TestClient(app)


def test_home_returns_200():
    response = client.get("/")

    assert response.status_code == 200


def test_ask_with_missing_pdf_shows_error():
    response = client.post(
        "/ask",
        data={
            "pdf_path": "missing.pdf",
            "question": "Quelle est la reponse ?",
            "show_chunks": "on",
        },
    )

    assert response.status_code == 200
    assert "PDF introuvable" in response.text
