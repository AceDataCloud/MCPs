# Digital Human — withdrawn

The Backend service and its customer guide are private. This MCP integration is
no longer offered for public installation or generation. Its hand-written SDK
and tests remain here for historical reference; file presence does not establish
service availability or authorize publication.

Digital Human is excluded from the active MCP catalog projections, Zed setup
examples and standalone source mirroring. Do not republish this package or
recommend the previous connection instructions. Existing external packages and
Registry listings require a separate maintainer withdrawal; this source change
does not remove already published versions.

## Local development checks

Use mocked tests only; do not submit generation requests to verify availability.

```bash
pip install -e ".[dev,test]"
pytest -q
ruff check .
```
