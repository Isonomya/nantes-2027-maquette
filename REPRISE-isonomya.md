# Reprise : publier la maquette dans l'organisation Isonomya

**État au 2026-11-29.** La maquette est terminée et publiée sur `isonomya/nantes-2027-maquette` (GitHub Pages : https://isonomya.github.io/nantes-2027-maquette/). Le transfert vers `Isonomya` est bloqué par la portée du jeton, pas par le code.

## Diagnostic exact

Le jeton est un **jeton fin de grain rattaché au dépôt `Isonomya/isonomia`**, pas à l'organisation. Preuve mesurée :

| Test | Résultat | Ce que ça dit |
|---|---|---|
| `GET /user` | `megacles` (id 125744953) | Jeton valide |
| `GET /user/orgs` | `[]` | Aucune appartenance d'organisation visible |
| `GET /orgs/Isonomya` | 200, 1 dépôt public | L'organisation est lisible publiquement |
| `GET /orgs/Isonomya/memberships/megacles` | 403 « You must be a member » | Le jeton n'a pas `Members: Read` |
| `GET /repos/Isonomya/isonomia` → `permissions` | `admin: true, push: true, pull: true` | **Le jeton a les pleins droits sur ce dépôt précis** |
| `POST /orgs/Isonomya/repos` | 403 « You need admin access to the organization » | Création de dépôt impossible |
| `POST /repos/isonomya/.../transfer` | 403 « Resource not accessible by personal access token » | Transfert impossible |

**Conclusion** : le jeton est scopé sur un dépôt, pas sur l'organisation. Un jeton fin de grain a un seul propriétaire de ressource ; rattaché à un dépôt, il ne peut pas agir sur l'organisation elle-même.

## Le piège qui a causé « Repository not found »

Le remote pointait vers `https://github.com/Isonomya/nantes-2027-maquette.git~` — avec un tilde final. Corrigé :

```cmd
git remote set-url isonomya https://github.com/Isonomya/nantes-2027-maquette.git
```

Le tilde venait d'une frappe dans le terminal. Vérifier avec `git remote -v` avant tout push.

## Trois voies

### Voie A — créer le dépôt à la main (le plus rapide, 1 minute)

1. Ouvrir https://github.com/organizations/Isonomya/repositories/new
2. Nom : `nantes-2027-maquette` — Visibilité : **Public** (nécessaire pour Pages gratuit)
3. **Ne rien initialiser** : ni README, ni .gitignore, ni licence. Le dépôt doit être vide.
4. Puis :

```cmd
cd C:\Users\user\Perso\Isonomia\DeV\maquette
git push isonomya main
```

5. Activer Pages : Settings → Pages → Source `main` / `/ (root)`
6. L'adresse devient https://isonomya.github.io/nantes-2027-maquette/

**Pourquoi ça marchera** : le jeton a `admin: true` sur les dépôts de l'organisation. Il ne peut pas *créer* un dépôt, mais il peut *pousser* dans un dépôt existant.

### Voie B — refaire le jeton au niveau de l'organisation

1. Vérifier que `megacles` est **Owner** de `Isonomya` (Settings → People)
2. Créer un jeton sur https://github.com/settings/personal-access-tokens/new avec :
   - **Resource owner : `Isonomya`** (pas le compte personnel — c'est le point clé)
   - **Expiration ≤ 366 jours** (l'organisation refuse au-delà, c'est écrit dans le 403)
   - `Repository access` : All repositories
   - `Organization permissions` → `Administration: Read and write`
   - `Repository permissions` → `Contents: Read and write`
3. Puis `python test-token.py --creer` doit réussir

### Voie C — publier dans le dépôt existant (si A et B échouent)

Le dépôt `Isonomya/isonomia` est le site de l'organisation (branche `gh-pages`). Y ajouter un sous-dossier `nantes-2027/` publierait la maquette sur `isonomia.fr/nantes-2027/`. Le jeton a les droits pour le faire.

**À éviter** : ça mélange la maquette et le site institutionnel, et le déploiement du site pourrait écraser le dossier. À ne faire qu'en dernier recours, et avec l'accord explicite du porteur.

## Le dépôt local est prêt

`C:\Users\user\Perso\Isonomia\DeV\maquette\` contient un dépôt Git complet, branche `main` :

```
37900fb  Script de test du jeton GitHub et gitignore
2a58eff  Note de reprise : blocage des droits Isonomya et deux voies de deblocage
250c9b4  README : sources des donnees, structure, ce que la maquette ne fait pas
7b46657  Retrait bas a 7rem : la barre de navigation ne masque plus le contenu
888c5f4  Maquette Nantes 2027 : perimetre essentiel
```

Deux remotes : `origin` (isonomya) et `isonomya` (Isonomya, URL corrigée).

## Le bundle, si le dépôt local disparaît

`nantes-2027-maquette.bundle` contient tout l'historique, vérifié (`git bundle verify` → *is okay*).

```cmd
git clone nantes-2027-maquette.bundle nantes-2027-maquette
cd nantes-2027-maquette
git remote set-url origin https://github.com/Isonomya/nantes-2027-maquette.git
git push -u origin main
```

## Après le transfert

- Mettre à jour le README avec la nouvelle adresse Pages
- Décider si `isonomya/nantes-2027-maquette` est supprimé ou conservé comme miroir
- Si un nom de domaine propre est voulu, l'ajouter dans Settings → Pages → Custom domain
