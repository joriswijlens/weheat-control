import asyncio

import pytest

from weheat_control.abstractions.settings import HeatPumpSettings


def write(call, *args, **kwargs):
    settings = HeatPumpSettings("https://x", "inst", "board")
    sent = []

    async def capture(token, values, **kw):
        sent.append(values)

    settings.async_set_settings = capture
    asyncio.run(getattr(settings, call)("t", *args, **kwargs))
    return sent


@pytest.mark.parametrize("temperature", [6, 29, 71, 140, float("nan"), "55"])
def test_implausible_dhw_target_is_rejected(temperature):
    with pytest.raises(ValueError):
        write("async_set_dhw_target_temperature", temperature)


@pytest.mark.parametrize("temperature", [30, 41, 65, 70])
def test_plausible_dhw_target_is_sent(temperature):
    assert write("async_set_dhw_target_temperature", temperature) == [{"DhwTargetTemperature": temperature}]


def test_implausible_safety_temperature_is_rejected():
    with pytest.raises(ValueError):
        write("async_set_dhw_schedule", {}, safety_temperature=140)


@pytest.mark.parametrize("outdoor, flow", [
    ([-10, 15], [550, 25]),           # typo
    ([-10, 15], [10, 25]),            # flow below 15
    ([35, 50], [-10, 15]),            # outdoor and flow swapped
    ([-40, 15], [50, 25]),            # outdoor below -30
    ([-10, 15], [float("nan"), 25]),
])
def test_implausible_heating_curve_is_rejected(outdoor, flow):
    with pytest.raises(ValueError):
        write("async_set_heating_curve", outdoor, flow)


def test_plausible_heating_curve_is_sent():
    assert write("async_set_heating_curve", [-10, 15], [55, 25]) == [
        {"HeatingCurveX": [-10, 15], "HeatingCurveY": [55, 25]}]
