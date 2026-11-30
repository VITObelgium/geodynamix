"""Stage GeoDynamiX release packages and regenerate the shared Conda index."""

import argparse
import filecmp
import json
import shutil
import subprocess
import sys
from contextlib import closing
from pathlib import Path

from conda_package_streaming.package_streaming import stream_conda_info


def package_index(package):
    with closing(stream_conda_info(package)) as members:
        for archive, member in members:
            if member.name == "info/index.json":
                return json.load(archive.extractfile(member))
    raise ValueError(f"Package has no info/index.json: {package}")


def update_channel(packages, channel, version):
    artifacts = sorted(packages.rglob("*.conda"))
    if not artifacts:
        raise ValueError(f"No .conda packages found in {packages}")

    staged = {}
    for package in artifacts:
        metadata = package_index(package)
        if (
            metadata["name"] != "geodynamix"
            or metadata["version"] != version
            or metadata["subdir"] not in ("linux-64", "win-64", "osx-arm64")
        ):
            raise ValueError(f"Unexpected package for release v{version}: {package}: {metadata}")
        destination = channel / metadata["subdir"] / package.name
        if destination in staged:
            raise ValueError(f"Duplicate artifact for {destination}: {package}")
        if destination.exists() and not filecmp.cmp(package, destination, shallow=False):
            raise FileExistsError(f"Refusing to replace {destination}; bump the package version or build number")
        staged[destination] = package

    (channel / "noarch").mkdir(parents=True, exist_ok=True)
    for destination, package in staged.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            shutil.copy2(package, destination)

    subprocess.run(
        [sys.executable, "-m", "conda_index", str(channel), "--no-write-shards", "--no-rss"],
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", type=Path)
    parser.add_argument("channel", type=Path)
    parser.add_argument("version")
    args = parser.parse_args()
    update_channel(args.packages, args.channel, args.version)
