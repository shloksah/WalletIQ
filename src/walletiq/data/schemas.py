"""
WalletIQ Data Schemas

These Pydantic models define the shape of ALL data in the system.
The optimizer and agent both depend on these — change here, everything updates.

Learning note: Pydantic gives you:
  - Type validation (catch bad data early)
  - JSON serialization (load/save easily)
  - Self-documenting code (the schema IS the docs)
"""

from pydantic import BaseModel
from enum import Enum
from datetime import date


# --- Enums ---

class SpendCategory(str, Enum):
    """Merchants and purchases fall into these categories.
    Cards offer different reward rates per category."""
    TRAVEL = "travel"
    DINING = "dining"
    GROCERIES = "groceries"
    GAS = "gas"
    STREAMING = "streaming"
    ONLINE_SHOPPING = "online_shopping"
    DRUGSTORES = "drugstores"
    HOME_IMPROVEMENT = "home_improvement"
    TRANSIT = "transit"
    OTHER = "other"


class CardNetwork(str, Enum):
    VISA = "visa"
    MASTERCARD = "mastercard"
    AMEX = "amex"


# --- Credit Cards ---

class RewardRate(BaseModel):
    """A reward rate for a specific spend category on a card.
    Example: Chase Sapphire Preferred gives 3x on dining."""
    category: SpendCategory
    multiplier: float  # e.g., 3.0 means 3x points
    is_rotating: bool = False  # True if this is a quarterly rotating category
    active_quarter: int | None = None  # 1-4, only if is_rotating=True


class CardPerk(BaseModel):
    """Non-points benefits of a card.
    Example: TSA PreCheck credit, free checked bag, etc."""
    name: str
    description: str
    annual_value_estimate: float  # Dollar value of this perk


class CreditCard(BaseModel):
    """A credit card in the user's wallet."""
    id: str
    name: str  # e.g., "Chase Sapphire Preferred"
    issuer: str  # e.g., "Chase"
    network: CardNetwork
    annual_fee: float
    point_value_cents: float  # Value of 1 point in cents (e.g., 1.25 for CSP via Chase Travel)
    reward_rates: list[RewardRate]
    base_rate: float  # Default multiplier for uncategorized spend (usually 1.0)
    perks: list[CardPerk] = []
    sign_up_bonus: str | None = None  # Description if within bonus period


# --- Card Offers ---

class CardOffer(BaseModel):
    """Time-limited merchant-specific offers (e.g., Chase Offers, Amex Offers).
    These are cashback/points bonuses tied to specific merchants."""
    id: str
    card_id: str  # Which card this offer is on
    merchant: str  # e.g., "United Airlines"
    description: str  # e.g., "Earn 5% back on United purchases"
    cashback_percent: float | None = None
    bonus_points: int | None = None
    min_spend: float | None = None
    max_reward: float | None = None
    start_date: date
    end_date: date
    activated: bool = False  # Whether user has activated this offer


# --- Memberships ---

class MembershipBenefit(BaseModel):
    """A specific benefit of a membership."""
    name: str
    description: str
    annual_value_estimate: float
    category: SpendCategory | None = None  # Which spend category this affects


class Membership(BaseModel):
    """Paid memberships the user holds (Costco, United MileagePlus, etc.)."""
    id: str
    name: str  # e.g., "Costco Gold Star"
    provider: str  # e.g., "Costco"
    annual_cost: float
    benefits: list[MembershipBenefit]
    linked_card_id: str | None = None  # If membership is tied to a specific card


# --- Subscriptions ---

class Subscription(BaseModel):
    """Monthly/yearly recurring subscriptions (Apple TV, Netflix, etc.)."""
    id: str
    name: str  # e.g., "Apple TV+"
    provider: str
    monthly_cost: float
    category: SpendCategory
    usage_hours_per_month: float | None = None  # Self-reported or estimated
    overlaps_with: list[str] = []  # IDs of subscriptions with overlapping content


# --- Spend History ---

class Transaction(BaseModel):
    """A single transaction from spend history."""
    id: str
    date: date
    merchant: str
    amount: float
    category: SpendCategory
    card_id: str  # Which card was used


# --- User Profile (ties it all together) ---

class UserProfile(BaseModel):
    """The complete picture of a user's financial products."""
    name: str
    cards: list[CreditCard]
    offers: list[CardOffer] = []
    memberships: list[Membership] = []
    subscriptions: list[Subscription] = []
    transactions: list[Transaction] = []
