"""Offline catalog validation. Never execute or download code from submissions."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
OFFICIAL = {
    "gamebox.local-sources": "orhangazi/gamebox-official-local-plugin",
    "gamebox.torrent-sources": "orhangazi/gamebox-official-torrent-plugin",
    "gamebox.xbox": "orhangazi/gamebox-official-xbox-plugin",
    "gamebox.ea": "orhangazi/gamebox-official-ea-plugin",
    "gamebox.ubisoft": "orhangazi/gamebox-official-ubisoft-plugin",
    "gamebox.steam": "orhangazi/gamebox-official-steam-plugin",
    "gamebox.gog": "orhangazi/gamebox-official-gog-plugin",
    "gamebox.epicgames": "orhangazi/gamebox-official-epic-plugin",
    "gamebox.amazon": "orhangazi/gamebox-official-amazon-plugin",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(fields):
    result = {}
    for key, value in fields:
        require(key not in result, "Repeated field: " + key)
        result[key] = value
    return result


def validate(data):
    require(set(data) == {"schemaVersion", "plugins"} and data["schemaVersion"] == 1, "Unknown catalog")
    require(isinstance(data["plugins"], list), "Expected a plugin list")
    seen = set()
    for entry in data["plugins"]:
        require(set(entry) == set("id name type apiVersion version platform channel repository url size sha256".split()), "Invalid fields")
        identifier = entry["id"]
        require(re.fullmatch(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+", identifier) and identifier not in seen, "Invalid or duplicate ID")
        seen.add(identifier)
        repo = entry["repository"]
        require(re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_-][A-Za-z0-9._-]*", repo), "Invalid repository")
        if identifier.startswith("gamebox."):
            require(OFFICIAL.get(identifier) == repo and entry["channel"] == "official", "Unapproved official plugin")
        else:
            require(entry["channel"] == "community", "Community plugin required")
        require(entry["type"] == "store" and entry["apiVersion"] == 1 and entry["platform"] == "windows-x64", "Unsupported target")
        require(isinstance(entry["name"], str) and entry["name"].strip(), "Invalid name")
        version = entry["version"]
        require(re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", version), "Invalid version")
        prefix = f"https://github.com/{repo}/releases/download/v{version}/"
        require(entry["url"].startswith(prefix) and re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*\.zip", entry["url"][len(prefix):]), "Invalid release URL")
        require(re.fullmatch("[a-f0-9]{64}", entry["sha256"]), "Invalid SHA-256")
        require(type(entry["size"]) is int and entry["size"] > 0, "Invalid package size")
    require(OFFICIAL.keys() <= seen, "Missing official entry")


def check_package(data, path):
    entry = next(item for item in data["plugins"] if item["url"].endswith("/"+path.name))
    require(path.stat().st_size == entry["size"], "Unexpected package size")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    require(entry["sha256"] == digest, "Package SHA-256 mismatch")
    with zipfile.ZipFile(path) as package:
        names = set()
        for item in package.infolist():
            name = item.filename
            require(not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
                    and "\\" not in name and ":" not in name and name.lower() not in names, "Unsafe archive name")
            names.add(name.lower())
        require(package.getinfo("manifest.json").file_size < 65536, "Oversized manifest")
        manifest = json.loads(package.read("manifest.json"), object_pairs_hook=unique)
        for key in ("id", "version", "apiVersion", "type", "name"):
            require(entry[key] == manifest[key], "Manifest mismatch: " + key)
        require(entry["platform"] in manifest["platforms"], "Platform mismatch")
        require(manifest["entryPoint"] == "plugin.exe" and "plugin.exe" in package.namelist(), "Missing executable")
        for dep in manifest["dependencies"]:
            require(dep["path"] in package.namelist(), "Dependency missing")


if __name__ == "__main__":
    catalog = json.loads((ROOT / "catalog.json").read_bytes(), object_pairs_hook=unique)
    validate(catalog)
    for arg in sys.argv[1:]:
        check_package(catalog, Path(arg))
    print("Catalog OK")
