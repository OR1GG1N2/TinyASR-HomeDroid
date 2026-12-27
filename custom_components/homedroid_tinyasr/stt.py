import asyncio
import logging
import wave
from homeassistant.components import stt
from . import ROOT
from .engine import recognize

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([TinyASR(entry.entry_id)])


class TinyASR(stt.SpeechToTextEntity):
    _attr_name = "TinyASR HomeDroid"
    _attr_should_poll = False

    def __init__(self, uid):
        self._attr_unique_id = uid
        self._busy = asyncio.Lock()

    @property
    def supported_languages(self):
        return ["ru", "ru-RU", "uk", "uk-UA", "en", "en-US"]

    @property
    def supported_formats(self):
        return [stt.AudioFormats.WAV]

    @property
    def supported_codecs(self):
        return [stt.AudioCodecs.PCM]

    @property
    def supported_bit_rates(self):
        return [stt.AudioBitRates.BITRATE_16]

    @property
    def supported_sample_rates(self):
        return [stt.AudioSampleRates.SAMPLERATE_16000]

    @property
    def supported_channels(self):
        return [stt.AudioChannels.CHANNEL_MONO]

    async def async_process_audio_stream(self, metadata, stream):
        try:
            async with self._busy:
                text = await recognize(ROOT, metadata.language, stream)
            return stt.SpeechResult(text, stt.SpeechResultState.SUCCESS)
        except (OSError, ValueError, RuntimeError, EOFError, wave.Error) as exc:
            _LOGGER.error("TinyASR failed (%s)", type(exc).__name__)
            return stt.SpeechResult(None, stt.SpeechResultState.ERROR)
