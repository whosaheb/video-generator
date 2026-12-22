"""Load a channel's configuration: shared defaults + that channel's overrides."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FIELDS = ["id", "name", "language"]


class ConfigError(Exception):
    """Raised when configuration is missing or invalid. Message is meant to be read by a human."""


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"Missing file: {path}") from None
    except json.JSONDecodeError as e:
        raise ConfigError(f"Invalid JSON in {path}, line {e.lineno}: {e.msg}") from None


def _merge(base, override):
    """Dict values merge key-by-key; anything else is replaced entirely."""
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


def find_channel(name, root=ROOT):
    """Find a channel folder by its id (channel.json 'id') or folder name, case-insensitive."""
    channels_dir = Path(root) / "channels"
    matches = []
    for folder in sorted(channels_dir.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        channel_json = folder / "channel.json"
        if not channel_json.exists():
            continue
        channel_id = _read_json(channel_json).get("id", "")
        if name.lower() in (channel_id.lower(), folder.name.lower()):
            matches.append(folder)
    if not matches:
        available = [f.name for f in channels_dir.iterdir() if f.is_dir() and not f.name.startswith(("_", "."))]
        raise ConfigError(f"No channel matches '{name}'. Available: {', '.join(available) or 'none'}")
    return matches[0]


def load(channel_folder, root=ROOT):
    """Load and validate a channel's full config (defaults merged with its overrides)."""
    channel_folder = Path(channel_folder)
    defaults = _read_json(Path(root) / "config" / "defaults.json")
    overrides = _read_json(channel_folder / "channel.json")
    cfg = _merge(defaults, overrides)

    missing = [f for f in REQUIRED_FIELDS if not cfg.get(f)]
    if missing:
        raise ConfigError(
            f"{channel_folder.name}/channel.json is missing required field(s): {', '.join(missing)}"
        )
    return cfg
