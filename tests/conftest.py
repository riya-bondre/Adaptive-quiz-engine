
import pytest
import yaml
from pathlib import Path


@pytest.fixture
def app_config():
    """Load the main project configuration."""
    project_root = Path(__file__).resolve().parent.parent
    config_path = project_root / "config.yaml"

    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


@pytest.fixture
def behaviour_config(app_config):
    """Provide behaviour settings and response score settings."""
    config = dict(app_config["behaviour"])
    config["response_score"] = dict(
        app_config["elo"]["response_score"]
    )
    return config


@pytest.fixture
def elo_config(app_config):
    """Provide Elo settings."""
    return dict(app_config["elo"])


@pytest.fixture
def bkt_config(app_config):
    """Provide BKT settings."""
    return dict(app_config["bkt"])
