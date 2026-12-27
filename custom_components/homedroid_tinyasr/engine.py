import asyncio
import io
import wave


def decode(data):
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        with wave.open(io.BytesIO(data)) as wav:
            if (wav.getframerate(), wav.getsampwidth(), wav.getnchannels()) != (16000, 2, 1):
                raise ValueError("Expected mono PCM16 at 16 kHz")
            data = wav.readframes(960001)
    if not data or len(data) % 2 or len(data) > 1920000:
        raise ValueError("Invalid audio length")
    return data


async def recognize(root, language, stream):
    lang = language.lower().replace("_", "-").split("-")[0]
    if lang not in ("ru", "uk", "en"):
        raise ValueError("Unsupported language")
    buf = bytearray()
    async for part in stream:
        if len(buf) + len(part) > 1920000 + 4096:
            raise ValueError("Command exceeds 60 seconds")
        buf.extend(part)
    pcm = decode(bytes(buf))
    proc = await asyncio.create_subprocess_exec(
        str(root / "hd-asr"), lang, cwd=root,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(pcm), 45)
    finally:
        if proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            await proc.wait()
    if proc.returncode:
        raise RuntimeError(f"TinyASR exit {proc.returncode}")
    return stdout.decode().strip()
