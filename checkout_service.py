from dataclasses import dataclass
import argparse
import hashlib

from infrai_client import InfraiClient


@dataclass(frozen=True)
class CheckoutRequest:
    user_id: str
    order_id: str
    total_cents: int


@dataclass(frozen=True)
class CheckoutDecision:
    variant: str
    fulfillment: str
    receipt_subject: str
    customer_update: str


def choose_variant(user_id: str, experiment: str = "checkout-copy") -> str:
    digest = hashlib.sha256(f"{experiment}:{user_id}".encode()).digest()
    return "treatment" if digest[0] % 2 else "control"


def checkout(request: CheckoutRequest, client: InfraiClient) -> CheckoutDecision:
    client.resolve_user(request.user_id)
    client.flag_value("checkout-copy")
    variant = choose_variant(request.user_id)
    return CheckoutDecision(
        variant=variant,
        fulfillment="standard",
        receipt_subject=f"receipt:{request.order_id}",
        customer_update=f"order {request.order_id} confirmed ({variant})",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run checkout for an existing Infrai user.")
    parser.add_argument("--user-id", required=True, help="Existing user ID in your Infrai account")
    args = parser.parse_args()
    request = CheckoutRequest(user_id=args.user_id, order_id="order-1001", total_cents=2599)
    print(checkout(request, InfraiClient()))
