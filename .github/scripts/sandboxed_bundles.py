"""Republishes Polyfrost's OneClient bundles with sandbox-aware Poly+ and OneConfig.

Every bundle on DataStorageV2 is copied as is, except that its Poly+ and
OneConfig files point at the builds PolyPlusSandboxed and OneConfigSandboxed
publish (each lists them in builds.json on its `sandboxed-latest` release).
A version neither fork builds keeps the Modrinth file. The output mirrors
DataStorageV2's layout, so the launcher only swaps its bundle base URL.

Archives are written byte for byte the same for the same inputs, so a run
with nothing new produces nothing new.

    python sandboxed_bundles.py <output dir>
"""

import hashlib
import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

UPSTREAM = "https://data-v2.polyfrost.org"
CHANNELS = ("stable", "nightly")
OWNER = "dxxxxy"
# Modrinth project id -> (fork, how its bundle files are named)
REPLACED = {
    "Iw9mZi4a": ("PolyPlusSandboxed", re.compile(r"polyplus-.+\+(?P<mc>[^+]+)\.jar")),
    "AibBIVmj": (
        "OneConfigSandboxed",
        re.compile(r"OneConfig-(?P<mc>.+)-(?P<loader>fabric|ornithe|forge|neoforge)-.+\.jar"),
    ),
}


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "OneLauncherSandboxed-bundles"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def builds_of(fork: str) -> list[dict]:
    url = f"https://github.com/{OWNER}/{fork}/releases/download/sandboxed-latest/builds.json"
    try:
        builds = json.loads(fetch(url))["builds"]
    except Exception as err:  # a fork without a release yet keeps Modrinth's files
        print(f"warning: no builds from {fork}: {err}", file=sys.stderr)
        return []
    return builds


def replacement(entry: dict, builds: dict) -> dict | None:
    project = entry.get("id")
    if project not in REPLACED:
        return None
    fork, pattern = REPLACED[project]
    match = pattern.fullmatch(entry["path"].rsplit("/", 1)[-1])
    if not match:
        print(f"warning: can't read the version from {entry['path']}", file=sys.stderr)
        return None
    # Poly+ names only the Minecraft version, and has one build for each
    loader = match.groupdict().get("loader")
    return next(
        (b for b in builds[fork]
         if b["mc"] == match["mc"] and loader in (None, b["loader"])),
        None,
    )


def rewrite(archive: bytes, builds: dict) -> tuple[bytes, list[str]]:
    source = zipfile.ZipFile(io.BytesIO(archive))
    index = json.loads(source.read("modrinth.index.json"))
    swapped = []
    for entry in index.get("files", []):
        build = replacement(entry, builds)
        if build is None:
            continue
        folder = entry["path"].rsplit("/", 1)[0]
        entry["path"] = f"{folder}/{build['file']}"
        entry["downloads"] = [build["url"]]
        entry["hashes"] = {"sha1": build["sha1"], "sha512": build["sha512"]}
        entry["fileSize"] = build["size"]
        swapped.append(build["file"])
    if not swapped:
        return archive, swapped

    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as target:
        for info in source.infolist():
            data = source.read(info.filename)
            if info.filename == "modrinth.index.json":
                data = (json.dumps(index, indent=4) + "\n").encode()
            copy = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            copy.compress_type = zipfile.ZIP_DEFLATED
            copy.external_attr = info.external_attr
            target.writestr(copy, data)
    return out.getvalue(), swapped


def main(out_dir: Path) -> None:
    builds = {fork: builds_of(fork) for fork, _ in REPLACED.values()}
    for channel in CHANNELS:
        base = f"/oneclient/bundles/{channel}"
        metadata = json.loads(fetch(f"{UPSTREAM}{base}/metadata.json"))
        for version, loaders in metadata["versions"].items():
            for entries in loaders.values():
                for entry in entries:
                    path = entry["path"]
                    if not path.startswith(base + "/") or ".." in path:
                        raise SystemExit(f"unexpected bundle path: {path}")
                    archive = fetch(UPSTREAM + path)
                    if hashlib.sha1(archive).hexdigest() != entry["sha1"]:
                        raise SystemExit(f"{path} doesn't match its sha1")
                    archive, swapped = rewrite(archive, builds)
                    entry["sha1"] = hashlib.sha1(archive).hexdigest()
                    target = out_dir / path.lstrip("/")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive)
                    print(f"{channel} {version} {path.rsplit('/', 1)[-1]}: "
                          f"{', '.join(swapped) or 'unchanged'}")
        target = out_dir / base.lstrip("/") / "metadata.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(metadata, indent=4) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
