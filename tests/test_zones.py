"""The zones chosen for a device travel with its webhook settings."""

from types import SimpleNamespace

from custom_components.wican import _zone_payload
from custom_components.wican.config_flow import MeatPiOptionsFlow
from custom_components.wican.const import CONF_ZONE_NETWORKS, CONF_ZONES, MAX_ZONES


def _entry(options):
    return SimpleNamespace(options=options)


async def test_never_chosen_leaves_the_device_alone(hass):
    assert _zone_payload(hass, _entry({})) is None


async def test_cleared_choice_clears_the_device(hass):
    assert _zone_payload(hass, _entry({CONF_ZONES: []})) == []


async def test_chosen_zones(hass):
    hass.states.async_set(
        "zone.work",
        "0",
        {
            "latitude": 10.12345678,
            "longitude": -20.5,
            "radius": 100.4,
            "friendly_name": "A very long name of a zone at work",
        },
    )
    assert _zone_payload(
        hass, _entry({CONF_ZONES: ["zone.work", "zone.gone"]}),
    ) == [
        {
            "name": "A very long name of a z",
            "latitude": 10.123457,
            "longitude": -20.5,
            "radius": 100,
        },
    ]


async def test_only_missing_zones_leaves_the_device_alone(hass):
    assert _zone_payload(hass, _entry({CONF_ZONES: ["zone.gone"]})) is None


async def test_no_more_than_the_device_holds(hass):
    for i in range(MAX_ZONES + 2):
        hass.states.async_set(
            f"zone.z{i}", "0", {"latitude": 1, "longitude": 2, "radius": 3},
        )
    chosen = [f"zone.z{i}" for i in range(MAX_ZONES + 2)]
    assert len(_zone_payload(hass, _entry({CONF_ZONES: chosen}))) == MAX_ZONES


async def test_zone_carries_its_networks(hass):
    hass.states.async_set(
        "zone.work", "0", {"latitude": 1, "longitude": 2, "radius": 3},
    )
    options = {
        CONF_ZONES: ["zone.work"],
        CONF_ZONE_NETWORKS: {"zone.work": "office,guest", "zone.other": "x"},
    }
    assert _zone_payload(hass, _entry(options))[0]["networks"] == "office,guest"


def _flow(hass, options):
    entry = _entry(options)
    flow = MeatPiOptionsFlow(entry)
    flow.hass = None  # the initial options are used
    return flow


async def test_networks_are_asked_and_tidied(hass):
    flow = _flow(hass, {})
    result = await flow.async_step_init({CONF_ZONES: ["zone.work", "zone.home"]})
    assert result["step_id"] == "networks"

    result = await flow.async_step_networks({"zone.work": " office , guest ,"})
    assert result["data"][CONF_ZONE_NETWORKS] == {"zone.work": "office,guest"}


async def test_too_long_networks_are_refused(hass):
    flow = _flow(hass, {})
    await flow.async_step_init({CONF_ZONES: ["zone.work"]})
    result = await flow.async_step_networks({"zone.work": "n" * 72})
    assert result["errors"] == {"base": "networks_too_long"}


async def test_no_zones_no_second_step(hass):
    result = await _flow(hass, {}).async_step_init({CONF_ZONES: []})
    assert result["data"] == {CONF_ZONES: []}
