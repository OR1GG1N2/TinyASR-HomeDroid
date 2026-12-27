import asyncio, io, sys, wave
from pathlib import Path
from unittest.mock import patch, AsyncMock
sys.path.insert(0, str(Path(__file__).parent / "custom_components/homedroid_tinyasr"))
from engine import recognize, decode

async def main():
    pcm = bytes(32000)
    wav = io.BytesIO()
    with wave.open(wav, "wb") as w:
        w.setparams((1,2,16000,0,"NONE","NONE"))
        w.writeframes(pcm)
    assert decode(wav.getvalue()) == decode(pcm) == pcm
    for bad in (b"", b"x", bytes(1920002)):
        try:
            decode(bad)
        except ValueError:
            continue
        raise AssertionError
    async def stream():
        yield pcm[:9]
        yield pcm[9:]
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as spawn:
        proc = spawn.return_value
        proc.returncode = 0
        proc.communicate.return_value = ("увімкни світло\n".encode(), None)
        for lang in ["ru-RU","uk-UA","en-US"]:
            assert await recognize(Path("."), lang, stream()) == "увімкни світло"
            assert spawn.call_args.args[1] == lang[:2]
            proc.communicate.assert_awaited_with(pcm)
    print("PCM, WAV, length, locale and mock subprocess OK")

asyncio.run(main())
