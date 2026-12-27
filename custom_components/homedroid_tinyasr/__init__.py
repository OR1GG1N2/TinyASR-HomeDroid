from pathlib import Path
from homeassistant.const import Platform

DOMAIN = "homedroid_tinyasr"
ROOT = Path(__file__).parents[2] / ".homedroid_tinyasr" / "runtime-0.2.0"
PLATFORMS = [Platform.STT]


async def async_setup_entry(hass, entry):
    from .prepare import prepare
    from homeassistant.exceptions import ConfigEntryNotReady
    try:
        await hass.async_add_executor_job(prepare)
    except (OSError, RuntimeError) as err:
        raise ConfigEntryNotReady(f"TinyASR: {err}") from err
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

