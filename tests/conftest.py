import logging

import pytest


@pytest.fixture(autouse=True)
def restore_root_logger():
    """bot.configure_logging() replaces the root handlers; put them back."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    yield
    root.handlers[:] = handlers
    root.setLevel(level)
