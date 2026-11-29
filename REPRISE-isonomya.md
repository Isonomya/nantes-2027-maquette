# Reprise : publier la maquette dans l'organisation Isonomya

**État au 2026-11-29.** La maquette est terminée et publiée sur `isonomya/nantes-2027-maquette` (GitHub Pages : https://isonomya.github.io/nantes-2027-maquette/). Le transfert vers `Isonomya` est bloqué par la portée du jeton, pas par le code.

## Diagnostic exact

Le dépôt `Isonomya/nantes-2027-maquette` existe (créé le 2026-11-29, vide, public, branche `main`). Le push échoue quand même :

```
remote: Permission to Isonomya/nantes-2027-maquette.git denied to megacles.
fatal: ... The requested URL returned error: 403
```

**Le jeton est en lecture seule.** Preuve : l'écriture échoue sur *tous* les dépôts visibles, y compris ceux du compte personnel.

| Test | Résultat |
|---|---|
| `GET /user` | `megacles` (id 125744953) — jeton valide |
| `GET /repos/Isonomya/nantes-2027-maquette` | 200, `permissions: {admin: true, push: true, ...}` |
| `PUT /repos/Isonomya/nantes-2027-maquette/contents/.probe` | **403 « Resource not accessible by personal access token »** |
| `PUT /repos/Isonomya/isonomia/contents/.probe` | **403** (même erreur) |
| `PUT /repos/megacles/starter-workflows/contents/.probe` | **403** (même erreur) |
| `POST /orgs/Isonomya/repos` | 403 « You need admin access to the organization » |

**Ce que ça signifie** : les `permissions` renvoyées par l'API décrivent le rôle du *compte* `megacles` dans l'organisation (il est bien admin), pas les droits du *jeton*. Le jeton lui-même n'a pas la permission `Contents: Read and write`.

Deux causes possibles, toutes deux dans la configuration du jeton :

1. **`Contents` est réglé sur `Read`** au lieu de `Read and write`
2. **`Repository access` est sur « Only select repositories »** et le nouveau dépôt n'est pas dans la sélection

## La correction, en une minute

1. Ouvrir https://github.com/settings/personal-access-tokens
2. Cliquer sur le jeton utilisé → **Edit**
3. Vérifier deux champs :
   - **Repository access** → `All repositories` (ou ajouter `Isonomya/nantes-2027-maquette` à la sélection)
   - **Permissions → Repository permissions → Contents** → `Read and write`
4. **Save**, puis relancer :

```cmd
cd C:\Users\user\Perso\Isonomia\DeV\maquette
python test-token.py --ecrire
git push isonomya main
```

Le script a maintenant un mode `--ecrire` qui teste réellement l'écriture (crée puis supprime un fichier témoin) avant de tenter le push.

## Pourquoi le jeton ne peut pas créer de dépôt

Même avec `Contents: Read and write`, un jeton fin de grain rattaché au compte personnel ne peut pas créer de dépôt dans une organisation. Il faut, dans **Organization permissions**, `Administration: Read and write`. C'est pour ça que la création à la main était la bonne approche — et elle a marché.

## Historique du diagnostic

Les tentatives précédentes avaient conclu à tort que le jeton avait les pleins droits, en lisant le champ `permissions` de la réponse API. Ce champ décrit le rôle du compte, pas la portée du jeton. La correction est dans le script : il teste désormais l'écriture réelle.

## Le dépôt local est prêt

`C:\Users\user\Perso\Isonomia\DeV\maquette\` contient un dépôt Git complet, branche `main` :

```
72391b1  Diagnostic precis : jeton scope sur un depot, pas sur l organisation
37900fb  Script de test du jeton GitHub et gitignore
2a58eff  Note de reprise : blocage des droits Isonomya et deux voies de deblocage
250c9b4  README : sources des donnees, structure, ce que la maquette ne fait pas
7b46657  Retrait bas a 7rem : la barre de navigation ne masque plus le contenu
888c5f4  Maquette Nantes 2027 : perimetre essentiel
```

Deux remotes : `origin` (isonomya, fonctionnel) et `isonomya` (Isonomya, URL corrigée, en attente des droits).

## Le bundle, si le dépôt local disparaît

`nantes-2027-maquette.bundle` contient tout l'historique, vérifié (`git bundle verify` → *is okay*).

```cmd
git clone nantes-2027-maquette.bundle nantes-2027-maquette
cd nantes-2027-maquette
git remote set-url origin https://github.com/Isonomya/nantes-2027-maquette.git
git push -u origin main
```

## Après le push

- Activer Pages : Settings → Pages → Source `main` / `/ (root)`
- L'adresse devient https://isonomya.github.io/nantes-2027-maquette/
- Mettre à jour le README avec la nouvelle adresse
- Décider si `isonomya/nantes-2027-maquette` est supprimé ou conservé comme miroir
