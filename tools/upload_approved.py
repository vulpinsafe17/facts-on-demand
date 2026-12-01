"""Uploads work to GitHub, but only work the owner has approved (owner decision 2026-12-01: "vid godkannande").

  python tools/upload_approved.py --round B [--check]

1. The round must be marked APPROVED in films/PRODUCTION-RULES.md, and no newer round may be among the commits without approval
   (a round without approval is named "Round X" in the commit messages).
2. Safety check of everything that would be uploaded: no voice, .env, backups, keys, private e-mail addresses or huge files.
3. Push with retries (the network drops sometimes), then check that GitHub really has the commit.
--check stops before the push."""
import argparse, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BRANCH = "claude/clever-newton-sq016i"
BAD_PATH = re.compile(r"(^|/)\.env($|\.(?!example))|(^|/)voice/|(^|/)output/|s.kerhets.?kopia|credential|\.(pem|key|pfx)$", re.I)
SECRET = re.compile(r"\bsk[-_][A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}")
OK_MAIL = re.compile(r"@(anthropic\.com|users\.noreply\.github\.com|example\.(com|org))$", re.I)
MAX_MB = 50


def git(*a, check=True):
    p = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=ROOT, capture_output=True)
    if check and p.returncode:
        sys.exit("git " + a[0] + " failed: " + p.stderr.decode("utf-8", "replace").strip())
    return p.stdout.decode("utf-8", "replace")


def remote():
    env = dict(os.environ, GCM_GITHUB_AUTHMODES="browser", GIT_TERMINAL_PROMPT="0")
    for n in range(6):
        p = subprocess.run(["git", "ls-remote", "origin", "refs/heads/" + BRANCH], cwd=ROOT, capture_output=True, env=env)
        if p.returncode == 0:
            return (p.stdout.decode().split() or [""])[0]
        print("no contact with GitHub, trying again", flush=True)
        time.sleep(10 * (n + 1))
    sys.exit("STOPPED: GitHub cannot be reached. Nothing was uploaded.")


def problems(base):
    out = []
    for f in [x for x in git("diff", "--name-only", "--diff-filter=d", "-z", base, "HEAD").split("\0") if x]:
        if BAD_PATH.search(f):
            out.append("private file: " + f)
        size = int(git("cat-file", "-s", "HEAD:" + f).strip())
        if size > MAX_MB * 1e6:
            out.append(f"too large ({size // 10**6} MB): {f}")
    for c in git("rev-list", f"{base}..HEAD").split():                  # every commit: deleted files stay in the history
        for f in [x for x in git("show", "--name-only", "--format=", "--diff-filter=d", "-z", c).split("\0") if x.strip()]:
            if BAD_PATH.search(f.strip()):
                out.append(f"private file in {c[:7]}: {f.strip()}")
        for line in git("show", "--format=%an <%ae>%n%cn <%ce>%n%B", "-U0", c).splitlines():
            if line.startswith("-"):
                continue
            if SECRET.search(line):
                out.append(f"looks like a key in {c[:7]}")
            if any(not OK_MAIL.search(m) for m in EMAIL.findall(line)):
                out.append(f"private e-mail address in {c[:7]}")
    return sorted(set(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if git("status", "--porcelain").strip():
        sys.exit("STOPPED: there is unsaved work. Commit it first.")
    rules = open(os.path.join(ROOT, "films", "PRODUCTION-RULES.md"), encoding="utf-8").read()
    ok = set(re.findall(r"Round ([A-Z])\b[^\n]*?APPROVED by the owner", rules))
    if a.round.upper() not in ok:
        sys.exit(f"STOPPED: round {a.round} is not marked APPROVED in films/PRODUCTION-RULES.md.")
    base, head = remote(), git("rev-parse", "HEAD").strip()
    if not base:
        sys.exit("STOPPED: the branch does not exist on GitHub.")
    if base == head:
        print("GitHub already has everything.")
        return
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=ROOT, capture_output=True).returncode:
        sys.exit("STOPPED: GitHub has work that this computer does not have. Never forced.")
    new = set(re.findall(r"^Round ([A-Z])\b", git("log", "--format=%s", f"{base}..HEAD"), re.M)) - ok
    if new:
        sys.exit("STOPPED: not approved yet: round " + ", ".join(sorted(new)))
    bad = problems(base)
    if bad:
        sys.exit("STOPPED by the safety check:\n  " + "\n  ".join(bad))
    n = len(git("rev-list", f"{base}..HEAD").split())
    print(f"safety check OK, {n} commits")
    if a.check:
        return
    env = dict(os.environ, GCM_GITHUB_AUTHMODES="browser", GIT_TERMINAL_PROMPT="0")
    for k in range(6):
        p = subprocess.run(["git", "push", "origin", "HEAD:" + BRANCH], cwd=ROOT, capture_output=True, env=env)
        if p.returncode == 0:
            break
        print("the upload failed, trying again:", p.stderr.decode("utf-8", "replace").strip().splitlines()[-1:], flush=True)
        time.sleep(15 * (k + 1))
    print("UPLOADED " + head[:7] if remote() == head else "NOT UPLOADED: GitHub does not have the commit.")
    sys.exit(0 if remote() == head else 1)


if __name__ == "__main__":
    main()
