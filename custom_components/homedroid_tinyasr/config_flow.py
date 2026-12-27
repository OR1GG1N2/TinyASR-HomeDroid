import logging
import voluptuous as vol
from homeassistant import config_entries
from . import DOMAIN
from .prepare import prepare


def ready():
    try:
        prepare()
        return True
    except Exception:
        logging.getLogger(__name__).exception("TinyASR runtime check failed")
        return False


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if not await self.hass.async_add_executor_job(ready):
            return self.async_abort(reason="missing")
        if user_input is not None:
            return self.async_create_entry(title="TinyASR HomeDroid", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

