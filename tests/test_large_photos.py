"""Oversized and very large phone photos must fail politely or be handled cheaply."""
import io
from PIL import Image
from services import imaging


def test_oversized_upload_gets_a_json_error(client, artisan):
    r = client.post("/api/enhance", data={"photo": (io.BytesIO(b"x" * (13 * 1024 * 1024)), "big.jpg")}, content_type="multipart/form-data")
    assert r.status_code == 413
    assert r.is_json and "too large" in r.get_json()["error"]


def test_big_jpeg_is_decoded_at_reduced_size(tmp_path):
    p = tmp_path / "big.jpg"
    Image.new("RGB", (6000, 4000), (120, 90, 60)).save(p, "JPEG", quality=80)
    bgr = imaging.load_image(str(p))
    assert max(bgr.shape[:2]) <= 2000 and min(bgr.shape[:2]) >= 1000


def test_registration_error_keeps_what_was_typed(client):
    client.post("/register", data={"name": "Asha", "phone": "9876543210", "pin": "12", "state": "Punjab", "district": "Ropar", "craft": "pottery"})
    page = client.get("/").get_data(as_text=True)
    assert 'value="Asha"' in page and 'value="Ropar"' in page and "9876543210" in page and "12" not in page.split('name="pin"')[1][:120]


def test_tiny_png_with_huge_dimensions_is_refused_before_decoding(tmp_path):
    import pytest
    p = tmp_path / "bomb.png"
    Image.new("L", (9000, 7000), 200).save(p, "PNG")          # a few KB on disk, 63 million pixels
    with pytest.raises(ValueError):
        imaging.load_image(str(p))
