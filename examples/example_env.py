"""Shared environment settings for the examples."""

import os


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Set {name} before running this example")
    return value


TEST_NETWORK = os.getenv("DIPCOIN_TEST_NETWORK", "SUI_STAGING")
MAIN_NETWORK = os.getenv("DIPCOIN_MAIN_NETWORK", "SUI_PROD")
