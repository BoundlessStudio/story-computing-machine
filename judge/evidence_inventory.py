"""Seal or verify an exact archive inventory using portable path keys."""

import argparse
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory


def evidence_digest(path):
    if path.suffix in {".md", ".py", ".json"}:
        return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def manifest_entries(manifest):
    entries = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        sha, name = line.split("  ", 1)
        if name in entries:
            raise ValueError(f"Repeated entry in {manifest.name}: {name}")
        entries[name] = sha
    return entries


def check_inventory(manifest, files, verify=False):
    current = {p.relative_to(manifest.parent).as_posix(): evidence_digest(p) for p in files}
    if verify or manifest.is_file():
        expected = manifest_entries(manifest)
        if current != expected:
            missing = sorted(expected.keys() - current.keys())
            extra = sorted(current.keys() - expected.keys())
            changed = sorted(
                name for name in current.keys() & expected.keys() if current[name] != expected[name]
            )
            raise ValueError(
                f"Evidence differs in {manifest.parent.name}: "
                f"missing {missing[:3]}, extra {extra[:3]}, changed {changed[:3]}"
            )
    else:
        lines = "".join(f"{current[name]}  {name}\n" for name in sorted(current))
        with TemporaryDirectory(dir=manifest.parent, prefix=".pending-") as folder:
            pending = Path(folder) / manifest.name
            pending.write_text(lines, encoding="utf-8", newline="\n")
            try:
                os.link(pending, manifest)
            except FileExistsError:
                if manifest_entries(manifest) != current:
                    raise ValueError(f"Another inventory was written to {manifest}") from None
    return len(current)


def all_evidence(root):
    return (
        p
        for p in root.rglob("*")
        if p.is_file()
        and p != root / "EVIDENCE.sha256"
        and not any(n.startswith(".pending-") for n in p.relative_to(root).parts)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    count = check_inventory(args.manifest, all_evidence(args.manifest.parent), verify=True)
    print(f"{count} evidence files verified")
