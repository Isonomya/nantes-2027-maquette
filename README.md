# nantes-2027-maquette

Static mockup of the Nantes 2027 platform, essential scope: find your polling station, check your registration, prepare your registration file, give a proxy vote, create a local collective.

**No data is collected.** Nothing is sent anywhere: everything happens in the browser.

## See the mockup

- **Live: https://isonomya.github.io/nantes-2027-maquette/**
- Locally: open `index.html` in a browser. No server needed.

Deployment is automatic: every `git push` on `main` republishes the site through `.github/workflows/pages.yml`.

## What the mockup contains

| Screen | What it does |
|---|---|
| Where to vote | Hero with three action tiles (find my station, check my registration, read the programme), address autocomplete with postcode and commune check, nearest polling station lookup, map of the 200 Nantes stations, filterable list, key figures as plain links above the footer |
| Check | "You can vote without your voter card" notice, link to the official service, the two registration routes |
| Register | Form producing a printable summary, with the documents to bring and the deadline |
| Proxy | Limits, who can hold a proxy, the three routes, home visit, validity period |
| Collective | Creation with mandatory consent, neighbourhood among the 12 QPV of the 2024 priority geography |

Every screen opens on its own compact hero, so the reader always knows which step they are on.

## The three hero tiles

The hero carries three actions, not statistics:

| Tile | What it does |
|---|---|
| **Je trouve mon bureau de vote** | Opens the address, map and station-list panels, scrolls to the address field and puts the cursor in it |
| **Je vérifie mon inscription** | Opens the Check screen |
| **Je vote le 18 avril** | Opens the France insoumise programme, *L'Avenir en commun*, in a new tab |

The figures that used to sit in the hero (42 752 inhabitants, 12 neighbourhoods, 12 March deadline) are now a single line of plain links just above the footer, with their verification date.

The three search panels are initially hidden behind `#volets-bureau`; the first tile reveals them and refreshes Leaflet's dimensions. The registration-deadline banner sits directly below the hero in a more prominent orange treatment, so it remains visible even while the panels are closed.

## Address autocomplete

The address field is a combobox backed by the State address API (`api-adresse.data.gouv.fr`):

- typing three characters triggers a debounced query (220 ms) returning up to six suggestions;
- each suggestion shows the full label, the commune and the postcode;
- a suggestion outside Nantes is flagged in orange, "Hors périmètre", before the reader picks it;
- picking a suggestion fills the field with the complete address, postcode included, then resolves the nearest polling station;
- keyboard support: arrows to move, Enter to pick, Escape to close, `aria-activedescendant` kept in sync;
- the free-text search still works if the reader types a full address and presses the button.

This answers the review feedback: an address typed without a postcode now shows which commune it belongs to, instead of silently resolving to the wrong city.

## Design

The interface follows mobile app conventions, the kind a reader expects from a store listing:

- **Design tokens** in `:root`: colours, radii, shadows, gradients. One place to change the look.
- **App bar** with a translucent blur, a gradient mark and a "maquette" pill.
- **Hero** with a gradient, two soft radial glows, a kicker badge and three stat tiles.
- **Sheet** overlapping the hero, so the first card sits half on the gradient.
- **Cards** with 20 px radius and two-layer shadows, replacing the flat bordered blocks.
- **Gradient primary button** with a coloured shadow, ghost and soft variants.
- **Tab bar** fixed at the bottom, icon over label, gradient indicator on the active tab, `env(safe-area-inset-bottom)` for notched phones.
- **Inline SVG icons**, no icon font, no extra request.
- **Motion** limited to a 280 ms screen entrance, disabled under `prefers-reduced-motion`.
- **Contrast** checked: body text `#0b1220` on `#ffffff`, secondary text `#475569`, all above WCAG AA for their size.

The mockup stays a single self-contained `index.html`: no framework, no build step, no dependency beyond Leaflet.

## Data sources

| Data | Source | Licence |
|---|---|---|
| Polling stations (200, with coordinates) | `data.nantesmetropole.fr`, geographic division of polling stations | Licence Ouverte |
| Address geocoding | `api-adresse.data.gouv.fr`, the State address API | Licence Ouverte |
| Base map | OpenStreetMap via Leaflet | ODbL |
| Electoral dates and rules | `service-public.gouv.fr` (F34240, F1604, R51788, R58939, R16024) | — |
| The 12 QPV of Nantes, 2024 geography | `sig.ville.gouv.fr/territoire/44109` (ANCT) | Licence Ouverte |

Dates carry their source and verification date on screen.

## External links

Every external link in the mockup opens in a new tab (`target="_blank"`) and carries `rel="noopener noreferrer"`. A small arrow marks them so the reader knows the click leaves the page.

The ten links, all checked reachable on 2026-11-29:

| Link | Status |
|---|---|
| `situation.elections.interieur.gouv.fr` | 403 to a script, opens normally in a browser |
| `inscription.elections.interieur.gouv.fr` | 403 to a script, opens normally in a browser |
| `www.maprocuration.gouv.fr` | 403 to a script, opens normally in a browser |
| `service-public.gouv.fr` F34240, F1604, R51788, R58939, R16024 | 200 |
| `sig.ville.gouv.fr/territoire/44109` | 200 |
| `unpkg.com` Leaflet CSS and JS | 200 |

The three 403 responses come from a bot filter on the Ministry of the Interior sites: they reject `curl` but serve the page to a real browser, verified by opening each one. They are not broken links.

## What the mockup does not do

- It stores no contact, no address, no personal data.
- It calls no official service: it links to them.
- It does not replace form Cerfa 12669\*02 or the official online application.

## Layout

```
index.html      the whole mockup (HTML, CSS, inline JS)
bureaux.json    the 200 stations, raw open data
bureaux.js      the same data, embedded for the offline fallback
meta.json       data provenance
AGENTS.md       instructions for AI agents
.github/workflows/pages.yml   automatic deployment
```

## Development

`index.html` is self-contained: no build, no dependency to install. The only external resources are Leaflet (CDN) and the two public APIs.

To test with real network calls, serve over HTTP:

```cmd
python -m http.server 8000
```

Then open http://localhost:8000/

## Conventions

- Code comments, commit messages, branch names and technical docs are in **English**.
- User-facing text in the mockup is in **French**.
- See `AGENTS.md` for the full set of rules.

## Keeping this README up to date

**This README is part of the deliverable, not an afterthought.** Any change that alters what the mockup does, how it is deployed, where the data comes from, or which files exist must be reflected here in the same commit.

Update it when you:

- add, remove or rename a screen, a form or a user journey;
- change a data source, its licence, or the way it is fetched;
- add or remove a file at the repository root;
- change the deployment mechanism or the live URL;
- change a convention that a reader would need to know.

A commit that changes behaviour without touching this README is incomplete. If the change is invisible to a reader of the README, say so in the commit message rather than leaving the question open.

## Context

This mockup exists to test the journey with residents of a Nantes neighbourhood before committing to real development. It covers the essential scope described in the specification corpus (`spec-interface-2027.md`, `spec-couts.md`).
