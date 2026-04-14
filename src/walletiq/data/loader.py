"""
Data Loader — reads JSON files and validates them against Pydantic schemas.

Learning note: This is the single entry point for all data.
The optimizer and agent never read JSON directly — they get validated objects.
If the data is malformed, it fails HERE with a clear error, not deep in the optimizer.
"""

import json
from pathlib import Path
from .schemas import (
    CreditCard, CardOffer, Membership, Subscription, Transaction, UserProfile
)

DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def load_cards() -> list[CreditCard]:
    """Load all credit card JSON files from data/cards/."""
    cards = []
    for f in sorted((DATA_DIR / "cards").glob("*.json")):
        raw = json.loads(f.read_text())
        cards.append(CreditCard.model_validate(raw))
    return cards


def load_offers() -> list[CardOffer]:
    """Load card offers. Each file can be a single offer or a list."""
    offers = []
    for f in sorted((DATA_DIR / "offers").glob("*.json")):
        raw = json.loads(f.read_text())
        if isinstance(raw, list):
            offers.extend(CardOffer.model_validate(item) for item in raw)
        else:
            offers.append(CardOffer.model_validate(raw))
    return offers


def load_memberships() -> list[Membership]:
    """Load membership JSON files from data/memberships/."""
    memberships = []
    for f in sorted((DATA_DIR / "memberships").glob("*.json")):
        raw = json.loads(f.read_text())
        memberships.append(Membership.model_validate(raw))
    return memberships


def load_subscriptions() -> list[Subscription]:
    """Load subscription JSON files from data/subscriptions/."""
    subs = []
    for f in sorted((DATA_DIR / "subscriptions").glob("*.json")):
        raw = json.loads(f.read_text())
        if isinstance(raw, list):
            subs.extend(Subscription.model_validate(item) for item in raw)
        else:
            subs.append(Subscription.model_validate(raw))
    return subs


def load_transactions() -> list[Transaction]:
    """Load transaction history from data/spend_history/."""
    txns = []
    for f in sorted((DATA_DIR / "spend_history").glob("*.json")):
        raw = json.loads(f.read_text())
        if isinstance(raw, list):
            txns.extend(Transaction.model_validate(item) for item in raw)
        else:
            txns.append(Transaction.model_validate(raw))
    return txns


def load_user_profile(name: str = "User") -> UserProfile:
    """Load the complete user profile from all data sources."""
    return UserProfile(
        name=name,
        cards=load_cards(),
        offers=load_offers(),
        memberships=load_memberships(),
        subscriptions=load_subscriptions(),
        transactions=load_transactions(),
    )
