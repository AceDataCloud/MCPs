"""Image generation and editing tools for NanoBanana API."""

from typing import Annotated

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE
from core.types import AspectRatio, Background, NanoBananaModel, Resolution
from core.utils import format_image_result


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Generate an image"}))
async def nanobanana_generate_image(
    prompt: Annotated[
        str,
        Field(
            description="Description of the image to generate. Be descriptive about subject, atmosphere, lighting, camera/lens, and quality. Example: 'A photorealistic close-up portrait of an elderly Japanese ceramicist with deep wrinkles and a warm smile, soft golden hour light, 85mm portrait lens, bokeh background'"
        ),
    ],
    model: Annotated[
        NanoBananaModel,
        Field(
            description="Model to use for generation. 'nano-banana' (default, alias of gemini-2.5-flash-image) is faster. 'nano-banana-2-lite' is a lightweight variant. 'nano-banana-2' (alias of gemini-3.1-flash-image) offers pro-level quality at flash speed. 'nano-banana-2.1' supports 1K/2K/4K generation and editing; 'nano-banana-3' also supports 8K, transparent PNG backgrounds, and ordered raster layers. 'nano-banana-pro' (alias of gemini-3-pro-image) offers highest quality and supports resolution parameter. The existing nano-banana, 2-lite, 2, and pro models have ':official' variants; 2.1 and 3 do not."
        ),
    ] = "nano-banana",
    aspect_ratio: Annotated[
        AspectRatio,
        Field(
            description="Aspect ratio of the generated image. Options: 'auto', '1:1' (square, default), '3:2', '2:3', '16:9', '9:16', '4:3', '3:4', '21:9', '5:4', '4:5', '1:4', '4:1', '1:8', '8:1'. Available ratios depend on the model; nano-banana-3 supports the long 1:4, 4:1, 1:8, and 8:1 formats. 'auto' selects a preset from the prompt."
        ),
    ] = "1:1",
    resolution: Annotated[
        Resolution | None,
        Field(
            description="Resolution of the generated image. Options: '1K' (default), '2K', '4K', '8K'. Supported by nano-banana-2, nano-banana-2.1, nano-banana-3, and nano-banana-pro. Only nano-banana-3 supports 8K. Nano Banana 3 costs 0.28 Credits per successful image at 1K/2K, 0.44 at 4K, and 0.71 at 8K; check current pricing."
        ),
    ] = None,
    count: Annotated[
        int | None,
        Field(description="Number of images to generate. Default is 1.", ge=1, le=4),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Optional callback URL to receive the result asynchronously."),
    ] = None,
    background: Annotated[
        Background | None,
        Field(
            description="Nano Banana 3 only: 'auto' lets the model choose, 'opaque' uses an opaque background, and 'transparent' returns a PNG with an Alpha channel. Do not combine transparent with layers."
        ),
    ] = None,
    layers: Annotated[
        bool | None,
        Field(
            description="Nano Banana 3 only: return aligned raster layers with count=1 and background omitted, auto, or opaque. data contains an opaque base (z_index=0) followed by transparent PNG foregrounds; stack by ascending z_index. One successful layer set is billed once at the selected resolution. Defaults to false."
        ),
    ] = None,
) -> str:
    """Generate an AI image from a text prompt using Google's Nano Banana model.

    This creates high-quality images from detailed text descriptions. The more
    descriptive your prompt, the better the results.

    Use this when:
    - You want to generate a new image from scratch
    - You have a detailed description of the desired image
    - You need photorealistic or artistic image generation

    Prompt writing tips:
    - Include: Main subject + Atmosphere + Lighting + Camera/Lens + Quality keywords
    - Example: "Urban career woman, backlit sunlight, film grain, orange-gold tones, hopeful dawn"

    Returns:
        Task ID, trace ID, and generated image URL.
    """
    if resolution == "8K" and model != "nano-banana-3":
        raise ValueError("Only nano-banana-3 supports 8K resolution.")
    if (background is not None or layers) and model != "nano-banana-3":
        raise ValueError("Only nano-banana-3 supports background and layers options.")
    if layers and count not in (None, 1):
        raise ValueError("Layer splitting requires count=1.")
    if layers and background == "transparent":
        raise ValueError("Layer splitting requires background omitted, auto, or opaque.")

    payload: dict = {
        "action": "generate",
        "prompt": prompt,
        "model": model,
        "aspect_ratio": aspect_ratio,
    }

    if resolution:
        payload["resolution"] = resolution
    if count is not None:
        payload["count"] = count
    if callback_url:
        payload["callback_url"] = callback_url
    if background is not None:
        payload["background"] = background
    if layers is not None:
        payload["layers"] = layers

    result = await client.generate_image_async(**payload)
    return format_image_result(result)


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Edit an image"}))
async def nanobanana_edit_image(
    prompt: Annotated[
        str,
        Field(
            description="Description of the edit to perform. Describe how the images should be combined or modified. Example: 'let this person wear this T-shirt', 'place this product in a modern kitchen scene'"
        ),
    ],
    image_urls: Annotated[
        list[str],
        Field(
            description="List of image URLs to edit. Can be HTTP/HTTPS URLs (publicly accessible) or Base64-encoded images (data:image/png;base64,...). When combining multiple images, describe their relationship in the prompt."
        ),
    ],
    model: Annotated[
        NanoBananaModel,
        Field(
            description="Model to use for editing. 'nano-banana' (default, alias of gemini-2.5-flash-image) is faster. 'nano-banana-2-lite' is a lightweight variant. 'nano-banana-2' (alias of gemini-3.1-flash-image) offers pro-level quality at flash speed. 'nano-banana-2.1' supports 1K/2K/4K generation and editing; 'nano-banana-3' also supports 8K, transparent PNG backgrounds, and ordered raster layers. 'nano-banana-pro' (alias of gemini-3-pro-image) offers highest quality. The existing nano-banana, 2-lite, 2, and pro models have ':official' variants; 2.1 and 3 do not."
        ),
    ] = "nano-banana",
    aspect_ratio: Annotated[
        AspectRatio | None,
        Field(
            description="Aspect ratio of the edited image. Options: 'auto', '1:1', '3:2', '2:3', '16:9', '9:16', '4:3', '3:4', '21:9', '5:4', '4:5', '1:4', '4:1', '1:8', '8:1'. Available ratios depend on the model; nano-banana-3 supports the long 1:4, 4:1, 1:8, and 8:1 formats. If omitted, use the closest supported ratio to the first reference image. 'auto' selects a preset from the prompt, falling back to the reference ratio."
        ),
    ] = None,
    resolution: Annotated[
        Resolution | None,
        Field(
            description="Resolution of the edited image. Options: '1K' (default), '2K', '4K', '8K'. Supported by nano-banana-2, nano-banana-2.1, nano-banana-3, and nano-banana-pro. Only nano-banana-3 supports 8K. Nano Banana 3 costs 0.28 Credits per successful image at 1K/2K, 0.44 at 4K, and 0.71 at 8K; check current pricing."
        ),
    ] = None,
    count: Annotated[
        int | None,
        Field(description="Number of edited images to generate. Default is 1.", ge=1, le=4),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Optional callback URL to receive the result asynchronously."),
    ] = None,
    background: Annotated[
        Background | None,
        Field(
            description="Nano Banana 3 only: 'auto' lets the model choose, 'opaque' uses an opaque background, and 'transparent' returns a PNG with an Alpha channel. Do not combine transparent with layers."
        ),
    ] = None,
    layers: Annotated[
        bool | None,
        Field(
            description="Nano Banana 3 only: return aligned raster layers with count=1 and background omitted, auto, or opaque. data contains an opaque base (z_index=0) followed by transparent PNG foregrounds; stack by ascending z_index. One successful layer set is billed once at the selected resolution. Defaults to false."
        ),
    ] = None,
) -> str:
    """Edit or combine images using AI based on a text prompt.

    This allows you to modify existing images or combine multiple images together.
    Perfect for virtual try-on, product placement, image enhancement, and more.

    Use this when:
    - You want to combine multiple images (e.g., person + clothing)
    - You want to modify an existing image
    - You need virtual try-on (putting clothes on a person)
    - You want to place products in different scenes
    - You need to change attributes (materials, colors, styles)

    Common use cases:
    - Portrait replacement: Try different clothing on same person
    - Product scene composition: Place products in realistic environments
    - Attribute replacement: Change materials, colors, or variants
    - Poster editing: Rapidly change styles or themes
    - 2D to 3D conversion: Convert images to 3D product mockups
    - Image restoration: Restore old or damaged photos

    Returns:
        Task ID, trace ID, and edited image URL.
    """
    if resolution == "8K" and model != "nano-banana-3":
        raise ValueError("Only nano-banana-3 supports 8K resolution.")
    if (background is not None or layers) and model != "nano-banana-3":
        raise ValueError("Only nano-banana-3 supports background and layers options.")
    if layers and count not in (None, 1):
        raise ValueError("Layer splitting requires count=1.")
    if layers and background == "transparent":
        raise ValueError("Layer splitting requires background omitted, auto, or opaque.")

    payload: dict = {
        "action": "edit",
        "prompt": prompt,
        "image_urls": image_urls,
        "model": model,
    }

    if aspect_ratio:
        payload["aspect_ratio"] = aspect_ratio
    if resolution:
        payload["resolution"] = resolution
    if count is not None:
        payload["count"] = count
    if callback_url:
        payload["callback_url"] = callback_url
    if background is not None:
        payload["background"] = background
    if layers is not None:
        payload["layers"] = layers

    result = await client.edit_image_async(**payload)
    return format_image_result(result)
