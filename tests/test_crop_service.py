import base64

from src.crop_service import InfraiClient, choose_variants


def test_upload_encodes_image_bytes_as_base64(tmp_path, monkeypatch):
    image = tmp_path / "cover.png"
    image.write_bytes(b"\x89PNG\r\n\x1a\n")
    client = InfraiClient(api_key="test")
    requests = []

    def fake_post(path, payload):
        requests.append((path, payload))
        return {"image": "uploaded-image"}

    monkeypatch.setattr(client, "_post", fake_post)

    assert client.upload(str(image)) == "uploaded-image"
    assert requests == [
        (
            "/v1/image/upload",
            {
                "file": base64.b64encode(image.read_bytes()).decode("ascii"),
                "filename": "cover.png",
            },
        )
    ]


def test_mobile_first_courses_get_portrait_and_square_assets():
    variants = choose_variants("mobile-first")

    assert [variant.name for variant in variants] == ["mobile_banner", "social_preview"]
    assert [variant.aspect for variant in variants] == ["9:16", "1:1"]


def test_standard_courses_keep_all_delivery_surfaces():
    assert [variant.name for variant in choose_variants("standard")] == [
        "course_card",
        "mobile_banner",
        "social_preview",
    ]
