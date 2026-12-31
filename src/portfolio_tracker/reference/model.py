"""Portfolio state shared by reference sources and the calculation engine."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from types import MappingProxyType
from typing import Protocol


@dataclass(frozen=True)
class PositionKey:
    account: str
    ticker: str
    asset_class: str
    currency: str


@dataclass(frozen=True)
class Position:
    quantity: Decimal
    cost_pln: Decimal
    average_price: Decimal
    average_rate: Decimal


# Position key and one of its fields (or "position" for the whole entry), or account
# name and "cash".
type ValueId = tuple[PositionKey | str, str]


@dataclass(frozen=True)
class PortfolioSnapshot:
    positions: Mapping[PositionKey, Position]
    cash: Mapping[str, Decimal]
    """Cash in PLN by account name."""
    locations: Mapping[ValueId, str] = field(default_factory=dict, compare=False)
    """Where the source keeps each value, as text for the user. Calculated states
    leave it empty."""

    def __post_init__(self) -> None:
        # A frozen dataclass does not protect the mappings it holds.
        object.__setattr__(self, "positions", MappingProxyType(dict(self.positions)))
        object.__setattr__(self, "cash", MappingProxyType(dict(self.cash)))
        object.__setattr__(self, "locations", MappingProxyType(dict(self.locations)))


class ReferenceDataError(Exception):
    """Reference data is missing or damaged; the message is shown to the user."""


class ReferenceSource(Protocol):
    def load(self) -> PortfolioSnapshot:
        """Return complete reference data or raise ReferenceDataError."""
        ...
