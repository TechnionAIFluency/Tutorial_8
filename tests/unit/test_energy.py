"""Unit tests for SC1: the energy of a round trip (docs/spec.md).

What is a unit test?
    It calls ONE function from drone.py and checks the number it returns.
    It never runs the whole program, so it is fast and it tells you
    which function is wrong.

How to run only this file:
    uv run pytest tests/unit/test_energy.py -v

How to read a test below:
    Each test has three parts.
      Rule   - the rule of the spec that the test checks (also in the test name: test_sc1_...).
      Given  - the input we use.
      Check  - what must be true. If it is not true, the test FAILS.
    The numbers (74.07, 177.78, ...) come from the spec, not from running the code.
"""
import pytest

from drone import leg_energy_wh, plan_delivery, power_w


def test_sc1_power_grows_with_payload():
    """Rule:  SC1. The drone uses 400 W when empty, and 80 W more for each kg.
    Given:  a parcel of 0 kg, and a parcel of 2 kg.
    Check:  the power is 400 W for 0 kg, and 400 + 80 x 2 = 560 W for 2 kg.
    Tests:  power_w()
    """
    assert power_w(0) == 400
    assert power_w(2) == 560


def test_sc1_one_leg_no_wind():
    """Rule:  SC1. Energy of one flight = power x time.
    Given:  an empty drone, 10 km, no wind.
    Check:  the energy is 74.07 Wh (the flight back in the spec example).
    Tests:  leg_energy_wh()
    """
    # 10 km at 15 m/s is 666.7 s; 400 W for 666.7 s = 74.07 Wh
    assert leg_energy_wh(10, 0, 0) == pytest.approx(74.07, abs=0.01)


def test_sc1_round_trip_example_from_spec():
    """Rule:  SC1. The example written in the spec.
    Given:  a delivery of 10 km with a 2 kg parcel, no wind.
    Check:  out = 103.70 Wh, back = 74.07 Wh, used = 177.78 Wh, left = 322.22 Wh.
    Tests:  plan_delivery() (it uses the two functions above).
    Note:   "approx(..., abs=0.01)" means: equal, up to 0.01. Decimals are never exactly equal.
    """
    plan = plan_delivery(10, 2)
    assert plan.energy_out_wh == pytest.approx(103.70, abs=0.01)
    assert plan.energy_back_wh == pytest.approx(74.07, abs=0.01)
    assert plan.energy_used_wh == pytest.approx(177.78, abs=0.01)
    assert plan.battery_left_wh == pytest.approx(322.22, abs=0.01)
