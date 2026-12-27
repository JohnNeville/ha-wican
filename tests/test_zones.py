"""The zones chosen for a device travel with its webhook settings."""

from types import SimpleNamespace

from custom_components.wican import _zone_payload
from custom_components.wican.const import CONF_ZONES, MAX_ZONES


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
