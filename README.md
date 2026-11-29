# nantes-2027-maquette

Static mockup of the Nantes 2027 platform, essential scope: find your polling station, check your registration, prepare your registration file, give a proxy vote, create a local collective.

**No data is collected.** Nothing is sent anywhere: everything happens in the browser.

## See the mockup

- **Live: https://isonomya.github.io/nantes-2027-maquette/**
- Mirror: https://isonomya.github.io/nantes-2027-maquette/
- Locally: open `index.html` in a browser. No server needed.

Deployment is automatic: every `git push` on `main` republishes the site through `.github/workflows/pages.yml`.

## What the mockup contains

| Screen | What it does |
|---|---|
| Where to vote | Address input, real geocoding, nearest polling station lookup, map of the 200 Nantes stations, filterable list |
| Check | "You can vote without your voter card" notice, link to the official service, the two registration routes |
| Register | Form producing a printable summary, with the documents to bring and the deadline |
| Proxy | Limits, who can hold a proxy, the three routes, home visit, validity period |
| Collective | Creation with mandatory consent, neighbourhood among the 12 QPV |

## Data sources

| Data | Source | Licence |
|---|---|---|
| Polling stations (200, with coordinates) | `data.nantesmetropole.fr`, geographic division of polling stations | Licence Ouverte |
| Address geocoding | `api-adresse.data.gouv.fr`, the State address API | Licence Ouverte |
| Base map | OpenStreetMap via Leaflet | ODbL |
| Electoral dates and rules | `service-public.gouv.fr` (F34240, F1604, R51788, R58939, R16024) | — |

Dates carry their source and verification date on screen.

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
test-token.py   GitHub token diagnostic tool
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

## Context

This mockup exists to test the journey with residents of a Nantes neighbourhood before committing to real development. It covers the essential scope described in the specification corpus (`spec-interface-2027.md`, `spec-couts.md`).
