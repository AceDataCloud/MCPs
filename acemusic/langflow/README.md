# ACE Music for Langflow

Install in Langflow's Python environment:

```bash
python -m pip install lfx-acedatacloud-acemusic
```

Restart Langflow and search Components for **ACE Music**. The standalone package and the aggregate both provide Generate, Retrieve Task, and Assets.

## Connect your application API key

1. Open the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen). Open **General application**.
2. Copy your application API key or create one under **Manage Keys**. If the key uses **Allowed APIs**, allow `/acemusic/audios` and `/acemusic/tasks`. Add `/acemusic/assets` if you use the Assets node.
3. In Langflow, open **Settings → Global Variables → Add New** and create a **Credential** named `ACEDATACLOUD_API_KEY`. Save the token and bind the appropriate nodes to that Credential.

## Generate and retrieve

Enter a musical idea and choose `acemusic-v1.1` or `acemusic-v1`. Generate submits one paid song request. Connect its result to Retrieve Task or paste the original task ID. You can run the retrieve-only example while the task is pending. A partial result keeps delivered media and reports `partial_failed`. [Public contract](https://github.com/AceDataCloud/ACEMusicAPI)

Use the Assets component to import a MIDI file or video, read an owned asset by ID, or list your assets. Image imports and generation from an image currently return HTTP 503. Existing image assets remain readable. Supply its asset ID and type together on a v1.1 Generate node. The assets API permission is required for imports and reads.

## Source and releases

[Canonical Langflow source](https://github.com/AceDataCloud/MCPs/tree/main/acemusic/langflow) · [Service mirror](https://github.com/AceDataCloud/AceMusicMCP/tree/main/langflow) · [PyPI](https://pypi.org/project/lfx-acedatacloud-acemusic/). Build this directory with `python -m build`. For agent tools, connect the existing [MCP server](https://github.com/AceDataCloud/AceMusicMCP#readme).
