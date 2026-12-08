"""Tests unitaires pour validate_quantity, line_subtotal_cents, three_for_two_discount_cents et percentage_discount_cents."""

import pytest

from supermarket_receipt_api.checkout import (
    line_subtotal_cents,
    percentage_discount_cents,
    three_for_two_discount_cents,
    validate_quantity,
)


@pytest.mark.parametrize("valid_qty", [1, 3, 5, 100])
def test_validate_quantity_nominal(valid_qty: int) -> None:
    assert validate_quantity(valid_qty) == valid_qty


def test_validate_quantity_boundary_min() -> None:
    assert validate_quantity(1) == 1


@pytest.mark.parametrize("invalid_value", [0, -1, -10])
def test_validate_quantity_value_error(invalid_value: int) -> None:
    with pytest.raises(ValueError):
        validate_quantity(invalid_value)


@pytest.mark.parametrize("invalid_type", [1.5, "3", True, False, None])
def test_validate_quantity_type_error(invalid_type: object) -> None:
    with pytest.raises(TypeError):
        validate_quantity(invalid_type)  # type: ignore


@pytest.mark.parametrize(
    "unit_price_cents, quantity, unit, expected",
    [
        (100, 2, "piece", 200),
        (199, 1000, "gram", 199),
        (199, 2000, "gram", 398),
        (99, 3, "piece", 297),
    ],
)
def test_line_subtotal_nominal(
    unit_price_cents: int, quantity: int, unit: str, expected: int
) -> None:
    assert line_subtotal_cents(unit_price_cents, quantity, unit) == expected


@pytest.mark.parametrize(
    "unit_price_cents, quantity, unit, expected",
    [
        (0, 5, "piece", 0),
        (0, 500, "gram", 0),
        (199, 5, "gram", 1),
        (199, 1, "gram", 0),
    ],
)
def test_line_subtotal_boundaries_and_special_cases(
    unit_price_cents: int, quantity: int, unit: str, expected: int
) -> None:
    assert line_subtotal_cents(unit_price_cents, quantity, unit) == expected


def test_line_subtotal_errors() -> None:
    with pytest.raises(ValueError):
        line_subtotal_cents(-10, 2, "piece")
    with pytest.raises(ValueError):
        line_subtotal_cents(100, 2, "liter")
    with pytest.raises(ValueError):
        line_subtotal_cents(100, 0, "piece")
    with pytest.raises(TypeError):
        line_subtotal_cents(True, 2, "piece")


@pytest.mark.parametrize(
    "unit_price_cents, quantity, expected_discount",
    [
        (99, 1, 0),
        (99, 2, 0),
        (99, 3, 99),
        (99, 4, 99),
        (99, 6, 198),
    ],
)
def test_three_for_two_discount_nominal(
    unit_price_cents: int, quantity: int, expected_discount: int
) -> None:
    assert three_for_two_discount_cents(unit_price_cents, quantity) == expected_discount


@pytest.mark.parametrize(
    "unit_price_cents, quantity, expected_discount",
    [
        (99, 1, 0),
        (0, 3, 0),
        (0, 6, 0),
    ],
)
def test_three_for_two_discount_boundaries(
    unit_price_cents: int, quantity: int, expected_discount: int
) -> None:
    assert three_for_two_discount_cents(unit_price_cents, quantity) == expected_discount


def test_three_for_two_discount_errors() -> None:
    with pytest.raises(ValueError):
        three_for_two_discount_cents(-5, 3)
    with pytest.raises(ValueError):
        three_for_two_discount_cents(99, 0)
    with pytest.raises(TypeError):
        three_for_two_discount_cents(99, True)


@pytest.mark.parametrize(
    "subtotal_cents, discount_percent, expected",
    [(1000, 20, 200), (1200, 10, 120), (800, 25, 200)]
    + [(100 * amount_euros, 10, 10 * amount_euros) for amount_euros in range(20, 114)],
)
def test_percentage_discount_nominal(
    subtotal_cents: int, discount_percent: int, expected: int
) -> None:
    assert percentage_discount_cents(subtotal_cents, discount_percent) == expected


def test_percentage_discount_regression_half_up() -> None:
    assert percentage_discount_cents(105, 10) == 11


@pytest.mark.parametrize(
    "subtotal_cents, discount_percent, expected",
    [
        (500, 0, 0),
        (500, 100, 500),
        (0, 20, 0),
    ],
)
def test_percentage_discount_boundaries_and_allowed_cases(
    subtotal_cents: int, discount_percent: int, expected: int
) -> None:
    assert percentage_discount_cents(subtotal_cents, discount_percent) == expected


def test_percentage_discount_rejected_inputs() -> None:
    with pytest.raises(ValueError):
        percentage_discount_cents(100, -1)
    with pytest.raises(ValueError):
        percentage_discount_cents(100, 101)
    with pytest.raises(ValueError):
        percentage_discount_cents(-100, 10)
    with pytest.raises(TypeError):
        percentage_discount_cents(100, True)  # type: ignore
