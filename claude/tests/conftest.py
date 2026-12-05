"""Use a local synthetic credential for transport tests."""

import os

os.environ["ACEDATACLOUD_API_TOKEN"] = "fixture-key"
os.environ["ACEDATACLOUD_API_BASE_URL"] = "https://claude.test"
