"""Where this example finds its challenge: read from challenge.yaml, not written into the code.

challenge.yaml names the challenge's configuration file (a path or any https:// address).
The addresses of the targets, the site list and the challenge's published results are read
from it, so they can be on any store or host. Each can be overridden in challenge.yaml or in
the environment (TARGETS_URL, SITES_URL, RESULTS_URL; CHALLENGE_CONFIG for the configuration).

    python challenge_settings.py        # print what the scripts will use
"""
import os
import sys
from pathlib import Path
from urllib.parse import urljoin

import yaml

SETTINGS_FILE = Path(__file__).with_name("challenge.yaml")
URLS = ("targets_url", "sites_url", "results_url")


def is_url(source):
    return str(source).startswith(("http://", "https://"))


def load_text(source):
    """The text of a file, from a path or an https:// address."""
    if is_url(source):
        import urllib.request
        with urllib.request.urlopen(source) as response:
            return response.read().decode()
    return Path(source).read_text()


def relative_to(source, name):
    """`name` as an address, when it is written relative to the file at `source`."""
    if is_url(name) or Path(name).is_absolute():
        return name
    if is_url(source):
        return urljoin(source, name)
    return str(Path(source).resolve().parent / name)


def settings(path=SETTINGS_FILE):
    """challenge.yaml, with the environment's CHALLENGE_CONFIG over its `config`."""
    found = yaml.safe_load(Path(path).read_text()) or {}
    if os.environ.get("CHALLENGE_CONFIG"):
        found["config"] = os.environ["CHALLENGE_CONFIG"]
    return found


def challenge_config(source):
    return yaml.safe_load(load_text(source)) or {}


def target_group(config, theme):
    """(name, settings) of the target group whose theme (or lower-cased name) is `theme`."""
    for name, group in (config.get("target_groups") or {}).items():
        if str(group.get("theme") or name.lower()).lower() == theme.lower():
            return name, group
    sys.exit(f"The challenge's configuration has no target group with the theme '{theme}'.")


def group_durations(group):
    """The durations of a group's variables: its `duration` list, or its group_vars entries."""
    listed = group.get("duration")
    if listed:
        return [listed] if isinstance(listed, str) else list(listed)
    return [v.get("duration") for v in (group.get("group_vars") or {}).values()]


def derived_targets_url(config, name, group):
    """The group's native targets file when the configuration does not name it: the engine's
    rule, <endpoint>/<targets_bucket>/project_id=<id>/duration=<D>/<theme>-targets.parquet."""
    durations = set(group_durations(group))
    if len(durations) != 1 or None in durations or not all(
            config.get(k) for k in ("endpoint", "targets_bucket", "project_id")):
        sys.exit(f"The configuration does not name the targets of '{name}'; set `targets_url`.")
    theme = group.get("theme") or name.lower()
    bucket = config["targets_bucket"].strip("/")
    return (f"https://{config['endpoint']}/{bucket}/project_id={config['project_id']}/"
            f"duration={durations.pop()}/{theme}-targets.parquet")


def url(name, path=SETTINGS_FILE):
    """One of targets_url, sites_url, results_url: from the environment, challenge.yaml, or
    the challenge's configuration file, in that order."""
    if name not in URLS:
        raise ValueError(name)
    chosen = os.environ.get(name.upper())
    found = settings(path)
    if chosen or found.get(name):
        return chosen or found[name]
    source = found.get("config")
    if not source:
        sys.exit(f"No {name}: set `config` (the challenge's configuration file) or `{name}` in "
                 f"challenge.yaml, or {name.upper()} in the environment.")
    config = challenge_config(source)
    if name == "targets_url":
        name, group = target_group(config, found["theme"])
        address = (group.get("targets_parquet_file") or group.get("targets_file")
                   or derived_targets_url(config, name, group))
    elif name == "sites_url":
        sites = config.get("sites") or {}
        address = sites.get("metadata_url") or (config.get("catalog_config") or {}).get(
            "site_metadata_url")
        address = address and relative_to(source, address)
    else:
        address = f"https://{config['endpoint']}/{config['forecasts_bucket'].strip('/')}" \
                  "/submission_results"
    if not address:
        sys.exit(f"The challenge's configuration does not give a {name}.")
    return address


if __name__ == "__main__":
    for key in ("project_id", "theme", "config"):
        print(f"{key}: {settings().get(key)}")
    for key in URLS:
        print(f"{key}: {url(key)}")
