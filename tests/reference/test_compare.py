from dataclasses import replace
from decimal import Decimal

import pytest

from portfolio_tracker.reference.compare import ComparisonReport, Difference, compare
from portfolio_tracker.reference.model import PortfolioSnapshot, Position, PositionKey

KEY_A = PositionKey("Konto A", "AAA", "Akcje", "PLN")
KEY_B = PositionKey("Konto B", "AAA", "Akcje", "PLN")
VALUE = Decimal("1000.00")
POSITION = Position(
    quantity=VALUE, cost_pln=VALUE, average_price=VALUE, average_rate=VALUE
)
ZERO = Decimal("0")
ZERO_POSITION = Position(
    quantity=ZERO, cost_pln=ZERO, average_price=ZERO, average_rate=ZERO
)
SNAPSHOT = PortfolioSnapshot(
    positions={KEY_A: POSITION, KEY_B: POSITION},
    cash={"Konto A": VALUE, "Konto B": VALUE},
)

# Field, a difference just below its tolerance and the tolerance itself.
TOLERANCES = [
    ("cost_pln", "0.004", "0.005"),
    ("cash", "0.004", "0.005"),
    ("quantity", "0.000000009", "0.00000001"),
    ("average_price", "0.0000009", "0.000001"),
    ("average_rate", "0.0000009", "0.000001"),
]


def with_change(field: str, change: Decimal) -> PortfolioSnapshot:
    """Return SNAPSHOT with one value of account A changed."""
    if field == "cash":
        return replace(SNAPSHOT, cash={**SNAPSHOT.cash, "Konto A": VALUE + change})
    changed = replace(POSITION, **{field: VALUE + change})
    return replace(SNAPSHOT, positions={**SNAPSHOT.positions, KEY_A: changed})


def test_equal_snapshots() -> None:
    assert compare(SNAPSHOT, SNAPSHOT) == ComparisonReport(2, 2, ())


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize(("field", "below", "tolerance"), TOLERANCES)
def test_difference_below_tolerance_agrees(
    field: str, below: str, tolerance: str, sign: int
) -> None:
    report = compare(SNAPSHOT, with_change(field, sign * Decimal(below)))

    assert report == ComparisonReport(2, 2, ())


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("multiple", [1, 2])
@pytest.mark.parametrize(("field", "below", "tolerance"), TOLERANCES)
def test_difference_from_tolerance_up_is_reported(
    field: str, below: str, tolerance: str, multiple: int, sign: int
) -> None:
    change = sign * multiple * Decimal(tolerance)

    report = compare(SNAPSHOT, with_change(field, change))

    is_cash = field == "cash"
    key = "Konto A" if is_cash else KEY_A
    assert report == ComparisonReport(
        matching_positions=2 if is_cash else 1,
        matching_accounts=1 if is_cash else 2,
        differences=(Difference(key, field, VALUE, VALUE + change),),
    )


def test_missing_position_is_reported_even_when_zero() -> None:
    with_zero = replace(SNAPSHOT, positions={KEY_A: POSITION, KEY_B: ZERO_POSITION})
    without = replace(SNAPSHOT, positions={KEY_A: POSITION})

    missing = compare(with_zero, without)
    extra = compare(without, with_zero)

    assert missing == ComparisonReport(
        1, 2, (Difference(KEY_B, "position", ZERO_POSITION, None),)
    )
    assert extra == ComparisonReport(
        1, 2, (Difference(KEY_B, "position", None, ZERO_POSITION),)
    )


def test_missing_account_is_reported_even_when_zero() -> None:
    with_zero = replace(SNAPSHOT, cash={"Konto A": VALUE, "Konto B": ZERO})
    without = replace(SNAPSHOT, cash={"Konto A": VALUE})

    missing = compare(with_zero, without)
    extra = compare(without, with_zero)

    assert missing == ComparisonReport(
        2, 1, (Difference("Konto B", "cash", ZERO, None),)
    )
    assert extra == ComparisonReport(2, 1, (Difference("Konto B", "cash", None, ZERO),))


def test_all_differences_are_reported_at_once() -> None:
    changed = Position(
        quantity=VALUE + 1, cost_pln=VALUE + 2, average_price=VALUE, average_rate=VALUE
    )
    actual = PortfolioSnapshot(
        positions={KEY_A: changed, KEY_B: replace(POSITION, average_rate=VALUE + 3)},
        cash={"Konto A": VALUE, "Konto B": VALUE + 4},
    )

    assert compare(SNAPSHOT, actual) == ComparisonReport(
        matching_positions=0,
        matching_accounts=1,
        differences=(
            Difference(KEY_A, "quantity", VALUE, VALUE + 1),
            Difference(KEY_A, "cost_pln", VALUE, VALUE + 2),
            Difference(KEY_B, "average_rate", VALUE, VALUE + 3),
            Difference("Konto B", "cash", VALUE, VALUE + 4),
        ),
    )


@pytest.mark.parametrize("source_is_expected", [True, False])
def test_differences_point_to_the_place_in_the_source(source_is_expected: bool) -> None:
    source = replace(
        SNAPSHOT,
        locations={
            (KEY_A, "position"): "place 1",
            (KEY_A, "cost_pln"): "place 2",
            (KEY_B, "position"): "place 3",
            ("Konto A", "cash"): "place 4",
            ("Konto B", "cash"): "place 5",
        },
    )
    calculated = PortfolioSnapshot(
        positions={KEY_A: replace(POSITION, cost_pln=ZERO)}, cash={"Konto A": ZERO}
    )

    if source_is_expected:
        report = compare(source, calculated)
    else:
        report = compare(calculated, source)

    assert [(d.key, d.field, d.location) for d in report.differences] == [
        (KEY_A, "cost_pln", "place 2"),
        (KEY_B, "position", "place 3"),
        ("Konto A", "cash", "place 4"),
        ("Konto B", "cash", "place 5"),
    ]


def test_snapshot_does_not_follow_changes_of_its_source() -> None:
    cash = {"Konto A": VALUE}
    snapshot = PortfolioSnapshot(positions={}, cash=cash)

    cash["Konto A"] = ZERO

    assert snapshot.cash == {"Konto A": VALUE}
