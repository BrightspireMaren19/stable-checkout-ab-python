from checkout_service import CheckoutRequest, choose_variant


def test_same_user_stays_in_same_ab_bucket():
    first = choose_variant("user-42")
    second = choose_variant("user-42")
    other = choose_variant("user-43")
    assert first == second
    assert first in {"control", "treatment"}
    assert other in {"control", "treatment"}


def test_request_models_checkout_boundary():
    request = CheckoutRequest(user_id="u1", order_id="o1", total_cents=1200)
    assert request.total_cents == 1200
