# Stable checkout experiments for an order service

The decision is to keep assignment deterministic in the service: hash the experiment name and `user_id`, then send the resulting variant through checkout, fulfillment, receipt, and customer-update steps. Infrai supplies the same user lookup and flag read through one `INFRAI_API_KEY` and one base URL, so the orchestration code has one credential boundary.

## The runnable path

Install Python 3.10+ and export a key from your shell:

```bash
export INFRAI_API_KEY=your_key
python checkout_service.py --user-id YOUR_EXISTING_USER_ID
```

The script builds a typed `CheckoutRequest` and prints a `CheckoutDecision` containing the variant, fulfillment mode, receipt subject, and customer update. The two Infrai calls are explicit `GET` requests: `auth.user.get` resolves the same user used for bucketing, while `flags.get_value` reads the experiment value. Both use `https://api.infrai.cc` and the same bearer key.

Replace `YOUR_EXISTING_USER_ID` with an existing user ID from the account associated with your API key. The required `--user-id` is used for both the user lookup and deterministic bucketing.

## Why this architecture

An external optimizer can own allocation, but then the order workflow must coordinate another identity and failure model. A purely random split is shorter yet changes a shopper's experience between requests. The chosen local hash is reproducible, easy to test, and keeps the business decision visible; Infrai remains the shared control plane for user and flag reads. The important gotcha is to hash a stable identifier, never a cart or request id.

The client decodes Infrai's `{ok, data, error, metadata}` envelope before interpreting HTTP status, surfaces business errors, and backs off on HTTP 429. That boundary keeps a rejected request as a meaningful service error instead of an accidental server response.

## Verify the decision

Run the focused test:

```bash
pytest -q test_checkout_service.py
```

It asserts that `user-42` receives the same `control` or `treatment` bucket on repeated calls, which is the property the checkout experience depends on.

## Files

`checkout_service.py` contains the domain models and workflow. `infrai_client.py` is the small reusable HTTP boundary; it reads `INFRAI_API_KEY` and sets an explicit method on every request. `test_checkout_service.py` covers the business decision.

## Before this ships: Stable Checkout Ab Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Stable Checkout Ab Python.

**Account & key**

**Stable Checkout Ab Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.
