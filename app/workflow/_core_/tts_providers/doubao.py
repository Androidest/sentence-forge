# app/workflow/_core_/tts_runtime.py
from __future__ import annotations
from typing import Any, Literal
from pydantic import Field
import httpx
import uuid
import base64

from app.workflow._core_.tts_providers.provider_base import TTSProvider
from app.workflow._core_.tts_config import TTSConfig

VOICE_DESC_TEMPLATE = "音色描述: {voice_desc}; "
PROMPT_TEMPLATE = "根据文本语言朗读：{text}"
FORMAT = Literal["mp3", "pcm", "ogg_opus", "wav"] 

class DoubaoTTSConfig(TTSConfig):
    base_url: str = Field(default="https://openspeech.bytedance.com/api/v3/tts/create", description="Full URL")
    voice_id: str = Field(default="", description="Voice Description")
    model: str = Field(default="seed-audio-1.0", description="Model")
    
class DoubaoTTSProvider(TTSProvider):
    config_type = DoubaoTTSConfig

    def synthesize(
        self,
        text: str,
        *,
        voice_id: str = None,
        audio_format: FORMAT = "wav",
        **kwargs: Any,
    ) -> bytes:
        
        input = PROMPT_TEMPLATE.format(text=text)
        voice_desc = voice_id or self._config.voice_id
        if voice_desc != "":
            input = VOICE_DESC_TEMPLATE.format(voice_desc=voice_desc) + input

        payload = {
            "text_prompt": input,
            "model": self._config.model,
            "audio_config": {
                "format": audio_format,
                "sample_rate": 48000,
                "pitch_rate": 0,
                "speech_rate": 0,
                "loudness_rate": 0
            },
            "watermark": {},
        }
        print(payload)
        headers = {
            "Content-Type": "application/json",
            "X-Api-Key": self._config.api_key,
        }
        with httpx.Client(timeout=300.0) as client:
            resp = client.post(self._config.base_url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            bytes = base64.b64decode(data["audio"])
            return bytes