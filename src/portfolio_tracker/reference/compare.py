"""Comparison of two portfolio states."""

from dataclasses import dataclass
from decimal import Decimal

from portfolio_tracker.reference.model import PortfolioSnapshot, Position, PositionKey

# Values agree when they differ by less than the tolerance.
AMOUNT_TOLERANCE = Decimal("0.005")
QUANTITY_TOLERANCE = Decimal("0.00000001")
RATE_TOLERANCE = Decimal("0.000001")

POSITION_TOLERANCES = {
    "quantity": QUANTITY_TOLERANCE,
    "cost_pln": AMOUNT_TOLERANCE,
    "average_price": RATE_TOLERANCE,
    "average_rate": RATE_TOLERANCE,
}


@dataclass(frozen=True)
class Difference:
    key: PositionKey | str
    """Position key, or account name for cash."""
    field: str
    """Name of the value, or "position" when a whole position is missing."""
    expected: Position | Decimal | None
    """None when the position or account is missing on this side."""
    actual: Position | Decimal | None
    location: str | None = None
    """Where to find the value in the source, for example a spreadsheet cell."""


@dataclass(frozen=True)
class ComparisonReport:
    matching_positions: int
    matching_accounts: int
    differences: tuple[Difference, ...]


def compare(expected: PortfolioSnapshot, actual: PortfolioSnapshot) -> ComparisonReport:
    """Compare both states completely instead of stopping at the first difference."""
    differences: list[Difference] = []
    matching_positions = 0
    matching_accounts = 0

    def report(
        key: PositionKey | str,
        field: str,
        expected_value: Position | Decimal | None,
        actual_value: Position | Decimal | None,
    ) -> None:
        value_id = (key, field)
        location = expected.locations.get(value_id) or actual.locations.get(value_id)
        differences.append(
            Difference(key, field, expected_value, actual_value, location)
        )

    # A missing position or account never agrees, not even with zero.
    for key in dict.fromkeys([*expected.positions, *actual.positions]):
        expected_position = expected.positions.get(key)
        actual_position = actual.positions.get(key)
        if expected_position is None or actual_position is None:
            report(key, "position", expected_position, actual_position)
            continue
        fields = _differing_fields(expected_position, actual_position)
        for field in fields:
            report(
                key,
                field,
                getattr(expected_position, field),
                getattr(actual_position, field),
            )
        if not fields:
            matching_positions += 1

    for account in dict.fromkeys([*expected.cash, *actual.cash]):
        expected_cash = expected.cash.get(account)
        actual_cash = actual.cash.get(account)
        if (
            expected_cash is None
            or actual_cash is None
            or not _agree(expected_cash, actual_cash, AMOUNT_TOLERANCE)
        ):
            report(account, "cash", expected_cash, actual_cash)
        else:
            matching_accounts += 1

    return ComparisonReport(matching_positions, matching_accounts, tuple(differences))


def _differing_fields(expected: Position, actual: Position) -> list[str]:
    return [
        field
        for field, tolerance in POSITION_TOLERANCES.items()
        if not _agree(getattr(expected, field), getattr(actual, field), tolerance)
    ]


def _agree(expected: Decimal, actual: Decimal, tolerance: Decimal) -> bool:
    return abs(expected - actual) < tolerance
