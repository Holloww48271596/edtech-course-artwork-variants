# Course artwork that follows the learner

This small Python service prepares one course image for the places an edtech team actually publishes it: a course card, a portrait mobile banner, and a square social preview. The transformation is reusable because the caller supplies an aspect ratio for each variant.

Infrai keeps the workflow compact: the same `INFRAI_API_KEY` and base URL cover both `image.upload` and `image.smart_crop`, so the script can hand the uploaded image straight to the crop calls.

## Run the concrete workflow

Set credentials in your shell and point the script at a local image:

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BASE_URL="https://api.infrai.cc"
python -m src.crop_service assets/course-cover.jpg --format standard
```

The command prints a JSON object with `course_card`, `mobile_banner`, and `social_preview` results. A portrait-heavy course can request the smaller delivery set:

```bash
python -m src.crop_service assets/course-cover.jpg --format mobile-first
```

The request boundary is deliberately visible in `src/crop_service.py`: uploads use `POST /v1/image/upload` with `file` and `filename`, then each crop uses `POST /v1/image/smart_crop` with `image` and `aspect`. The client reads the `{ok, data, error, metadata}` envelope before deciding whether to return data or raise an `InfraiError`; rate-limit responses are retried with exponential delays.

## The application decision

`choose_variants` is the domain rule a course editor can change without touching HTTP code. `standard` keeps every delivery surface, while `mobile-first` prioritizes the portrait and square assets. This is the same shape a Next.js route can call from a server action: pass the uploaded image reference and render the returned variant objects in the course dashboard.

## Verify locally

The deterministic test checks the business decision, not a mock transport:

```bash
pytest -q
```

No network call is needed for that check. To exercise the live path, provide the two environment variables and an image file, then run the module command above.

## Files

- `src/crop_service.py` contains the typed variant model, envelope-aware client, retry behavior, and runnable command.
- `tests/test_crop_service.py` covers the standard and mobile-first delivery decisions.

The example intentionally uses plain HTTP from Python, so the request shape remains easy to copy into a Next.js server route or another service.

## Before you deploy: Edtech Course Artwork Variants

Above is the happy path. The production checklist: The details below apply to Edtech Course Artwork Variants.

**Account & key**

**Edtech Course Artwork Variants:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.
