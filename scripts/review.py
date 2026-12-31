"""Read-only release checks. Never stage, commit, fetch or push."""
import os
import re
import stat
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMOTE = "https://github.com/HuaideJ0hn/cvat_win.git"
ALLOWED = frozenset(""".gitattributes
.gitignore
.githooks/pre-commit
.githooks/pre-push
README.md
LICENSE
THIRD_PARTY_NOTICES.md
CHANGELOG.md
components/export/independent_png.py
components/web/notes.js
components/windows/control.py
components/windows/local_folders.py
components/windows/folders.example.json
components/windows/启动CVAT.cmd
components/windows/关闭CVAT.cmd
components/windows/检查CVAT状态.cmd
components/windows/查看初始密码.cmd
patches/windows.py
scripts/build.py
scripts/review.py
docs/usage.md
docs/maintenance.md
tests/test_export.py
tests/test_folders.py
tests/test_review.py""".splitlines())
DIRS = {parent.as_posix() for name in ALLOWED for parent in Path(name).parents if parent != Path(".")}
LIMIT = 96 * 1024
RULES = {
    "machine path": r"(?<![a-z0-9_])[a-z]:[\\/]|\\\\[a-z0-9_.-]+\\|/(?:Users|home|mnt|media)/",
    "account or email": r"[\w.+-]+@[\w.-]+\.[a-z]{2,}|https?://[^\s/]+@",
    "private address": r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.(?:\d{1,3}\.){1,2}\d{1,3}\b",
    "credentials": r"(?<!\w)(?:password|passwd|pwd|token|api[_-]?key|secret(?:_key)?|authorization|cookie)\s*['\"]?\s*[:=]\s*\S|-----BEGIN [A-Z ]*PRIVATE KEY|(?:gh[pousr]_|github_pat_|sk-|AKIA)[a-z0-9_-]{14,}|bearer\s+\S{8,}",
    "data payload": r"data:[\w/+.~-]+;base64,|[a-z0-9+/=]{100,}|(?:\b\d+\s*[, ]\s*){25,}|<mask\s+|<annotations\s*>|version https://git[-]lfs",
    "private task or media": r"/(?:jobs|tasks|projects)/\d+|[\w.-]+\.(?:png|jpe?g|dcm|dicom|tiff?|nii|bmp|webp)\b",
    "sensitive record": r"\b(?:Patient(?:Name|ID)|StudyInstance[U]ID|Accession[N]umber)\b|病[历例]号|患者[姓]名",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def inspect(data, label):
    require(len(data) <= LIMIT, label + " exceeds limit")
    text = data.decode("utf-8")
    require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", text), label + " non-text")
    for reason, pattern in RULES.items():
        hit = re.search(pattern, text, re.I)
        if hit:
            line = text.count("\n", 0, hit.start()) + 1
            raise ValueError(f"{label}:{line} possible {reason}")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def regular(path):
    info = path.lstat()
    require(not path.is_symlink() and not (getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT), "Link or reparse point blocked")
    return info


def worktree():
    seen = set()
    def walk(folder):
        for entry in folder.iterdir():
            name = entry.relative_to(ROOT).as_posix()
            if name == ".git":
                continue
            info = regular(entry)
            if name in DIRS and stat.S_ISDIR(info.st_mode):
                walk(entry)
                continue
            require(name in ALLOWED, "Unexpected local file or directory (name suppressed)")
            require(stat.S_ISREG(info.st_mode) and info.st_size <= LIMIT and info.st_nlink == 1,
                    "Not a small standalone file")
            data = entry.read_bytes()
            inspect(data, name)
            seen.add(name)
            print(sha256(data).hexdigest()[:12], len(data), name)
    regular(ROOT)
    walk(ROOT)
    require(seen == ALLOWED, "Missing reviewed files")


def snapshot(commit=None):
    rows = (git("ls-tree", "-r", "-z", commit) if commit
            else git("ls-files", "--stage", "-z"))
    seen = set()
    for row in rows.split(b"\0"):
        if not row:
            continue
        meta, raw = row.split(b"\t", 1)
        name = raw.decode()
        require(name in ALLOWED and name not in seen, "Unexpected Git path")
        seen.add(name)
        mode, second, third = meta.split()
        require(mode in (b"100644", b"100755"), "Link or submodule blocked")
        if commit:
            require(second == b"blob", "Unexpected tree item")
            oid = third
        else:
            require(third == b"0", "Unmerged file")
            oid = second
        require(int(git("cat-file", "-s", oid.decode())) <= LIMIT, "Oversized blob")
        inspect(git("cat-file", "blob", oid.decode()), name)
    require(seen == ALLOWED, "Incomplete Git snapshot")


def outgoing(remote, url, updates):
    require(remote == "origin" and url == REMOTE, "Wrong remote")
    require(len(updates) == 1, "Review exactly one branch at a time")
    local, tip, target, base = updates[0].split()
    require(local == target == "refs/heads/main", "Only main is allowed")
    require(re.fullmatch("[0-9a-f]{40}", tip) and re.fullmatch("[0-9a-f]{40}", base)
            and int(tip, 16) and int(base, 16), "Creation or deletion blocked")
    require(git("rev-parse", "origin/main").decode().strip() == base, "Fetch and review upstream")
    git("merge-base", "--is-ancestor", base, tip)
    for rev in git("rev-list", f"{base}..{tip}").decode().splitlines():
        for kind in ("%an <%ae>", "%cn <%ce>"):
            identity = git("show", "-s", "--format=" + kind, rev).decode().strip()
            require(re.fullmatch(r"HuaideJ0hn <(?:\d+\+)?HuaideJ0hn@users\.noreply\.github\.com>",
                                 identity, re.I), "Check author and committer privacy")
        inspect(git("show", "-s", "--format=%B", rev), "commit message")
        snapshot(rev)
    require(os.environ.get("CVAT_APPROVED_COMMIT") == tip, "No approval for this exact commit")


if __name__ == "__main__":
    try:
        mode = sys.argv[1] if len(sys.argv) > 1 else "worktree"
        if mode == "worktree":
            worktree()
        elif mode == "index":
            snapshot()
        elif mode == "outgoing":
            outgoing(sys.argv[2], sys.argv[3], sys.stdin.readlines())
        else:
            raise ValueError("Unknown mode")
        print("PASS", mode, len(ALLOWED), "allowed paths")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"BLOCKED: {exc}")
