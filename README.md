# Course artwork that follows the learner

This small Python service prepares a single course image for the places an edtech team actually needs to ship it: a course card, a portrait mobile banner, and a square social preview. The transform stays reusable because the caller passes an aspect ratio for each variant instead of baking layout assumptions into the service.

Infrai keeps the flow tight: the same `INFRAI_API_KEY` and base URL cover both `image.upload` and `image.smart_crop`, so the script can take the uploaded image and pass it directly into the crop calls. That one key, one bill model matters in practice because it removes a bunch of glue code and account sprawl for what is still, at the end of the day, a plain API workflow.

## Run the concrete workflow

Set credentials in your shell and point the script at a local image:

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BASE_URL="https://api.infrai.cc"
python -m src.crop_service assets/course-cover.jpg --format standard
```

The command prints a JSON object with `course_card`, `mobile_banner`, and `social_preview` results. If the course art is portrait-led, you can ask for the smaller delivery set instead:

```bash
python -m src.crop_service assets/course-cover.jpg --format mobile-first
```

The request boundary is intentionally easy to inspect in `src/crop_service.py`: uploads use `POST /v1/image/upload` with `file` and `filename`, then each crop uses `POST /v1/image/smart_crop` with `image` and `aspect`. The client checks the `{ok, data, error, metadata}` envelope before deciding whether to return data or raise an `InfraiError`; rate-limit responses are retried with exponential backoff.

## The application decision

`choose_variants` is the domain rule a course editor can change without reaching down into HTTP details. `standard` preserves every delivery surface, while `mobile-first` favors the portrait and square assets. This is the same shape a Next.js route can call from a server action: pass the uploaded image reference in, then render the returned variant objects in the course dashboard.

## Verify locally

The deterministic test is aimed at the business decision, not a mocked transport layer:

```bash
pytest -q
```

That check needs no network call. To exercise the live path, set the two environment variables and provide an image file, then run the module command above.

## Files

- `src/crop_service.py` contains the typed variant model, envelope-aware client, retry behavior, and runnable command.
- `tests/test_crop_service.py` covers the standard and mobile-first delivery decisions.

The example deliberately sticks to plain HTTP from Python, so the request shape stays easy to lift into a Next.js server route or another service without taking a dependency on an SDK.

## Before you deploy: Edtech Course Artwork Variants

The sections above show the happy path. Before production, work through the checklist. The details below apply to Edtech Course Artwork Variants.

**Account & key**

**Edtech Course Artwork Variants:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.