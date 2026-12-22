"""Create a new episode folder for a channel."""
import re
import sys
from pathlib import Path

from engine.config import ConfigError, find_channel

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def validate_slug(slug):
    if not (3 <= len(slug) <= 60):
        raise ConfigError(f"Slug '{slug}' must be 3-60 characters")
    if not SLUG_PATTERN.match(slug):
        raise ConfigError(f"Slug '{slug}' must be lowercase letters, numbers and single hyphens only")


def create_episode(channel_name, slug, root=None):
    validate_slug(slug)
    channel_folder = find_channel(channel_name, root) if root else find_channel(channel_name)
    episode_folder = channel_folder / "episodes" / slug
    if episode_folder.exists():
        raise ConfigError(f"Episode '{slug}' already exists at {episode_folder}")
    episode_folder.mkdir(parents=True)
    return episode_folder


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 -m engine.new_episode <channel> <slug>")
    try:
        folder = create_episode(sys.argv[1], sys.argv[2])
    except ConfigError as e:
        sys.exit(f"ERROR: {e}")
    print(f"Created: {folder}")
