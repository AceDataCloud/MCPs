"""Type definitions for OpenAI MCP server."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

# Chat completion model options
ChatModel = Literal[
    "gpt-6.2-astra",
    "gpt-6.2-sol",
    "gpt-6.1-sol",
    "gpt-6.1-terra",
    "gpt-6-sol",
    "gpt-6-luna",
    "gpt-6-astra",
    "gpt-oss:free",
    "gpt-5.5:free",
    "gpt-5:free",
    "gpt-4.1:free",
    "gpt-4o:free",
    "gpt-4o-mini:free",
    "gpt-5.6-luna",
    "gpt-5.6-terra",
    "gpt-5.6-sol-fast",
    "gpt-5.6-sol",
    "gpt-5.5",
    "gpt-5.5-pro",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.4-nano",
    "gpt-5.4-pro",
    "gpt-5.2",
    "gpt-5.1",
    "gpt-5.1-all",
    "gpt-5",
    "gpt-5-all",
    "gpt-5-pro",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-4",
    "gpt-4.1",
    "gpt-4.1-mini",
    "gpt-4.1-nano",
    "gpt-4o",
    "gpt-4o-2024-05-13",
    "gpt-4o-all",
    "gpt-4o-image",
    "gpt-4o-mini",
    "gpt-35-turbo-16k",
    "o1",
    "o1-mini",
    "o1-pro",
    "o3",
    "o3-mini",
    "o3-pro",
    "o4-mini",
    "mimo-v2.6-pro",
    "mimo-v2.6-flash",
]

# Responses API model options
ResponsesModel = Literal[
    "gpt-6.2-astra",
    "gpt-6.2-sol",
    "gpt-6.1-sol",
    "gpt-6.1-terra",
    "gpt-6-sol",
    "gpt-6-luna",
    "gpt-6-astra",
    "gpt-5.6-luna",
    "gpt-5.6-terra",
    "gpt-5.6-sol-fast",
    "gpt-5.6-sol",
    "gpt-5.5",
    "gpt-5.5-pro",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.4-nano",
    "gpt-5.4-pro",
    "gpt-5.1",
    "gpt-5.2",
    "gpt-5.1-all",
    "gpt-5",
    "gpt-5-all",
    "gpt-5-pro",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-4",
    "gpt-4-all",
    "gpt-4-turbo",
    "gpt-4-turbo-preview",
    "gpt-4-vision-preview",
    "gpt-4.1",
    "gpt-4.1-2025-04-14",
    "gpt-4.1-mini",
    "gpt-4.1-mini-2025-04-14",
    "gpt-4.1-nano",
    "gpt-4.1-nano-2025-04-14",
    "gpt-4.5-preview",
    "gpt-4.5-preview-2025-02-27",
    "gpt-4o",
    "gpt-4o-2024-05-13",
    "gpt-4o-2024-08-06",
    "gpt-4o-2024-11-20",
    "gpt-4o-all",
    "gpt-4o-image",
    "gpt-4o-mini",
    "gpt-4o-mini-2024-07-18",
    "gpt-4o-mini-search-preview",
    "gpt-4o-mini-search-preview-2025-03-11",
    "gpt-4o-search-preview",
    "gpt-4o-search-preview-2025-03-11",
    "gpt-35-turbo-16k",
    "o1",
    "o1-2024-12-17",
    "o1-all",
    "o1-mini",
    "o1-mini-2024-09-12",
    "o1-mini-all",
    "o1-preview",
    "o1-preview-2024-09-12",
    "o1-preview-all",
    "o1-pro",
    "o1-pro-2025-03-19",
    "o1-pro-all",
    "o3",
    "o3-2025-04-16",
    "o3-all",
    "o3-mini",
    "o3-mini-2025-01-31",
    "o3-mini-2025-01-31-high",
    "o3-mini-2025-01-31-low",
    "o3-mini-2025-01-31-medium",
    "o3-mini-all",
    "o3-mini-high",
    "o3-mini-high-all",
    "o3-mini-low",
    "o3-mini-medium",
    "o3-pro",
    "o3-pro-2025-06-10",
    "o4-mini",
    "o4-mini-2025-04-16",
    "o4-mini-all",
    "o4-mini-high-all",
    "gemini-4-argon",
    "gemini-4-carbon",
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "gemini-3.8-flash",
]

# Embedding model options
EmbeddingModel = Literal[
    "text-embedding-3-small",
    "text-embedding-3-large",
]

# Embedding encoding format options
EmbeddingEncodingFormat = Literal["float", "base64"]

# Embedding inputs accepted by the OpenAI API: one text, a text batch,
# one token sequence, or a batch of token sequences.
EmbeddingText = Annotated[str, Field(min_length=1)]
EmbeddingToken = Annotated[int, Field(ge=0)]
EmbeddingTokenSequence = Annotated[list[EmbeddingToken], Field(min_length=1)]
EmbeddingInput = (
    EmbeddingText
    | Annotated[list[EmbeddingText], Field(min_length=1, max_length=2048)]
    | EmbeddingTokenSequence
    | Annotated[list[EmbeddingTokenSequence], Field(min_length=1, max_length=2048)]
)

# Image generation/edit model options
ImageModel = Literal[
    "dall-e-2",
    "dall-e-3",
    "gpt-image-1",
    "gpt-image-1.5",
    "gpt-image-2",
    "gpt-image-2.5-flare",
    "gpt-image-2.6-flare",
    "gpt-image-2.5-flare:reverse",
    "gpt-image-2.6-flare:reverse",
    "gpt-image-2.5-flare:official",
    "gpt-image-2.6-flare:official",
    "gpt-image-2.5-sunburst",
    "gpt-image-2.6-sunburst",
    "gpt-image-2.5-sunburst:reverse",
    "gpt-image-2.6-sunburst:reverse",
    "gpt-image-2.5-sunburst:official",
    "gpt-image-2.6-sunburst:official",
    "gpt-image-2:reverse",
    "gpt-image-2:official",
    "nano-banana",
    "nano-banana-2-lite",
    "nano-banana-2",
    "nano-banana-2.1",
    "nano-banana-pro",
]

# Image size options — free-form "WIDTHxHEIGHT" string or "auto".
# GPT Image 2 and 2.5 models accept custom dimensions (multiples of 16, longer side ≤ 3840,
# total pixels 655,360–8,294,400, aspect ratio ≤ 3:1); common presets include 1024x1024, 1536x1024, 1024x1536,
# 1792x1024, 1024x1792 (1K tier), 2048x2048, 2048x1536, 1536x2048, 2048x1152, 1152x2048
# (2K tier), 2880x2880, 3264x2448, 2448x3264, 3840x2160, 2160x3840 (4K tier). dall-e-2: 256x256, 512x512, 1024x1024. dall-e-3: 1024x1024, 1792x1024,
# 1024x1792. Pass "auto" to let the model choose.
ImageSize = str

# Image edit size options — same free-form "WIDTHxHEIGHT" or "auto" format as ImageSize.
ImageEditSize = str

# Image quality options
ImageQuality = Literal["auto", "high", "medium", "low", "xhigh", "max", "hd", "standard"]

# Image edit quality options
ImageEditQuality = Literal["auto", "high", "medium", "low", "xhigh", "max", "standard"]

# Image output format options
ImageOutputFormat = Literal["png", "jpeg", "webp", "gif"]
GIF_IMAGE_MODELS = frozenset(
    {
        "gpt-image-2.6-flare",
        "gpt-image-2.6-flare:reverse",
        "gpt-image-2.6-flare:official",
        "gpt-image-2.6-sunburst",
        "gpt-image-2.6-sunburst:reverse",
        "gpt-image-2.6-sunburst:official",
    }
)

# Image response format options
ImageResponseFormat = Literal["url", "b64_json"]

# Image style options (dall-e-3)
ImageStyle = Literal["vivid", "natural"]

# Image background options
ImageBackground = Literal["transparent", "opaque", "auto"]

# Image moderation options
ImageModeration = Literal["low", "auto"]


class ImageMarkup(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image_url: str


# Image input fidelity options
ImageInputFidelity = Literal["high", "low"]

# Chat reasoning effort options
ReasoningEffort = Literal["minimal", "low", "medium", "high", "xhigh", "max"]

# Chat service tier options
ServiceTier = Literal["auto", "default", "flex", "scale", "priority"]

# Audio speech model options
AudioSpeechModel = Literal["tts-1", "tts-1-hd"]

# Audio speech voice options
AudioSpeechVoice = Literal["alloy", "echo", "fable", "onyx", "nova", "shimmer"]

# Audio speech response format options
AudioSpeechResponseFormat = Literal["mp3", "opus", "aac", "flac", "wav", "pcm"]

# Audio transcription model options
AudioTranscriptionModel = Literal["whisper-1", "gpt-transcribe"]

# Audio transcription response format options
AudioTranscriptionResponseFormat = Literal["json", "text", "srt", "verbose_json", "vtt"]

# Audio transcription timestamp granularity options
AudioTranscriptionTimestampGranularity = Literal["word", "segment"]

# === Default values ===

DEFAULT_CHAT_MODEL: ChatModel = "gpt-4.1"
DEFAULT_RESPONSES_MODEL: ResponsesModel = "gpt-4.1"
DEFAULT_EMBEDDING_MODEL: EmbeddingModel = "text-embedding-3-small"
DEFAULT_IMAGE_MODEL: ImageModel = "gpt-image-1"
DEFAULT_IMAGE_SIZE: ImageSize = "auto"
DEFAULT_IMAGE_QUALITY: ImageQuality = "auto"
DEFAULT_IMAGE_OUTPUT_FORMAT: ImageOutputFormat = "png"
DEFAULT_IMAGE_RESPONSE_FORMAT: ImageResponseFormat = "url"
DEFAULT_EMBEDDING_ENCODING_FORMAT: EmbeddingEncodingFormat = "float"
DEFAULT_AUDIO_SPEECH_MODEL: AudioSpeechModel = "tts-1-hd"
DEFAULT_AUDIO_SPEECH_VOICE: AudioSpeechVoice = "alloy"
DEFAULT_AUDIO_SPEECH_RESPONSE_FORMAT: AudioSpeechResponseFormat = "mp3"
DEFAULT_AUDIO_TRANSCRIPTION_MODEL: AudioTranscriptionModel = "whisper-1"
DEFAULT_AUDIO_TRANSCRIPTION_RESPONSE_FORMAT: AudioTranscriptionResponseFormat = "json"
