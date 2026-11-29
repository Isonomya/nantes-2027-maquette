# Reprise : publier la maquette dans l'organisation Isonomya

**État au 2026-11-29, 20 h.** **Terminé.** La maquette est en ligne sur https://isonomya.github.io/nantes-2027-maquette/ et se redéploie automatiquement à chaque push.

## Ce qui est fait

| Étape | État |
|---|---|
| Dépôt `Isonomya/nantes-2027-maquette` créé (public) | Fait |
| `megacles` ajouté à l'équipe Dev avec admin sur le dépôt | Fait |
| Code poussé sur `main` | **Fait** — commit `02a3797` |
| Workflow `.github/workflows/pages.yml` | **Fait** |
| Pages activé | **Fait** |
| Site en ligne, vérifié | **Fait** — HTTP 200, 200 marqueurs, 4 parcours testés |

## Ce qui a débloqué le push : SSH, pas le jeton

Le PAT fin de grain de `megacles` est en **lecture seule** : l'écriture échoue sur tous les dépôts, y compris ceux du compte personnel. Ajouter `megacles` à l'équipe Dev admin n'y change rien — le blocage est dans la portée du jeton, pas dans le rôle du compte.

Le `~/.ssh/config` contient déjà un alias dédié :

```
Host megacles-isonomia
   HostName github.com
   User git
   IdentityFile ~/.ssh/megacles_ed25519
   IdentitiesOnly yes
```

Le remote l'utilise, ce qui évite toute variable d'environnement :

```cmd
cd C:\Users\user\Perso\Isonomia\DeV\maquette
git remote set-url isonomya git@megacles-isonomia:Isonomya/nantes-2027-maquette.git
git push isonomya main
```

## Ce qui a débloqué Pages

Le premier run du workflow a échoué :

```
HttpError: Resource not accessible by integration
Create Pages site failed
```

Le `GITHUB_TOKEN` d'Action ne peut pas **créer** un site Pages sur un dépôt d'organisation — seulement le mettre à jour une fois qu'il existe. L'activation a été faite à la main (Settings → Pages → Source « GitHub Actions »), puis le workflow a réussi.

**Ensuite, plus rien à faire** : chaque push sur `main` republie automatiquement.

## Le dépôt local

`C:\Users\user\Perso\Isonomia\DeV\maquette\` — branche `main`.

Deux remotes :
- `origin` → `https://github.com/isonomya/nantes-2027-maquette.git` (miroir personnel)
- `isonomya` → `git@megacles-isonomia:Isonomya/nantes-2027-maquette.git` (dépôt de l'organisation)

## Le bundle, si le dépôt local disparaît

`nantes-2027-maquette.bundle` contient tout l'historique, vérifié (`git bundle verify` → *is okay*).

```cmd
git clone nantes-2027-maquette.bundle nantes-2027-maquette
cd nantes-2027-maquette
git remote set-url origin git@megacles-isonomia:Isonomya/nantes-2027-maquette.git
git push -u origin main
```

## Ce qui reste ouvert

- Décider si `isonomya/nantes-2027-maquette` est supprimé ou conservé comme miroir
- Si un nom de domaine propre est voulu, l'ajouter dans Settings → Pages → Custom domain
- Le test quartier (Q-27) : montrer la maquette à des habitants d'un QPV nantais avant d'engager le développement réel

## Pourquoi le jeton ne marchait pas, et ce qui a marché

Le jeton fin de grain est en **lecture seule** : l'écriture échoue sur tous les dépôts, y compris ceux du compte personnel. Ce n'était donc pas un problème de droits sur l'organisation — ajouter `megacles` à l'équipe Dev n'y change rien, puisque le blocage est dans la portée du jeton, pas dans le rôle du compte.

**La solution qui a fonctionné : SSH.** La clé `~/.ssh/megacles_ed25519` s'authentifie comme `megacles` et porte les droits du compte, pas ceux d'un jeton bridé.

Le `~/.ssh/config` contient déjà un alias dédié :

```
Host megacles-isonomia
   HostName github.com
   User git
   IdentityFile ~/.ssh/megacles_ed25519
   IdentitiesOnly yes
```

Le remote l'utilise, ce qui évite toute variable d'environnement :

```cmd
cd C:\Users\user\Perso\Isonomia\DeV\maquette
git remote set-url isonomya git@megacles-isonomia:Isonomya/nantes-2027-maquette.git
git push isonomya main
```

Résultat : `* [new branch] main -> main`, puis `7f9b18b..341e2f1 main -> main`, et `Everything up-to-date` au push suivant.

## Ce qui reste : activer Pages (un clic)

Le workflow a échoué à l'étape « Configurer Pages » :

```
HttpError: Resource not accessible by integration
Create Pages site failed
```

Le jeton d'Action (`GITHUB_TOKEN`) n'a pas le droit de **créer** un site Pages sur un dépôt d'organisation. Il peut le mettre à jour une fois qu'il existe, pas le créer.

**La marche à suivre, une seule fois :**

1. Ouvrir https://github.com/Isonomya/nantes-2027-maquette/settings/pages
2. **Source** : choisir `GitHub Actions` (surtout pas « Deploy from a branch »)
3. Aller sur https://github.com/Isonomya/nantes-2027-maquette/actions
4. Ouvrir « Déploiement GitHub Pages » → **Re-run all jobs**

L'adresse sera https://isonomya.github.io/nantes-2027-maquette/

Ensuite, chaque `git push` sur `main` republie automatiquement, sans aucune intervention.

## Le dépôt local

`C:\Users\user\Perso\Isonomia\DeV\maquette\` — branche `main`, sept commits :

```
7f9b18b  Workflow GitHub Pages : active et deploie automatiquement
e5a7256  Test d ecriture reel : le jeton est en lecture seule
72391b1  Diagnostic precis : jeton scope sur un depot, pas sur l organisation
37900fb  Script de test du jeton GitHub et gitignore
2a58eff  Note de reprise : blocage des droits Isonomya et deux voies de deblocage
250c9b4  README : sources des donnees, structure, ce que la maquette ne fait pas
7b46657  Retrait bas a 7rem : la barre de navigation ne masque plus le contenu
888c5f4  Maquette Nantes 2027 : perimetre essentiel
```

Deux remotes :
- `origin` → `https://github.com/isonomya/nantes-2027-maquette.git` (HTTPS, fonctionne)
- `isonomya` → `git@github.com:Isonomya/nantes-2027-maquette.git` (SSH, fonctionne)

## Le bundle, si le dépôt local disparaît

`nantes-2027-maquette.bundle` contient tout l'historique, vérifié (`git bundle verify` → *is okay*).

```cmd
git clone nantes-2027-maquette.bundle nantes-2027-maquette
cd nantes-2027-maquette
git remote set-url origin git@github.com:Isonomya/nantes-2027-maquette.git
git push -u origin main
```

## Après l'activation

- Vérifier que https://isonomya.github.io/nantes-2027-maquette/ répond 200
- Décider si `isonomya/nantes-2027-maquette` est supprimé ou conservé comme miroir
- Si un nom de domaine propre est voulu, l'ajouter dans Settings → Pages → Custom domain
