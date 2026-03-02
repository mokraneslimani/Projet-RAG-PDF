from src.processing.pdf_cleaner import (
    detecter_bruit_recurrent,
    limiter_vides,
    filtrer_bruit_pagination,
)


def test_detecter_bruit_recurrent_trouve_les_elements_communs():
    pages_lines = [
        ["HEADER", "", "Body A", "FOOTER"],
        ["HEADER", "Body B", "FOOTER"],
        ["HEADER", "Body C", "FOOTER"],
    ]

    repeated = detecter_bruit_recurrent(pages_lines)

    assert "HEADER" in repeated
    assert "FOOTER" in repeated
    assert "Body A" not in repeated


def test_filtrer_bruit_pagination_supprime_bruit_et_pagination():
    lines = ["HEADER", "", "Page 3", "Texte utile", "12/44", "FOOTER", "", "", "Fin"]
    repeated_noise = {"HEADER", "FOOTER"}

    cleaned = filtrer_bruit_pagination(lines, repeated_noise)

    assert cleaned == ["", "Texte utile", "", "", "Fin"]


def test_limiter_vides_normalise_et_limite_les_blocs_vides():
    text = "A\r\n\r\n\r\nB\r\rC\n\n\n\nD"

    out = limiter_vides(text, max_vides_consecutifs=1)

    assert out == "A\n\nB\n\nC\n\nD"
