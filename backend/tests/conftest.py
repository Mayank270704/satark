import os
import tempfile
from pathlib import Path

# Settings are read on import, so they are set before anything from satark is loaded.
_folder = tempfile.mkdtemp(prefix="satark-tests-")
os.environ.update({
    "SATARK_DATABASE_URL": os.environ.get(
        "SATARK_TEST_DATABASE_URL", f"sqlite:///{Path(_folder) / 'test.db'}"),
    "SATARK_LLM": "off", "SATARK_EMBEDDINGS": "off", "SATARK_ADMIN_TOKEN": "test-token",
    "SATARK_CHECKS_PER_MINUTE": "1000",
})

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from satark.api import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c
