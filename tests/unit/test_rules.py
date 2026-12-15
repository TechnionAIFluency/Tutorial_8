"""Unit tests for SC2, SC3 and SC4: the reserve, the payload limit, and wind (docs/spec.md).

What is a unit test?
    It calls one function from drone.py (here: plan_delivery) and checks what comes back.
    It never runs the whole program.

How to run only this file:
    uv run pytest tests/unit/test_rules.py -v

How to read a test below:
      Rule   - the rule of the spec that the test checks (also in the test name: test_sc2_...).
      Given  - the input we use.
      Check  - what must be true. If it is not true, the test FAILS.

Two ways to check something:
    assert x               the test fails if x is not true.
    pytest.raises(ValueError)   the test passes only if the code REFUSES the input
                                with a ValueError. If the code accepts it, the test fails.
"""
import pytest

from drone import plan_delivery


# ---------------------------------------------------------------- SC2: the reserve

def test_sc2_short_delivery_is_feasible():
    """Rule:  SC2. A delivery is feasible when enough battery is left.
    Given:  10 km, 2 kg, no wind (322 Wh are left).
    Check:  the plan says feasible.
    """
    assert plan_delivery(10, 2).feasible


def test_sc2_reserve_is_kept():
    """Rule:  SC2. The battery left at landing must be at least 100 Wh (the reserve).
    Given:  5 km, 1 kg.
    Check:  the plan is feasible, and the battery left is at least 100 Wh.
    """
    plan = plan_delivery(5, 1)
    assert plan.feasible
    assert plan.battery_left_wh >= 100


# ---------------------------------------------------------------- SC3: the payload limit

def test_sc3_light_parcel_is_allowed():
    """Rule:  SC3. A parcel from 0 to 3.0 kg is allowed.
    Given:  a parcel of 1.5 kg.
    Check:  the plan is made, and it has the same payload: 1.5 kg.
    """
    assert plan_delivery(10, 1.5).payload_kg == 1.5


def test_sc3_heavy_parcel_is_refused():
    """Rule:  SC3. A parcel over 3.0 kg is refused with a ValueError.
    Given:  a parcel of 3.5 kg.
    Check:  the code raises ValueError (no plan is returned).
    """
    with pytest.raises(ValueError):
        plan_delivery(10, 3.5)


def test_sc3_negative_parcel_is_refused():
    """Rule:  SC3. A parcel under 0 kg is refused with a ValueError.
    Given:  a parcel of -1 kg.
    Check:  the code raises ValueError.
    """
    with pytest.raises(ValueError):
        plan_delivery(10, -1)


# ---------------------------------------------------------------- SC4: wind

def test_sc4_headwind_costs_energy():
    """Rule:  SC4. A headwind slows the drone, so the delivery uses more energy.
    Given:  the same delivery (10 km, 2 kg) once with no wind, once with a 5 m/s headwind.
    Check:  the windy delivery uses more energy than the calm one.
    """
    calm = plan_delivery(10, 2, headwind_ms=0)
    windy = plan_delivery(10, 2, headwind_ms=5)
    assert windy.energy_used_wh > calm.energy_used_wh


def test_sc4_storm_is_refused():
    """Rule:  SC4. A headwind of 15 m/s or more is refused with a ValueError.
    Given:  a headwind of 15 m/s (as fast as the drone).
    Check:  the code raises ValueError.
    """
    with pytest.raises(ValueError):
        plan_delivery(10, 2, headwind_ms=15)
