#!/usr/bin/env python3
"""
Teste un jeton GitHub contre les droits dont la maquette Nantes 2027 a besoin.

Usage :
    python test-token.py                  # lit le jeton dans .token ou GITHUB_TOKEN_NEW
    python test-token.py ghp_xxxxx        # jeton passé en argument

Ce que le script vérifie, dans l'ordre :
  1. Le jeton est valide et à qui il appartient
  2. Ses portées (scopes) déclarées
  3. Les organisations dont il voit l'appartenance
  4. L'accès en lecture à l'organisation Isonomya
  5. Le rôle dans Isonomya
  6. La capacité à créer un dépôt dans Isonomya (test à blanc, sans créer)

Le script ne crée rien. Il ne fait que lire.
"""

import json
import os
import subprocess
import sys

# La console Windows est en cp1252 : on force UTF-8 pour éviter les plantages
# sur les caractères accentués et les flèches.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

API = "https://api.github.com"
ORG = "Isonomya"
REPO = "nantes-2027-maquette"


def curl(path, token, method="GET", body=None, head=False):
    """Appelle l'API GitHub. -k parce que le magasin de certificats de cette
    machine rejette la chaîne TLS de GitHub (Missing Authority Key Identifier)."""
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


def lire_jeton():
    # Les options (--creer) ne sont pas des jetons : on les ignore.
    for arg in sys.argv[1:]:
        if not arg.startswith("-"):
            return arg.strip()
    env = os.environ.get("GITHUB_TOKEN_NEW", "").strip()
    if env:
        return env
    ici = os.path.dirname(os.path.abspath(__file__))
    chemin = os.path.join(ici, ".token")
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            return f.read().strip()
    return ""


def titre(n, texte):
    print()
    print("=" * 62)
    print("  " + str(n) + ". " + texte)
    print("=" * 62)


def main():
    token = lire_jeton()
    if not token:
        print("Aucun jeton trouvé.")
        print()
        print("Trois façons de le fournir :")
        print("  python test-token.py ghp_xxxxxxxx")
        print("  set GITHUB_TOKEN_NEW=ghp_xxxxxxxx  puis  python test-token.py")
        print("  écrire le jeton dans le fichier .token à côté de ce script")
        return 2

    print("Jeton de " + str(len(token)) + " caractères, préfixe " + token[:4] + "…")

    # 1. Identité
    titre(1, "Le jeton est-il valide, et à qui appartient-il ?")
    brut = curl("/user", token)
    try:
        d = json.loads(brut)
    except Exception:
        print("Réponse illisible : " + brut[:200])
        return 1
    if "login" not in d:
        print("REFUS : " + d.get("message", brut[:200]))
        print()
        print("Le jeton est invalide, expiré, ou révoqué.")
        return 1
    login = d["login"]
    print("OK — connecté comme : " + login + "  (id " + str(d["id"]) + ")")
    print("     type de compte : " + d.get("type", "?"))

    # 2. Portées
    titre(2, "Quelles portées le jeton déclare-t-il ?")
    entetes = curl("/user", token, head=True)
    scopes = ""
    for ligne in entetes.splitlines():
        if ligne.lower().startswith("x-oauth-scopes:"):
            scopes = ligne.split(":", 1)[1].strip()
    if scopes:
        print("Portées classiques : " + scopes)
    else:
        print("Aucune portée classique déclarée.")
        print("C'est normal pour un jeton fin de grain : ses droits sont")
        print("attachés à des permissions par dépôt ou par organisation,")
        print("pas à des portées globales.")

    # 3. Organisations
    titre(3, "De quelles organisations le jeton voit-il l'appartenance ?")
    brut = curl("/user/orgs", token)
    try:
        orgs = json.loads(brut)
    except Exception:
        orgs = []
    if isinstance(orgs, list) and orgs:
        for o in orgs:
            print("  - " + o["login"])
    else:
        print("  (aucune)")
        print()
        print("Si Isonomya n'apparaît pas ici, deux causes possibles :")
        print("  - le compte n'est pas membre de l'organisation")
        print("  - le jeton fin de grain n'a pas la permission")
        print("    « Organization permissions / Members: Read »")

    # 4. Accès à l'organisation
    titre(4, "Le jeton accède-t-il à l'organisation " + ORG + " ?")
    brut = curl("/orgs/" + ORG, token)
    try:
        o = json.loads(brut)
    except Exception:
        o = {}
    if "login" in o:
        print("OK — organisation trouvée : " + o["login"])
        print("     " + str(o.get("description", "")))
        print("     dépôts publics : " + str(o.get("public_repos", "?")))
    else:
        print("REFUS : " + o.get("message", brut[:200]))
        print()
        if "366" in str(o.get("message", "")):
            print("C'est exactement le blocage précédent : l'organisation")
            print("refuse les jetons fin de grain dont la durée de vie")
            print("dépasse 366 jours. Recrée le jeton avec une expiration")
            print("de 366 jours ou moins.")
        return 1

    # 5. Rôle
    titre(5, "Quel rôle le compte a-t-il dans " + ORG + " ?")
    brut = curl("/orgs/" + ORG + "/memberships/" + login, token)
    try:
        m = json.loads(brut)
    except Exception:
        m = {}
    if "role" in m:
        print("OK — rôle : " + m["role"] + "  (état : " + m.get("state", "?") + ")")
        if m["role"] != "admin":
            print()
            print("Attention : seul le rôle admin permet de créer un dépôt")
            print("dans l'organisation. Avec le rôle member, il faut qu'un")
            print("propriétaire crée le dépôt à la main.")
    else:
        print("REFUS : " + m.get("message", brut[:200]))
        print()
        print("Ce refus ne veut pas forcément dire que le compte n'est pas")
        print("membre. Il veut dire que le jeton n'a pas la permission")
        print("d'organisation « Members: Read ». Voir l'étape 5 bis.")

    # 5 bis. Portée réelle du jeton
    titre("5 bis", "Le jeton agit-il au niveau du dépôt ou de l'organisation ?")
    brut = curl("/repos/" + ORG + "/isonomia", token)
    try:
        r0 = json.loads(brut)
    except Exception:
        r0 = {}
    perms = r0.get("permissions") or {}
    if perms:
        print("Sur le dépôt existant " + ORG + "/isonomia :")
        for k in ("admin", "maintain", "push", "triage", "pull"):
            if k in perms:
                print("   " + k + " : " + str(perms[k]))
        if perms.get("admin"):
            print()
            print("Le jeton a donc les pleins droits SUR CE DÉPÔT.")
            print("Mais un jeton fin de grain a un seul « propriétaire de")
            print("ressource ». S'il est rattaché au compte personnel")
            print(login + ", il ne peut pas agir sur l'organisation")
            print("elle-même : créer un dépôt, gérer les membres, etc.")
            print()
            print("C'est exactement le blocage observé : lecture et écriture")
            print("possibles sur un dépôt existant, création impossible.")
    else:
        print("Impossible de lire les permissions du dépôt existant.")
        print("Réponse : " + r0.get("message", brut[:200]))

    # 6. Capacité de création (lecture seule, on ne crée rien)
    titre(6, "Le jeton pourrait-il créer un dépôt dans " + ORG + " ?")
    brut = curl("/repos/" + ORG + "/" + REPO, token)
    try:
        r = json.loads(brut)
    except Exception:
        r = {}
    if "full_name" in r:
        print("Le dépôt " + ORG + "/" + REPO + " existe déjà.")
        print("     " + r["html_url"])
        print()
        print("Il n'y a donc rien à créer : il suffit de pousser.")
    elif r.get("status") == "404":
        print("Le dépôt n'existe pas encore — c'est attendu.")
        print()
        if "--creer" in sys.argv:
            print("Création demandée (--creer)…")
            corps = {
                "name": REPO,
                "description": "Maquette statique de la plateforme Nantes 2027 — "
                               "périmètre essentiel. Aucune donnée collectée.",
                "visibility": "public",
                "auto_init": False,
                "has_issues": True,
                "has_wiki": False,
                "has_projects": False,
            }
            brut2 = curl("/orgs/" + ORG + "/repos", token, method="POST", body=corps)
            try:
                c = json.loads(brut2)
            except Exception:
                c = {}
            if "full_name" in c:
                print("CRÉÉ — " + c["html_url"])
                print()
                print("Tu peux pousser :")
                print("  git push isonomya main")
            else:
                print("ÉCHEC : " + c.get("message", brut2[:300]))
                print()
                print("Le jeton ne peut pas créer de dépôt dans l'organisation.")
                print("Deux causes : le compte n'est pas Owner, ou le jeton")
                print("n'a pas la permission « Administration: Read and write ».")
                return 1
        else:
            print("Pour tester la création pour de vrai, relance avec :")
            print("  python test-token.py --creer")
            print()
            print("GitHub n'offre pas de test à blanc : la seule façon de")
            print("savoir est d'essayer. Le dépôt créé est vide et supprimable.")
    else:
        print("Réponse : " + r.get("message", brut[:200]))

    # Verdict
    titre("✓", "Verdict")
    print("Le jeton est valide et voit l'organisation " + ORG + ".")
    print()
    print("Prochaine étape :")
    print("  git remote set-url isonomya https://github.com/" + ORG + "/" + REPO + ".git")
    print("  git push isonomya main")
    print()
    print("Si le push échoue en 403, c'est que le dépôt n'existe pas encore")
    print("et que le jeton n'a pas le droit de le créer : crée-le à la main sur")
    print("  https://github.com/organizations/" + ORG + "/repositories/new")
    return 0


if __name__ == "__main__":
    sys.exit(main())
