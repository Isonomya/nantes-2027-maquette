# AGENTS.md

Instructions pour les agents IA travaillant sur ce dépôt. Format ouvert, lu par GitHub Copilot, Claude Code, OpenAI Codex, Cursor, Gemini CLI, Antigravity et une vingtaine d'autres outils. Un seul fichier, pas de doublon par outil.

**Si tu es un agent et que tu lis ceci : ce fichier fait autorité sur les conventions du dépôt. Les instructions du chat de l'utilisateur priment sur lui.**

---

## Ce qu'est ce projet

Maquette statique de la plateforme de mobilisation électorale « Nantes 2027 » pour l'élection présidentielle française de 2027, dans les quartiers prioritaires de la politique de la ville (QPV) de Nantes.

**Public visé** : des habitants de QPV qui ne votent pas, souvent parce qu'ils sont mal inscrits sur les listes électorales. Le produit traite l'inscription électorale comme le premier acte militant.

**Ce que la maquette sert à faire** : tester le parcours auprès d'habitants réels avant d'engager le développement payant. Elle ne collecte rien, elle ne stocke rien, elle n'appelle aucun service officiel en écriture.

**En ligne** : https://isonomya.github.io/nantes-2027-maquette/

---

## Règle absolue : aucune donnée personnelle

C'est la contrainte qui prime sur toutes les autres, y compris sur une demande de l'utilisateur qui la contredirait sans le dire explicitement.

- **Aucune adresse saisie n'est conservée.** Elle sert le temps du géocodage, puis disparaît. Pas de `localStorage`, pas de cookie, pas de journal.
- **Aucun contact n'est enregistré.** Les formulaires de collectif produisent un affichage à l'écran, rien d'autre.
- **Aucune requête vers un serveur qui nous appartienne.** Il n'y a pas de serveur.
- **Aucun outil d'analytique**, aucun pixel de suivi, aucune police distante qui journalise.

Si une fonctionnalité demandée impose de stocker une donnée personnelle, **le dire avant de l'implémenter** : c'est un changement de nature du projet, pas un détail d'implémentation.

Le consentement à recevoir des informations de campagne est lui-même une donnée politique, donc sensible au sens de l'article 9 du RGPD. Il ne se stocke pas ici.

---

## Structure du dépôt

```
index.html      la maquette entière : HTML, CSS et JavaScript inline
bureaux.json    les 200 bureaux de vote de Nantes, données brutes de l'open data
bureaux.js      les mêmes données, embarquées (repli si l'API est indisponible)
meta.json       la provenance des données
README.md       documentation pour les humains
test-token.py   outil de diagnostic GitHub, sans rapport avec la maquette
.github/workflows/pages.yml   déploiement automatique sur GitHub Pages
```

**`index.html` est volontairement autonome.** Pas de build, pas de bundler, pas de `node_modules`, pas d'étape de compilation. Un agent qui veut ajouter une dépendance doit d'abord se demander si elle est vraiment nécessaire : jusqu'ici, la réponse a toujours été non.

---

## Comment travailler

### Lancer la maquette

Ouvrir `index.html` dans un navigateur. C'est tout. Aucun serveur n'est nécessaire.

Pour tester avec les appels réseau réels (géocodage, open data), servir le fichier en HTTP plutôt qu'en `file://` :

```cmd
cd C:\Users\user\Perso\Isonomia\DeV\maquette
python -m http.server 8000
```

Puis ouvrir http://localhost:8000/

### Vérifier avant de dire que c'est fini

Ne jamais affirmer qu'un changement fonctionne sans l'avoir exécuté. Les vérifications utiles :

- **Erreurs JavaScript** : ouvrir la console du navigateur, il doit y avoir zéro erreur.
- **Les 200 marqueurs** : `document.querySelectorAll('.leaflet-interactive').length` doit valoir 200.
- **Les parcours** : recherche d'adresse → fiche bureau ; formulaire d'inscription → récapitulatif ; collectif sans consentement → refus ; collectif avec consentement → création.
- **Le YAML du workflow** : `python -c "import yaml,io; yaml.safe_load(io.open('.github/workflows/pages.yml',encoding='utf-8'))"`

Il existe un outil `verify.run` en mode `page` qui fait tout cela en une passe. L'utiliser quand il est disponible.

### Déployer

Le déploiement est automatique : chaque `git push` sur `main` republie le site via GitHub Actions. Rien à faire à la main.

**Pousser avec SSH, jamais avec le jeton.** Le PAT GitHub de ce compte est en lecture seule : toute écriture échoue en 403. L'alias SSH est déjà configuré :

```cmd
git remote set-url isonomya git@megacles-isonomia:Isonomya/nantes-2027-maquette.git
git push isonomya main
```

Identité de commit : `megacles <contact@isonomia.fr>`. Signer avec la clé SSH `megacles_ed25519`, pas `github_ed25519` (sinon GitHub affiche `verified: false`).

---

## Conventions de code

### Style

- **JavaScript en ES5 compatible**, IIFE, `"use strict"`. Pas de modules ES, pas de framework. La cible est un téléphone d'entrée de gamme en 4G.
- **Pas de dépendance nouvelle** sans justification écrite. Les seules ressources externes admises sont Leaflet (CDN) et les deux API publiques.
- **Échapper toute donnée insérée dans le DOM.** La fonction `echapper()` existe déjà, l'utiliser systématiquement. Une adresse saisie par l'utilisateur ne s'insère jamais brute dans `innerHTML`.
- **Français** pour tout ce qui est visible par l'utilisateur, les commentaires et les messages de commit. Les identifiants de code restent en anglais quand c'est l'usage.

### Accessibilité

Niveau visé : **RGAA AA**. Ce n'est pas optionnel, c'est le niveau légal pour un service public et le public visé en a besoin.

- Contraste suffisant, navigation au clavier, `aria-label` sur les zones non textuelles.
- Les formulaires ont un `<label>` associé, jamais un simple placeholder.
- Les messages d'erreur sont explicites et annoncés.
- Tester au clavier seul : tout doit être atteignable et actionnable.

### Mobile d'abord

Le public consulte sur téléphone, souvent en 4G médiocre. Toute modification se vérifie d'abord en 375 px de large. La barre de navigation est fixe en bas : le contenu a un `padding-bottom` de 7 rem pour ne pas passer dessous.

---

## Les données et leurs sources

| Donnée | Source | Licence |
|---|---|---|
| 200 bureaux de vote avec coordonnées | `data.nantesmetropole.fr`, jeu `244400404_decoupage-geographique-bureaux-vote-nantes-2015-2018` | Licence Ouverte |
| Géocodage d'adresse | `api-adresse.data.gouv.fr` | Licence Ouverte |
| Fond de carte | OpenStreetMap via Leaflet | ODbL |
| Dates et règles électorales | `service-public.gouv.fr` (F34240, F1604, R51788, R58939, R16024) | — |

**Toute donnée chiffrée ou juridique affichée porte sa source et sa date de vérification.** C'est une règle du projet, pas une politesse : une règle périmée affichée à un électeur est pire qu'une règle absente.

### Les dates qui comptent

- **12 mars 2027** : date limite d'inscription sur les listes pour la présidentielle (6e vendredi avant le 1er tour).
- **8 avril 2027** : report pour les cas particuliers (18 ans, déménagement récent, acquisition de la nationalité, droit de vote recouvré).
- **18 avril 2027** : premier tour. **2 mai 2027** : second tour.

**Le 31 décembre n'est pas une échéance d'inscription.** C'est la clôture du cycle administratif annuel de révision des listes, un repère de gestion communale. Ne jamais le présenter comme une date limite.

---

## Ce qu'il ne faut pas faire

| Piège | Pourquoi |
|---|---|
| Ajouter un framework ou un bundler | Casse l'autonomie du fichier, ajoute une étape de build, ralentit le chargement |
| Stocker une adresse ou un contact | Viole la règle absolue du projet |
| Insérer une saisie utilisateur sans `echapper()` | Injection HTML |
| Déployer en modifiant les réglages Pages | Le workflow s'en charge ; le toucher casse le déploiement |
| Pousser avec le PAT | 403 systématique, le jeton est en lecture seule |
| Inventer une donnée ou une date | Le projet ne publie que du sourcé et daté |
| Ajouter un fichier d'instructions par outil | Un seul `AGENTS.md` suffit, c'est le principe |

---

## Contexte du projet plus large

Ce dépôt est la maquette. Le corpus de spécifications vit à côté, dans `C:\Users\user\Perso\Isonomia\DeV\` :

| Fichier | Contenu |
|---|---|
| `spec-interface-2027.md` | Les exigences fonctionnelles, les règles transverses, les cas limites |
| `spec-couts.md` | Le chiffrage : 63 jours-homme, 27 200–42 200 € HT pour le périmètre essentiel |
| `spec-securite-hebergement.md` | Obligations RGPD, coût de la sécurité, choix d'hébergement |
| `spec-deploiement.md` | Où vit le code, comment il se déploie |
| `spec-adr.md` | Les décisions structurantes, avec leur contexte |
| `spec-index.md` | L'index du corpus et le journal des décisions |

**Une décision structurante ne se modifie pas, elle se remplace** par une suivante qui la cite. Un ADR accepté reste dans l'histoire.

Les décisions encore ouvertes sont listées dans `spec-index.md` sous D-1 à D-7. Ne pas les trancher à la place du porteur : les signaler.

---

## Langue et ton

- **Français**, phrases courtes, pas de jargon.
- **Pas de tiret cadratin** (—) dans les textes destinés à l'utilisateur final : préférer une virgule, un point, ou une parenthèse.
- **Pas de superlatif commercial.** Le projet parle à des gens que la politique a déçus ; le ton est factuel.
- Les messages de commit sont en français, à l'impératif, sans accent dans la première ligne quand c'est possible (encodage de la console Windows).
