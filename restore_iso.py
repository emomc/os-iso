"""Restore both ISO images from the repository's Release assets."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", type=Path, help="folder containing all Release parts")
    parser.add_argument("destination", type=Path, help="folder for the two restored ISO files")
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("iso-manifest.json").read_text(encoding="utf-8"))
    args.destination.mkdir(parents=True, exist_ok=True)
    original = args.destination / manifest["original"]["name"]
    modified = args.destination / manifest["modified"]["name"]
    for target in (original, modified):
        if target.exists():
            raise SystemExit(f"已有同名文件，请选择空目录 {target}")
    for item in manifest["parts"]:
        path = args.parts / item["name"]
        if not path.is_file() or path.stat().st_size != item["size"] or sha256(path) != item["sha256"]:
            raise SystemExit(f"缺少分片或 SHA-256 不符 {path}")
    first = original.with_suffix(".iso.tmp")
    second = modified.with_suffix(".iso.tmp")
    with first.open("xb") as output:
        for item in manifest["parts"]:
            with (args.parts / item["name"]).open("rb") as part:
                shutil.copyfileobj(part, output, length=2**20)
    if sha256(first) != manifest["original"]["sha256"]:
        raise SystemExit("原版镜像的 SHA-256 不符")
    with first.open("rb") as source, second.open("xb+") as patched:
        shutil.copyfileobj(source, patched, length=2**20)
        for change in manifest["patch"]:
            patched.seek(change["offset"])
            patched.write(base64.b64decode(change["data"], validate=True))
    if sha256(second) != manifest["modified"]["sha256"]:
        raise SystemExit("修改版镜像的 SHA-256 不符")
    first.rename(original)
    second.rename(modified)
    print("已还原两份 ISO，SHA-256 均已验证。")


if __name__ == "__main__":
    main()
