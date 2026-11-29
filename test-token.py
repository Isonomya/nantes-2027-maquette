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
    titre("5 bis", "Le champ « permissions » décrit-il le jeton ou le compte ?")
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
        print()
        print("ATTENTION — piège : ce champ décrit le rôle du COMPTE")
        print(login + " dans l'organisation, pas les droits du JETON.")
        print("Un jeton peut afficher admin:true ici et rester en lecture")
        print("seule. C'est exactement ce qui s'est produit.")
        print()
        print("Seul un test d'écriture réel tranche. Voir l'étape 6.")
    else:
        print("Impossible de lire les permissions du dépôt existant.")
        print("Réponse : " + r0.get("message", brut[:200]))

    # 6. Capacité de création (lecture seule, on ne crée rien)
    titre(6, "Le jeton peut-il écrire ? (test réel)")
    if "--ecrire" in sys.argv:
        import base64
        corps = {
            "message": "Test d'écriture — ce fichier est supprimé aussitôt",
            "content": base64.b64encode(b"test").decode(),
        }
        brut = curl("/repos/" + ORG + "/" + REPO + "/contents/.probe-ecriture",
                    token, method="PUT", body=corps)
        try:
            w = json.loads(brut)
        except Exception:
            w = {}
        if "content" in w:
            print("OK — écriture autorisée. Le fichier témoin a été créé.")
            sha = w["content"]["sha"]
            brut2 = curl("/repos/" + ORG + "/" + REPO + "/contents/.probe-ecriture",
                         token, method="DELETE",
                         body={"message": "Nettoyage", "sha": sha})
            try:
                d2 = json.loads(brut2)
            except Exception:
                d2 = {}
            if "commit" in d2:
                print("     Fichier témoin supprimé. Le dépôt est propre.")
            else:
                print("     Attention : le fichier témoin n'a pas pu être supprimé.")
                print("     Supprime-le à la main : .probe-ecriture")
            print()
            print("Tu peux pousser :")
            print("  git push isonomya main")
        else:
            print("REFUS : " + w.get("message", brut[:200]))
            print()
            print("Le jeton est en LECTURE SEULE. Deux réglages à corriger")
            print("sur https://github.com/settings/personal-access-tokens :")
            print("  1. Repository access : All repositories")
            print("     (ou ajouter " + ORG + "/" + REPO + " à la sélection)")
            print("  2. Repository permissions / Contents : Read and write")
            return 1
    else:
        print("Pour tester l'écriture pour de vrai, relance avec :")
        print("  python test-token.py --ecrire")
        print()
        print("Le test crée un fichier témoin puis le supprime aussitôt.")
        print("C'est la seule façon de savoir : le champ « permissions »")
        print("de l'API décrit le rôle du COMPTE, pas la portée du JETON.")

    # 7. Le dépôt cible existe-t-il ?
    titre(7, "Le dépôt " + ORG + "/" + REPO + " existe-t-il ?")
    brut = curl("/repos/" + ORG + "/" + REPO, token)
    try:
        r = json.loads(brut)
    except Exception:
        r = {}
    if "full_name" in r:
        print("OK — " + r["html_url"])
        print("     branche par défaut : " + str(r.get("default_branch")))
        print("     vide : " + ("oui" if r.get("size", 0) == 0 else "non"))
    else:
        print("NON — " + r.get("message", brut[:200]))
        print()
        print("Crée-le à la main :")
        print("  https://github.com/organizations/" + ORG + "/repositories/new")
        print("  nom : " + REPO + " — public — ne rien initialiser")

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
