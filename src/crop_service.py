"""Crop course artwork into reusable aspect-ratio variants with Infrai."""

from __future__ import annotations

import base64
import json
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(Exception):
    """An envelope-level rejection returned by Infrai."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class CropVariant:
    name: str
    aspect: str


VARIANTS = (
    CropVariant("course_card", "4:3"),
    CropVariant("mobile_banner", "9:16"),
    CropVariant("social_preview", "1:1"),
)

# Canonical capability name used by the reusable transformation.
SMART_CROP_CAPABILITY = "image.smart_crop"


class InfraiClient:
    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        self.base_url = (base_url or os.environ.get("INFRAI_BASE_URL", "https://api.infrai.cc")).rstrip("/")
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            f"{self.base_url}{path}",
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        for attempt in range(4):
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                raw = error.read()
            except URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error", {})
                if status == 429 and attempt < 3:
                    time.sleep(2**attempt)
                    continue
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            return envelope["data"]
        raise RuntimeError("request did not complete")

    def upload(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            payload = {
                "file": base64.b64encode(image_file.read()).decode("ascii"),
                "filename": os.path.basename(image_path),
            }
        result = self._post("/v1/image/upload", payload)
        return str(result["image"] if "image" in result else result["id"])

    def smart_crop(self, image: str, aspect: str) -> dict[str, Any]:
        return self._post("/v1/image/smart_crop", {"image": image, "aspect": aspect})


def choose_variants(course_format: str) -> tuple[CropVariant, ...]:
    """Keep portrait-heavy courses readable while retaining the shared set."""
    if course_format == "mobile-first":
        return (VARIANTS[1], VARIANTS[2])
    return VARIANTS


def create_course_artwork(image_path: str, course_format: str = "standard") -> dict[str, Any]:
    client = InfraiClient()
    image_id = client.upload(image_path)
    return {
        variant.name: client.smart_crop(image_id, variant.aspect)
        for variant in choose_variants(course_format)
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Create course artwork variants")
    parser.add_argument("image")
    parser.add_argument("--format", choices=("standard", "mobile-first"), default="standard")
    args = parser.parse_args()
    print(json.dumps(create_course_artwork(args.image, args.format), indent=2))


if __name__ == "__main__":
    main()
