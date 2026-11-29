# Reprise : publier la maquette dans l'organisation Isonomya

**État au 2026-11-29.** La maquette est terminée et publiée sur `isonomya/nantes-2027-maquette` (GitHub Pages : https://isonomya.github.io/nantes-2027-maquette/). Le transfert vers `Isonomya` est bloqué par les droits du jeton, pas par le code.

## Ce qui bloque, précisément

Trois refus successifs de l'API GitHub, tous avec le jeton `megacles` :

| Tentative | Réponse |
|---|---|
| Créer `Isonomya/nantes-2027-maquette` | `403 — You need admin access to the organization before adding a repository to it.` |
| Transférer `isonomya/nantes-2027-maquette` vers `Isonomya` | `403 — Resource not accessible by personal access token.` |
| Lister les dépôts de l'organisation | `403 — The 'Isonomya' organization forbids access via a fine-grained personal access tokens if the token's lifetime is greater than 366 days.` |

Et `GET /user/orgs` avec ce jeton renvoie `[]` : **le jeton n'a aucune appartenance d'organisation visible**. Il est authentifié comme `megacles` (id 125744953), mais il ne porte pas les droits nécessaires sur `Isonomya`.

## Deux voies

### Voie A — créer le dépôt à la main, puis pousser (le plus rapide)

1. Ouvrir https://github.com/organizations/Isonomya/repositories/new
2. Nom : `nantes-2027-maquette` — Visibilité : **Public** (nécessaire pour GitHub Pages gratuit)
3. Ne rien initialiser (pas de README, pas de .gitignore) : le dépôt doit être vide
4. Puis, dans `C:\Users\user\Perso\Isonomia\DeV\maquette\` :

```cmd
git remote add isonomya https://github.com/Isonomya/nantes-2027-maquette.git
git push isonomya main
```

5. Activer Pages : Settings → Pages → Source `main` / `/ (root)`
6. L'adresse devient https://isonomya.github.io/nantes-2027-maquette/

### Voie B — réparer le jeton

1. Vérifier que `megacles` est bien membre de `Isonomya` avec le rôle **Owner** ou un rôle qui autorise la création de dépôts
2. Créer un jeton fin de grain sur https://github.com/settings/personal-access-tokens avec :
   - **Expiration ≤ 366 jours** (l'organisation refuse au-delà)
   - Accès à l'organisation `Isonomya`, permission `Administration: Read and write` et `Contents: Read and write`
3. Rejouer la création du dépôt et le push

## Le dépôt local est prêt

`C:\Users\user\Perso\Isonomia\DeV\maquette\` contient un dépôt Git complet, trois commits, branche `main` :

```
250c9b4  README : sources des donnees, structure, ce que la maquette ne fait pas
7b46657  Retrait bas a 7rem : la barre de navigation ne masque plus le contenu
888c5f4  Maquette Nantes 2027 : perimetre essentiel
```

Deux remotes sont configurés : `origin` (isonomya) et `isonomya` (Isonomya, à pousser).

## Le bundle, si le dépôt local disparaît

`nantes-2027-maquette.bundle` contient tout l'historique, vérifié (`git bundle verify` → *is okay*). Pour le restaurer ailleurs :

```cmd
git clone nantes-2027-maquette.bundle nantes-2027-maquette
cd nantes-2027-maquette
git remote set-url origin https://github.com/Isonomya/nantes-2027-maquette.git
git push -u origin main
```

## Ce qu'il reste à faire après le transfert

- Mettre à jour le README avec la nouvelle adresse Pages
- Décider si `isonomya/nantes-2027-maquette` est supprimé ou conservé comme miroir
- Si un nom de domaine propre est voulu (`nantes2027.fr` par exemple), l'ajouter dans Settings → Pages → Custom domain
