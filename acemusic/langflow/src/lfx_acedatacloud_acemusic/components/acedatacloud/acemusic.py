"""ACE Music generation component."""

from lfx_acedatacloud_acemusic.components.base import AceGenerationComponent, generation_inputs


class AceMusicGenerateComponent(AceGenerationComponent):
    display_name = "ACE Music Generate by Ace Data Cloud"
    description = "Generate songs from a musical idea with an ACE Music model."
    icon = "Music"
    documentation = "https://github.com/AceDataCloud/AceMusicMCP/tree/main/langflow#readme"
    service_name = "acemusic"
    inputs = generation_inputs("acemusic")
