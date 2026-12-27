from pathlib import Path
from homeassistant.const import Platform

DOMAIN = "homedroid_tinyasr"
ROOT = Path(__file__).parent / "runtime"
PLATFORMS = [Platform.STT]


async def async_setup_entry(hass, entry):
    from .prepare import prepare
    await hass.async_add_executor_job(prepare)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

