"""Use a synthetic scoped credential and fixture destination in unit tests."""

import os

os.environ["ACEDATACLOUD_API_TOKEN"] = "test-dreamina-key"
os.environ["ACEDATACLOUD_API_BASE_URL"] = "https://dreamina.test"
