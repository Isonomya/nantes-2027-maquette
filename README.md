# nantes-2027-maquette

Maquette statique de la plateforme Nantes 2027 — périmètre essentiel : trouver son bureau de vote, vérifier son inscription, préparer son dossier d'inscription, donner procuration, créer un collectif.

**Aucune donnée n'est collectée.** Rien n'est envoyé nulle part : tout se passe dans le navigateur.

## Voir la maquette

- En ligne : https://isonomya.github.io/nantes-2027-maquette/ *(Pages à activer, voir plus bas)*
- Miroir : https://isonomya.github.io/nantes-2027-maquette/
- En local : ouvrir `index.html` dans un navigateur. Aucun serveur n'est nécessaire.

### Activer GitHub Pages

Le workflow `.github/workflows/pages.yml` déploie automatiquement à chaque push sur `main`. Il ne peut pas créer le site lui-même : le jeton d'Action n'a pas ce droit sur un dépôt d'organisation.

Une seule fois, à la main :

1. Settings → Pages
2. **Source** : `GitHub Actions` (pas « Deploy from a branch »)
3. Relancer le workflow : Actions → « Déploiement GitHub Pages » → Re-run all jobs

Ensuite, chaque push sur `main` republie automatiquement.

## Ce que contient la maquette

| Écran | Ce qu'il fait |
|---|---|
| Où voter | Saisie d'adresse, géocodage réel, calcul du bureau de vote le plus proche, carte des 200 bureaux de Nantes, liste filtrable |
| Vérifier | Mention « voter sans carte électorale », lien vers Ma situation électorale, les deux voies d'inscription |
| S'inscrire | Formulaire qui produit un récapitulatif imprimable, avec les pièces à joindre et la date limite |
| Procuration | Plafonds, qui peut être mandataire, les trois voies, visite à domicile, durée de validité |
| Collectif | Création avec consentement obligatoire, quartier parmi les 12 QPV |

## Sources des données

| Donnée | Source | Licence |
|---|---|---|
| Bureaux de vote (200, avec coordonnées) | `data.nantesmetropole.fr` — découpage géographique des bureaux de vote | Licence Ouverte |
| Géocodage d'adresse | `api-adresse.data.gouv.fr` — API Adresse de l'État | Licence Ouverte |
| Fond de carte | OpenStreetMap via Leaflet | ODbL |
| Dates et règles électorales | `service-public.gouv.fr` (F34240, F1604, R51788, R58939, R16024) | — |

Les dates portent leur source et leur date de vérification à l'écran.

## Ce que la maquette ne fait pas

- Elle n'enregistre aucun contact, aucune adresse, aucune donnée personnelle.
- Elle n'appelle aucun service officiel : elle oriente vers eux par des liens.
- Elle ne remplace pas le Cerfa 12669*02 ni la demande en ligne officielle.

## Structure

```
index.html      la maquette entière (HTML, CSS, JS inline)
bureaux.json    les 200 bureaux, données brutes de l'open data
bureaux.js      les mêmes données, embarquées pour le repli hors ligne
meta.json       la provenance des données
```

## Développement

Le fichier `index.html` est autonome : pas de build, pas de dépendance à installer. Les seules ressources externes sont Leaflet (CDN) et les deux API publiques.

## Contexte

Cette maquette sert à tester le parcours auprès d'habitants d'un quartier avant d'engager le développement réel. Elle correspond au périmètre essentiel décrit dans le corpus de spécifications (`spec-interface-2027.md`, `spec-couts.md`).
