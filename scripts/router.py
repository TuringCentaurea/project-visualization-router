#!/usr/bin/env python3
"""Small, dependency-free skill catalog and selective installer (Python 3.10+)."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RECORD = ".router-install.json"
ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def relative(value: str, allow_root: bool = False) -> Path:
    if value == "." and allow_root:
        return Path(".")
    p = PurePosixPath(value)
    if not value or p.is_absolute() or any(x in value for x in ("\\", ":")) or any(x in ("..", ".") for x in value.split("/")):
        raise ValueError(f"Unsafe relative path: {value}")
    return Path(*p.parts)


def load_catalog(root: Path = ROOT) -> dict:
    data = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("Unsupported catalog schema")
    entries = data.get("skills", [])
    ids = [e["id"] for e in entries]
    if not entries or len(ids) != len(set(ids)) or any(not ID_RE.fullmatch(i) for i in ids):
        raise ValueError("Missing, duplicate or invalid skill IDs")
    for e in entries:
        for field in ("description", "category", "capabilities", "use_when", "avoid_when", "depends_on", "runtime", "required_files", "license", "source"):
            if field not in e:
                raise ValueError(f"{e['id']}: missing {field}")
        if "SKILL.md" not in e["required_files"]:
            raise ValueError(f"{e['id']}: SKILL.md must be required")
        for path in e["required_files"]:
            relative(path)
        for dep in e["depends_on"]:
            if dep not in ids:
                raise ValueError(f"{e['id']}: unknown dependency {dep}")
        src = e["source"]
        if src["type"] == "bundled":
            relative(src["path"])
        elif src["type"] == "github":
            if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", src["repo"]):
                raise ValueError("Invalid GitHub repository")
            if not re.fullmatch(r"[0-9a-f]{40}", src["ref"]):
                raise ValueError("GitHub sources require a full commit SHA")
            relative(src["subdir"], allow_root=True)
        else:
            raise ValueError("Unknown source type")
    ordered(data, ids)  # Also reject dependency cycles.
    return data


def ordered(data: dict, ids: list[str]) -> list[dict]:
    by_id = {e["id"]: e for e in data["skills"]}
    result, done, active = [], set(), set()

    def visit(skill_id: str) -> None:
        if skill_id not in by_id:
            raise ValueError(f"Unknown skill ID: {skill_id}")
        if skill_id in active:
            raise ValueError(f"Dependency cycle: {skill_id}")
        if skill_id in done:
            return
        active.add(skill_id)
        for dep in by_id[skill_id]["depends_on"]:
            visit(dep)
        active.remove(skill_id)
        done.add(skill_id)
        result.append(by_id[skill_id])

    for skill_id in ids:
        visit(skill_id)
    return result


def find(data: dict, query: str = "", capabilities: list[str] | None = None) -> list[dict]:
    tokens = query.casefold().split()
    output = []
    for entry in data["skills"]:
        if not set(capabilities or []).issubset(entry["capabilities"]):
            continue
        # Negative routing conditions are deliberately not matching keywords.
        haystack = " ".join([entry["id"], entry["description"], *entry["capabilities"], *entry["use_when"]]).casefold()
        score = sum(t in haystack for t in tokens)
        if tokens and not score:
            continue
        output.append({**entry, "match_count": score})
    return sorted(output, key=lambda e: (-e["match_count"], e["id"]))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_payload(entry: dict, folder: Path) -> list[str]:
    missing = [p for p in entry["required_files"] if not (folder / relative(p)).is_file()]
    return missing


def status(entry: dict, dest: Path) -> dict:
    folder = dest / entry["id"]
    base = {"id": entry["id"], "entrypoint": str(folder / "SKILL.md"), "source": entry["source"], "runtime": entry["runtime"]}
    if not folder.exists():
        return {**base, "status": "missing", "missing_files": entry["required_files"]}
    missing = validate_payload(entry, folder)
    if missing:
        return {**base, "status": "incomplete", "missing_files": missing}
    if not (folder / RECORD).exists():
        return {**base, "status": "present-unmanaged", "missing_files": []}
    try:
        record = json.loads((folder / RECORD).read_text(encoding="utf-8"))
        if record["source"] != entry["source"] or record["id"] != entry["id"]:
            raise ValueError("Source or ID differs")
        if not isinstance(record["files"], dict) or not record["files"]:
            raise ValueError("Missing installation hashes")
        changed = []
        for name, digest in record["files"].items():
            f = folder / relative(name)
            if not f.is_file() or sha256(f) != digest:
                changed.append(name)
        if changed:
            raise ValueError("Changed or missing files: " + ", ".join(changed))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        return {**base, "status": "conflict", "missing_files": [], "reason": str(exc)}
    return {**base, "status": "ready", "missing_files": []}


def plan(data: dict, ids: list[str], dest: Path) -> dict:
    return {"destination": str(dest.resolve()), "skills": [status(e, dest.resolve()) for e in ordered(data, ids)]}


def request_bytes(url: str, limit: int = 24 * 1024 * 1024) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "project-visualization-router", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read(limit + 1)
    if len(payload) > limit:
        raise ValueError("Remote file exceeds size limit")
    return payload


def download_github(source: dict, folder: Path) -> None:
    repo, ref = source["repo"], source["ref"]
    tree = json.loads(request_bytes(f"https://api.github.com/repos/{repo}/git/trees/{ref}?recursive=1"))
    if tree.get("truncated"):
        raise ValueError("GitHub tree is truncated; use a source with a complete tree")
    prefix = "" if source["subdir"] == "." else source["subdir"] + "/"
    files = []
    for item in tree["tree"]:
        name = item["path"]
        # Preserve repository-level licensing when a skill is a subtree.
        root_license = name.upper() in ("LICENSE", "LICENSE.MD", "LICENSE.TXT", "NOTICE", "NOTICE.MD")
        if item["type"] != "blob" or not (name.startswith(prefix) or root_license):
            continue
        if item["mode"] not in ("100644", "100755"):
            raise ValueError(f"Unsupported file mode: {name}")
        local = name[len(prefix):] if name.startswith(prefix) else name
        relative(local)
        files.append((item, local))
    if not files or len(files) > 2000 or sum(x.get("size", 0) for x, _ in files) > 128 * 1024 * 1024:
        raise ValueError("Empty or excessive remote skill payload")
    if len({local.casefold() for _, local in files}) != len(files):
        raise ValueError("Conflicting file paths in selected payload")

    def fetch_file(pair: tuple[dict, str]) -> tuple[str, bytes, str]:
        item, local = pair
        url = f"https://raw.githubusercontent.com/{repo}/{ref}/" + urllib.parse.quote(item["path"], safe="/")
        payload = request_bytes(url)
        digest = hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()
        if digest != item["sha"]:
            raise ValueError(f"Git blob digest mismatch: {item['path']}")
        return local, payload, item["mode"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for local, payload, mode in pool.map(fetch_file, files):
            target = folder / relative(local)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            if mode == "100755":
                target.chmod(0o755)


def copy_bundled(root: Path, source: dict, folder: Path) -> None:
    origin = (root / relative(source["path"])).resolve()
    if not origin.is_relative_to(root.resolve()) or not origin.is_dir():
        raise ValueError("Bundled source must be a directory inside the router")
    for f in origin.rglob("*"):
        if f.is_symlink():
            raise ValueError("Bundled symlinks are not supported")
        if f.is_file():
            target = folder / f.relative_to(origin)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)


def install_one(entry: dict, dest: Path, root: Path = ROOT) -> dict:
    dest = dest.resolve()
    current = status(entry, dest)
    if current["status"] in ("ready", "present-unmanaged"):
        return {**current, "action": "reused"}
    if current["status"] != "missing":
        raise ValueError(f"{entry['id']}: {current['status']}; existing files were preserved")
    dest.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix=".router-tmp-", dir=dest)).resolve()
    stage = scratch / "payload"
    stage.mkdir()
    try:
        if entry["source"]["type"] == "bundled":
            copy_bundled(root, entry["source"], stage)
        else:
            download_github(entry["source"], stage)
        missing = validate_payload(entry, stage)
        if missing:
            raise ValueError("Downloaded skill missing: " + ", ".join(missing))
        hashes = {p.relative_to(stage).as_posix(): sha256(p) for p in sorted(stage.rglob("*")) if p.is_file()}
        record = {"schema_version": 1, "id": entry["id"], "source": entry["source"], "files": hashes}
        (stage / RECORD).write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        target = dest / entry["id"]
        # Claim the destination exclusively, including on POSIX.
        target.mkdir(exist_ok=False)
        try:
            for child in stage.iterdir():
                child.rename(target / child.name)
        except Exception:
            # Preserve any partial install for inspection; future calls report incomplete.
            raise
        return {**status(entry, dest), "action": "installed"}
    finally:
        # Only remove the exact temporary child created by this call.
        if scratch.parent != dest or not scratch.name.startswith(".router-tmp-"):
            raise ValueError("Refusing cleanup outside the installation workspace")
        shutil.rmtree(scratch)


def main() -> int:
    # JSON is a UTF-8 interface even when Windows redirects output using a legacy code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("find")
    search.add_argument("--query", default="")
    search.add_argument("--capability", action="append", default=[])
    for name in ("plan", "install", "doctor"):
        command = commands.add_parser(name)
        command.add_argument("--ids", nargs="+", required=True)
        command.add_argument("--dest", type=Path, required=True)
        if name == "install":
            command.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    completed = []
    try:
        data = load_catalog()
        if args.command == "find":
            output = {"skills": find(data, args.query, args.capability)}
        elif args.command == "install" and args.apply:
            for entry in ordered(data, args.ids):
                completed.append(install_one(entry, args.dest))
            output = {"skills": completed, "next": "Read each selected local entrypoint; check its runtime requirements before use."}
        else:
            output = plan(data, args.ids, args.dest)
            if args.command == "doctor":
                output["ok"] = all(e["status"] in ("ready", "present-unmanaged") for e in output["skills"])
            if args.command == "install":
                output["dry_run"] = True
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 1 if output.get("ok") is False else 0
    except (ValueError, KeyError, TypeError, OSError, urllib.error.URLError) as exc:
        print(json.dumps({"error": str(exc), "completed": completed}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
