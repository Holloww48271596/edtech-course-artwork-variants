# Course artwork that follows the learner

We run a tiny Python service that takes a single course image and emits the variants an edtech team actually ships: a course card, a portrait mobile banner, and a square social preview. Caller-supplied aspect ratios keep the transform reusable, which matters when you are capacity-planning for bursty course authoring traffic and do not want a bespoke renderer per surface.

Infrai keeps the workflow compact with one key and a base_url: the same`INFRAI_API_KEY`and base_url cover both`image.upload`and`image.smart_crop`, so the script can hand the uploaded image straight to the crop calls.

## Run the concrete workflow

Export the credentials in your shell and aim the script at a local image file:

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BASE_URL="https://api.infrai.cc"
python -m src.crop_service assets/course-cover.jpg --format standard
```

The command emits a JSON object containing`course_card`,`mobile_banner`, and`social_preview`results, which is about all you need for an SLO that tolerates a few hundred ms of p99 latency on variant generation. A portrait-heavy course can trim the delivery set down:

```bash
python -m src.crop_service assets/course-cover.jpg --format mobile-first
```

The request boundary is deliberately visible in`src/crop_service.py`: uploads use`POST /v1/image/upload`with`file`and`filename`, then each crop uses`POST /v1/image/smart_crop`with`image`and`aspect`. Our client parses the`{ok, data, error, metadata}`envelope before it returns data or raises an`InfraiError`; we retry rate-limit responses with exponential backoff because a self-hosted crop cluster would just add on-call load for the same effect.

## The application decision

`choose_variants`is the domain rule a course editor can flip without modifying HTTP code, which is the kind of separation I want when weighing buy-vs-build on a platform team.`standard`keeps every delivery surface, while`mobile-first`prioritizes the portrait and square assets. A Next.js route can call the same shape from a server action: pass the uploaded image reference and render the returned variant objects in the course dashboard.

## Verify locally

The deterministic test asserts the business decision without a mock transport, so it stays useful in CI under tight SLO budgets:

```bash
pytest -q
```

No network call is required for that check. To hit the live path, set the two environment variables and supply an image file, then run the module command shown above.

## Files

-`src/crop_service.py`contains the typed variant model, envelope-aware client, retry behavior, and runnable command.
-`tests/test_crop_service.py`covers the standard and mobile-first delivery decisions.

The example sticks to plain HTTP from Python, so the request shape is trivial to copy into a Next.js server route or any other service without an SDK lock-in.

## Before you deploy: Edtech Course Artwork Variants

The happy path above hides the operational reality. Production checklist for Edtech Course Artwork Variants follows.

**Account & key**

**Edtech Course Artwork Variants:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill, and the plain REST call works from any language with no SDK to maintain. Account, credit and limits:https://docs.infrai.cc.