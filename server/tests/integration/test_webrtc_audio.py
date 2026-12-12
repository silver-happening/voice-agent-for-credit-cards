"""aiortc client sends a short WAV and receives frames from a fake pipeline.

The fake pipeline stands in for Sarvam so the test does not need an API key.
"""

from __future__ import annotations

import asyncio
import io
import wave
from fractions import Fraction
from typing import Any

import httpx
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.mediastreams import AudioStreamTrack
from av import AudioFrame
from pipecat.transports.smallwebrtc.transport import RawAudioTrack

from cardagent.app import create_app
from cardagent.config import CallSettings, Settings
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import SessionService


def _wav_pcm() -> bytes:
    buffer = io.BytesIO()
    pcm = b"\x10\x00" * 1600
    with wave.open(buffer, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(16000)
        handle.writeframes(pcm)
    with wave.open(io.BytesIO(buffer.getvalue()), "rb") as handle:
        assert handle.getnchannels() == 1
        return handle.readframes(handle.getnframes())


class WavTrack(AudioStreamTrack):
    """Plays the WAV once, then silence, so the peer stays up."""

    kind = "audio"

    def __init__(self, pcm: bytes, sample_rate: int = 16000) -> None:
        super().__init__()
        self._pcm = pcm
        self._sample_rate = sample_rate
        self._offset = 0
        self._samples = sample_rate // 50
        self._timestamp = 0

    async def recv(self) -> AudioFrame:
        nbytes = self._samples * 2
        chunk = self._pcm[self._offset : self._offset + nbytes]
        self._offset += len(chunk)
        if len(chunk) < nbytes:
            chunk += b"\x00" * (nbytes - len(chunk))
        frame = AudioFrame(format="s16", layout="mono", samples=self._samples)
        frame.planes[0].update(chunk)
        frame.sample_rate = self._sample_rate
        frame.pts = self._timestamp
        frame.time_base = Fraction(1, self._sample_rate)
        self._timestamp += self._samples
        await asyncio.sleep(0.02)
        return frame


async def test_aiortc_client_hears_the_fake_pipeline() -> None:
    pcm = _wav_pcm()
    heard_input: list[bool] = []
    service = SessionService(
        call_settings=CallSettings(ice_servers_json="[]"),
        settings_factory=lambda: Settings(sarvam_api_key="not-used"),
        deps_factory=lambda: None,
        run_bot=_loopback(heard_input),
    )
    app = create_app(session=service)
    transport = httpx.ASGITransport(app=app)
    pc = RTCPeerConnection()
    received: list[AudioFrame] = []
    pc.addTrack(WavTrack(pcm))

    @pc.on("track")
    async def on_track(track: Any) -> None:
        frame = await track.recv()
        received.append(frame)

    try:
        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)
        description = pc.localDescription
        assert description is not None
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/offer",
                json={
                    "sdp": description.sdp,
                    "type": description.type,
                    "visitor_id": uuid7(),
                    "phone_e164": "+919876543210",
                    "client": {"ua": "aiortc", "tz": "Asia/Kolkata"},
                },
            )
        assert response.status_code == 200, response.text
        answer = response.json()
        await pc.setRemoteDescription(RTCSessionDescription(sdp=answer["sdp"], type=answer["type"]))
        for _ in range(100):
            if received and heard_input:
                break
            await asyncio.sleep(0.05)
        assert heard_input, "fake pipeline did not read the WAV"
        assert received, "client did not receive audio frames"
    finally:
        await pc.close()
        await service.shutdown()


def _loopback(heard_input: list[bool]):
    async def run_bot(connection: Any, params: Any, settings: Any, deps: Any) -> None:
        for _ in range(100):
            if connection.pc.connectionState == "connected":
                break
            await asyncio.sleep(0.05)
        await connection.connect()
        track = connection.audio_input_track()
        assert track is not None
        frame = await asyncio.wait_for(track.recv(), timeout=5)
        assert frame is not None
        heard_input.append(True)
        outgoing = RawAudioTrack(16000)
        connection.replace_audio_track(outgoing)
        outgoing.add_audio_bytes(b"\x20\x00" * 1600)
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            await connection.disconnect()
            raise

    return run_bot
