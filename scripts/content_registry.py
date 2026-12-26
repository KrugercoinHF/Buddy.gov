#!/usr/bin/env python3
"""Local-first metadata catalogue for the Buddy sovereign content bank."""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

EXCLUDED_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", ".sovereign", ".next", "dist", "build"}
EXCLUDED_NAMES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519", "credentials.json", "secrets.json"}
EXCLUDED_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
SECRET_NAME_RE = re.compile(r"(secret|credential|token|password|private[-_]?key)", re.I)
CHUNK = 1024 * 1024

def excluded(path: Path) -> bool:
    return (any(part in EXCLUDED_DIRS for part in path.parts)
            or path.name in EXCLUDED_NAMES
            or path.suffix.lower() in EXCLUDED_SUFFIXES
            or bool(SECRET_NAME_RE.search(path.name)))

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()

def run_optional(command: list[str], label: str) -> None:
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError:
        raise SystemExit(f"Required executable not found for {label}: {command[0]}")
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{label} failed with exit code {exc.returncode}")

def add(args: argparse.Namespace) -> int:
    root = Path(args.directory).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a directory: {root}")
    output = Path(args.output).expanduser() if args.output else root / ".sovereign" / "manifest.jsonl"
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    records = []
    for current, dirs, files in os.walk(root):
        current_path = Path(current)
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS and not excluded(current_path / d))
        for filename in sorted(files):
            path = current_path / filename
            if excluded(path.relative_to(root)) or path.resolve() == output:
                continue
            try:
                if not path.is_file():
                    continue
                stat = path.stat()
                records.append({"schema_version":"1.0","repository":args.repo,
                    "path":path.relative_to(root).as_posix(),"size_bytes":stat.st_size,
                    "sha256":sha256_file(path),
                    "modified_utc":datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat()})
            except OSError as exc:
                print(f"SKIP {path}: {exc}", file=sys.stderr)
    temp = output.with_suffix(output.suffix + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    temp.replace(output)
    print(f"Indexed {len(records)} files; manifest: {output}")
    print("Metadata only. No files were uploaded, encrypted, signed, or published.")
    if args.sign_key:
        signature = output.with_suffix(output.suffix + ".minisig")
        run_optional(["minisign","-S","-s",str(Path(args.sign_key).expanduser()),"-m",str(output),"-x",str(signature)],"manifest signing")
        print(f"Signature: {signature}")
    if args.encrypt_to:
        encrypted = output.with_suffix(output.suffix + ".age")
        run_optional(["age","-r",args.encrypt_to,"-o",str(encrypted),str(output)],"manifest encryption")
        print(f"Encrypted manifest: {encrypted}")
    return 0

def search(args: argparse.Namespace) -> int:
    manifest = Path(args.manifest).expanduser()
    if not manifest.is_file():
        raise SystemExit(f"Manifest not found: {manifest}")
    terms = [term.casefold() for term in args.query if term.strip()]
    matches = 0
    with manifest.open("r", encoding="utf-8") as stream:
        for line in stream:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                print("Warning: skipped malformed manifest line", file=sys.stderr)
                continue
            haystack = (item.get("path","") + " " + item.get("repository","")).casefold()
            if all(term in haystack for term in terms):
                print(json.dumps(item, ensure_ascii=False))
                matches += 1
    print(f"Matches: {matches}", file=sys.stderr)
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("add")
    p.add_argument("directory"); p.add_argument("--repo",default="local/unregistered")
    p.add_argument("--output"); p.add_argument("--sign-key"); p.add_argument("--encrypt-to")
    p.set_defaults(func=add)
    p = sub.add_parser("search")
    p.add_argument("manifest"); p.add_argument("query",nargs="+"); p.set_defaults(func=search)
    args = parser.parse_args()
    return args.func(args)

if __name__ == "__main__":
    raise SystemExit(main())
