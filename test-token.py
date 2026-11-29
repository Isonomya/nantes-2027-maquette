#!/usr/bin/env python3
"""
Check a GitHub token against the permissions the Nantes 2027 mockup needs.

Usage:
    python test-token.py                  # reads the token from .token or GITHUB_TOKEN_NEW
    python test-token.py ghp_xxxxx        # token passed as an argument
    python test-token.py --ecrire         # also performs a real write test

What the script checks, in order:
  1. The token is valid and who it belongs to
  2. Its declared scopes
  3. The organisations whose membership it can see
  4. Read access to the Isonomya organisation
  5. The account role in Isonomya
  6. Whether the token can actually write (real test, opt-in)
  7. Whether the target repository exists

The script creates nothing unless --ecrire is passed, and then it removes
the probe file immediately.
"""

import json
import os
import subprocess
import sys

# The Windows console defaults to cp1252: force UTF-8 so accented characters
# and arrows do not crash the output.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

API = "https://api.github.com"
ORG = "Isonomya"
REPO = "nantes-2027-maquette"


def curl(path, token, method="GET", body=None, head=False):
    """Call the GitHub API. -k because this machine's certificate store
    rejects GitHub's TLS chain (Missing Authority Key Identifier)."""
    cmd = ["curl", "-s", "-k", "-X", method,
           "-H", "Authorization: Bearer " + token,
           "-H", "User-Agent: test-token-nantes2027",
           "-H", "Accept: application/vnd.github+json"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    if head:
        cmd += ["-I"]
    cmd.append(API + path)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
    return r.stdout


def read_token():
    # Options (--ecrire) are not tokens: skip anything starting with a dash.
    for arg in sys.argv[1:]:
        if not arg.startswith("-"):
            return arg.strip()
    env = os.environ.get("GITHUB_TOKEN_NEW", "").strip()
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, ".token")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    return ""


def title(n, text):
    print()
    print("=" * 62)
    print("  " + str(n) + ". " + text)
    print("=" * 62)


def main():
    token = read_token()
    if not token:
        print("No token found.")
        print()
        print("Three ways to provide it:")
        print("  python test-token.py ghp_xxxxxxxx")
        print("  set GITHUB_TOKEN_NEW=ghp_xxxxxxxx  then  python test-token.py")
        print("  write the token into the .token file next to this script")
        return 2

    print("Token of " + str(len(token)) + " characters, prefix " + token[:4] + "...")

    # 1. Identity
    title(1, "Is the token valid, and who does it belong to?")
    raw = curl("/user", token)
    try:
        d = json.loads(raw)
    except Exception:
        print("Unreadable response: " + raw[:200])
        return 1
    if "login" not in d:
        print("REFUSED: " + d.get("message", raw[:200]))
        print()
        print("The token is invalid, expired, or revoked.")
        return 1
    login = d["login"]
    print("OK - connected as: " + login + "  (id " + str(d["id"]) + ")")
    print("     account type: " + d.get("type", "?"))

    # 2. Scopes
    title(2, "Which scopes does the token declare?")
    headers = curl("/user", token, head=True)
    scopes = ""
    for line in headers.splitlines():
        if line.lower().startswith("x-oauth-scopes:"):
            scopes = line.split(":", 1)[1].strip()
    if scopes:
        print("Classic scopes: " + scopes)
    else:
        print("No classic scope declared.")
        print("This is normal for a fine-grained token: its rights are")
        print("attached to per-repository or per-organisation permissions,")
        print("not to global scopes.")

    # 3. Organisations
    title(3, "Which organisations' membership can the token see?")
    raw = curl("/user/orgs", token)
    try:
        orgs = json.loads(raw)
    except Exception:
        orgs = []
    if isinstance(orgs, list) and orgs:
        for o in orgs:
            print("  - " + o["login"])
    else:
        print("  (none)")
        print()
        print("If Isonomya does not appear here, two causes are possible:")
        print("  - the account is not a member of the organisation")
        print("  - the fine-grained token lacks the permission")
        print("    'Organization permissions / Members: Read'")

    # 4. Organisation access
    title(4, "Does the token reach the " + ORG + " organisation?")
    raw = curl("/orgs/" + ORG, token)
    try:
        o = json.loads(raw)
    except Exception:
        o = {}
    if "login" in o:
        print("OK - organisation found: " + o["login"])
        print("     " + str(o.get("description", "")))
        print("     public repositories: " + str(o.get("public_repos", "?")))
    else:
        print("REFUSED: " + o.get("message", raw[:200]))
        print()
        if "366" in str(o.get("message", "")):
            print("This is the earlier blocker: the organisation refuses")
            print("fine-grained tokens whose lifetime exceeds 366 days.")
            print("Recreate the token with an expiry of 366 days or less.")
        return 1

    # 5. Role
    title(5, "What role does the account have in " + ORG + "?")
    raw = curl("/orgs/" + ORG + "/memberships/" + login, token)
    try:
        m = json.loads(raw)
    except Exception:
        m = {}
    if "role" in m:
        print("OK - role: " + m["role"] + "  (state: " + m.get("state", "?") + ")")
        if m["role"] != "admin":
            print()
            print("Warning: only the admin role allows creating a repository")
            print("in the organisation. With the member role, an owner has to")
            print("create the repository by hand.")
    else:
        print("REFUSED: " + m.get("message", raw[:200]))
        print()
        print("This refusal does not necessarily mean the account is not a")
        print("member. It means the token lacks the organisation permission")
        print("'Members: Read'. See step 5 bis.")

    # 5 bis. Real token scope
    title("5 bis", "Does the 'permissions' field describe the token or the account?")
    raw = curl("/repos/" + ORG + "/isonomia", token)
    try:
        r0 = json.loads(raw)
    except Exception:
        r0 = {}
    perms = r0.get("permissions") or {}
    if perms:
        print("On the existing repository " + ORG + "/isonomia:")
        for k in ("admin", "maintain", "push", "triage", "pull"):
            if k in perms:
                print("   " + k + " : " + str(perms[k]))
        print()
        print("WARNING - trap: this field describes the role of the ACCOUNT")
        print(login + " in the organisation, not the rights of the TOKEN.")
        print("A token can show admin:true here and still be read-only.")
        print("That is exactly what happened.")
        print()
        print("Only a real write test settles it. See step 6.")
    else:
        print("Could not read the permissions of the existing repository.")
        print("Response: " + r0.get("message", raw[:200]))

    # 6. Write capability (real test, opt-in)
    title(6, "Can the token write? (real test)")
    if "--ecrire" in sys.argv:
        import base64
        payload = {
            "message": "Write test - this file is deleted immediately",
            "content": base64.b64encode(b"test").decode(),
        }
        raw = curl("/repos/" + ORG + "/" + REPO + "/contents/.probe-ecriture",
                   token, method="PUT", body=payload)
        try:
            w = json.loads(raw)
        except Exception:
            w = {}
        if "content" in w:
            print("OK - write allowed. The probe file was created.")
            sha = w["content"]["sha"]
            raw2 = curl("/repos/" + ORG + "/" + REPO + "/contents/.probe-ecriture",
                        token, method="DELETE",
                        body={"message": "Cleanup", "sha": sha})
            try:
                d2 = json.loads(raw2)
            except Exception:
                d2 = {}
            if "commit" in d2:
                print("     Probe file deleted. The repository is clean.")
            else:
                print("     Warning: the probe file could not be deleted.")
                print("     Delete it by hand: .probe-ecriture")
            print()
            print("You can push:")
            print("  git push isonomya main")
        else:
            print("REFUSED: " + w.get("message", raw[:200]))
            print()
            print("The token is READ-ONLY. Two settings to fix")
            print("at https://github.com/settings/personal-access-tokens:")
            print("  1. Repository access: All repositories")
            print("     (or add " + ORG + "/" + REPO + " to the selection)")
            print("  2. Repository permissions / Contents: Read and write")
            return 1
    else:
        print("To test writing for real, run again with:")
        print("  python test-token.py --ecrire")
        print()
        print("The test creates a probe file then deletes it immediately.")
        print("It is the only way to know: the API 'permissions' field")
        print("describes the ACCOUNT role, not the TOKEN scope.")

    # 7. Does the target repository exist?
    title(7, "Does the " + ORG + "/" + REPO + " repository exist?")
    raw = curl("/repos/" + ORG + "/" + REPO, token)
    try:
        r = json.loads(raw)
    except Exception:
        r = {}
    if "full_name" in r:
        print("OK - " + r["html_url"])
        print("     default branch: " + str(r.get("default_branch")))
        # The 'size' field lags behind; list the root instead.
        raw2 = curl("/repos/" + ORG + "/" + REPO + "/contents/", token)
        try:
            entries = json.loads(raw2)
        except Exception:
            entries = None
        if isinstance(entries, list):
            print("     files at root: " + str(len(entries)))
        else:
            print("     files at root: unknown (repository may be empty)")
    else:
        print("NO - " + r.get("message", raw[:200]))
        print()
        print("Create it by hand:")
        print("  https://github.com/organizations/" + ORG + "/repositories/new")
        print("  name: " + REPO + " - public - do not initialise")

    # Verdict
    title("OK", "Verdict")
    print("The token is valid and sees the " + ORG + " organisation.")
    print()
    print("Next step:")
    print("  git remote set-url isonomya git@megacles-isonomia:" + ORG + "/" + REPO + ".git")
    print("  git push isonomya main")
    print()
    print("If the push fails with 403, the token is read-only: push over SSH")
    print("with the megacles-isonomia alias instead.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
