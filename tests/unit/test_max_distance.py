"""Unit tests for SC6, written from the spec in Tutorial 7 (before the code existed)."""
import pytest
from drone import max_distance_km, plan_delivery


@pytest.mark.parametrize("payload, headwind, expected", [
    (2, 0, 22.50),
    (0, 0, 27.00),
    (3, 0, 20.77),
    (2, 5, 18.95),
    (3, 10, 10.00),
])
def test_sc6_examples_from_spec(payload, headwind, expected):
    assert max_distance_km(payload, headwind) == pytest.approx(expected, abs=0.01)


def test_sc6_edge_of_feasible():
    d = max_distance_km(1, 0)                       # 1 kg, no wind: not a row of the table
    assert plan_delivery(d - 0.01, 1).feasible      # a bit under d: feasible
    assert not plan_delivery(d + 0.1, 1).feasible   # 0.1 km more: not feasible


@pytest.mark.parametrize("payload, headwind", [
    (3.5, 0), (-1, 0),     # SC3: over 3 kg, under 0 kg
    (2, 15), (2, -5),      # SC4: 15 m/s and above, under 0
])
def test_sc6_refuses_bad_input(payload, headwind):
    with pytest.raises(ValueError):
        max_distance_km(payload, headwind)
