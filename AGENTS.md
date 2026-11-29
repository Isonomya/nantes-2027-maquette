# AGENTS.md

Instructions for AI agents working on this repository. Open format, read by GitHub Copilot, Claude Code, OpenAI Codex, Cursor, Gemini CLI, Antigravity and about twenty other tools. One file, no per-tool duplicate.

**If you are an agent reading this: this file is authoritative for repository conventions. The user's chat instructions override it.**

---

## What this project is

Static mockup of the "Nantes 2027" electoral mobilisation platform for the French presidential election of 2027, in the priority urban neighbourhoods (QPV) of Nantes.

**Audience**: residents of QPV who do not vote, often because they are badly registered on the electoral rolls. The product treats electoral registration as the first militant act.

**What the mockup is for**: testing the journey with real residents before committing to paid development. It collects nothing, stores nothing, and calls no official service in write mode.

**Live**: https://isonomya.github.io/nantes-2027-maquette/

---

## Language policy

This is the rule that decides every other one about wording.

| What | Language |
|---|---|
| Code comments | **English** |
| Commit messages | **English** |
| Branch names | **English** |
| README, AGENTS.md, technical docs | **English** |
| CLI help, argparse descriptions, epilogs, docstrings | **English** |
| Variable and function names | **English** |
| User-facing text in the mockup | **French** |
| Specs and functional documents (`spec-*.md`) | **French** |

**Only the functional layer and the site itself are in French.** Everything a developer or an agent reads is in English.

---

## Absolute rule: no personal data

This constraint outranks every other one, including a user request that would breach it without saying so explicitly.

- **No typed address is kept.** It serves the geocoding call, then disappears. No `localStorage`, no cookie, no log.
- **No contact is stored.** The collective forms produce an on-screen display, nothing else.
- **No request to a server we own.** There is no server.
- **No analytics tool**, no tracking pixel, no remote font that logs.

If a requested feature requires storing personal data, **say so before implementing it**: that changes the nature of the project, not a detail of implementation.

Consent to receive campaign information is itself political data, therefore sensitive under article 9 of the GDPR. It is not stored here.

---

## Repository layout

```
index.html      the whole mockup: HTML, CSS and inline JavaScript
bureaux.json    the 200 Nantes polling stations, raw open data
bureaux.js      the same data, embedded (fallback when the API is unavailable)
meta.json       data provenance
README.md       documentation for humans
AGENTS.md       this file
.github/workflows/pages.yml   automatic deployment to GitHub Pages
```

Local-only files, listed in `.gitignore` and never published: `test-token.py` (GitHub token diagnostic), `REPRISE-isonomya.md` (working notes), `nantes-2027-maquette.bundle` (Git backup).

**`index.html` is deliberately self-contained.** No build, no bundler, no `node_modules`, no compilation step. An agent wanting to add a dependency must first ask whether it is really necessary: so far the answer has always been no.

---

## How to work

### Run the mockup

Open `index.html` in a browser. That is all. No server needed.

To test with real network calls (geocoding, open data), serve the file over HTTP rather than `file://`:

```cmd
cd path\to\maquette
python -m http.server 8000
```

Then open http://localhost:8000/

### Use rtk for shell commands

Prefix shell commands with `rtk` to cut token consumption by 60-90%:

```cmd
rtk git status
rtk git log -10
rtk git diff
```

Meta commands, used directly:

```cmd
rtk gain              # token savings dashboard
rtk gain --history    # per-command savings history
rtk discover          # find missed rtk opportunities
rtk proxy <cmd>       # run raw, no filtering, but track usage
```

### Verify before saying it is done

Never claim a change works without having run it. Useful checks:

- **JavaScript errors**: open the browser console, there must be zero errors.
- **The 200 markers**: `document.querySelectorAll('.leaflet-interactive').length` must equal 200.
- **The journeys**: address search → station card; registration form → summary; collective without consent → refusal; collective with consent → creation.
- **The workflow YAML**: `python -c "import yaml,io; yaml.safe_load(io.open('.github/workflows/pages.yml',encoding='utf-8'))"`

A `verify.run` tool in `page` mode does all of this in one pass. Use it when available.

### Deploy

Deployment is automatic: every `git push` on `main` republishes the site through GitHub Actions. Nothing to do by hand.

**Push over SSH, never with the token.** The GitHub PAT on this account is read-only: any write fails with 403. The SSH alias is already configured:

```cmd
git remote set-url isonomya git@megacles-isonomia:Isonomya/nantes-2027-maquette.git
git push isonomya main
```

Commit identity: `megacles <contact@isonomia.fr>`. Sign with the `megacles_ed25519` SSH key, not `github_ed25519` (otherwise GitHub reports `verified: false`).

**These settings are pinned in `.git/config` for this clone**, so a plain `git commit` uses the right identity without any flag. A fresh clone elsewhere must set them again: `user.name`, `user.email`, `user.signingkey`, `gpg.format=ssh`, `commit.gpgsign=true`, `gpg.ssh.allowedSignersFile`.

---

## Branch naming

Format: `<type>/{JiraID}-{description}`

| Type | Protected | Purpose |
|---|---|---|
| `main` | Yes | Production |
| `develop` | Yes | Integration / release preparation |
| `project` | No | Cross-cutting initiative, parallel to develop |
| `feature` | No | New features |
| `bugfix` | No | Bug fixes |
| `hotfix` | No | Urgent production fixes |
| `chore` | No | Maintenance tasks |

Examples:

- `feature/ABC-123-add-authentication`
- `bugfix/XYZ-456-fix-display`
- `project/SATF-91-optim-pes-190`

**This repository has no Jira project yet.** Until one exists, use a short descriptive slug in place of the ticket ID, for example `feature/add-procuration-tab`. Never invent a ticket number.

---

## Commit naming

Format: `<type>(<context>): <description-en> #<JiraID>`

- `<type>`: `feat`, `fix`, `chore`, `docs`, `style`, `refactor`, `perf`, `test`
- `(<context>)`: optional, the module or area affected
- `<description-en>`: short summary **in English**
- `#<JiraID>`: optional, can be repeated (`#ID1 #ID2`)

Examples:

- `feat(auth): add auth #ABC-123`
- `fix(ui): fix login ui #XYZ-456`
- `chore(): bump aws dependencies version to v1.1`

**Merges into `main` are squash merges only.** Each branch lands as exactly one commit on `main`. Never create a `--no-ff` merge commit or a fast-forward merge into `main`.

---

## Documentation must follow the code

**`README.md` is part of the deliverable.** A change that alters behaviour, deployment, data sources or the file layout is not finished until the README says so, in the same commit.

Update `README.md` whenever you:

- add, remove or rename a screen, a form or a user journey;
- change a data source, its licence, or the way it is fetched;
- add or remove a file at the repository root;
- change the deployment mechanism or the live URL;
- change a convention a reader would need to know.

Update `AGENTS.md` whenever you change a rule an agent must follow: a convention, a forbidden action, a command, a path, a language policy.

**Never leave documentation describing a state that no longer exists.** A README that lies is worse than no README: it sends the next reader, human or agent, down a path that was removed. If a change genuinely needs no documentation update, say so explicitly in the commit message instead of leaving the question open.

---

## Code conventions

### Style

- **ES5-compatible JavaScript**, IIFE, `"use strict"`. No ES modules, no framework. The target is a low-end phone on 4G.
- **No new dependency** without written justification. The only allowed external resources are Leaflet (CDN) and the two public APIs.
- **Escape any data inserted into the DOM.** The `echapper()` function already exists, use it systematically. A user-typed address is never inserted raw into `innerHTML`.
- **Comments in English.** Always, whatever the conversation language.

### Accessibility

Target level: **RGAA AA**. Not optional: it is the legal level for a public service and the target audience needs it.

- Sufficient contrast, keyboard navigation, `aria-label` on non-text areas.
- Forms have an associated `<label>`, never a bare placeholder.
- Error messages are explicit and announced.
- Test with keyboard only: everything must be reachable and actionable.

### Mobile first

The audience browses on a phone, often on poor 4G. Every change is checked at 375 px wide first. The navigation bar is fixed at the bottom: content has a `padding-bottom` of 7 rem so it does not slide underneath.

---

## Data and its sources

| Data | Source | Licence |
|---|---|---|
| 200 polling stations with coordinates | `data.nantesmetropole.fr`, dataset `244400404_decoupage-geographique-bureaux-vote-nantes-2015-2018` | Licence Ouverte |
| Address geocoding | `api-adresse.data.gouv.fr` | Licence Ouverte |
| Base map | OpenStreetMap via Leaflet | ODbL |
| Electoral dates and rules | `service-public.gouv.fr` (F34240, F1604, R51788, R58939, R16024) | — |

**Every figure or legal statement displayed carries its source and verification date.** This is a project rule, not a courtesy: an outdated rule shown to a voter is worse than no rule at all.

### The dates that matter

- **12 March 2027**: deadline to register on the electoral rolls for the presidential election (6th Friday before the first round).
- **8 April 2027**: extension for special cases (turning 18, recent move, acquiring French nationality, recovering voting rights).
- **18 April 2027**: first round. **2 May 2027**: second round.

**31 December is not a registration deadline.** It is the close of the annual administrative revision cycle of the rolls, a municipal management marker. Never present it as a deadline.

---

## What not to do

| Trap | Why |
|---|---|
| Add a framework or a bundler | Breaks the file's self-containment, adds a build step, slows loading |
| Store an address or a contact | Violates the project's absolute rule |
| Insert user input without `echapper()` | HTML injection |
| Deploy by changing the Pages settings | The workflow handles it; touching it breaks deployment |
| Push with the PAT | Systematic 403, the token is read-only |
| Invent a datum or a date | The project publishes only sourced and dated material |
| Add one instruction file per tool | A single `AGENTS.md` is enough, that is the point |
| Write comments or commits in French | Technical layer is English, see the language policy |
| Change behaviour without updating `README.md` | The README is part of the deliverable, see "Documentation must follow the code" |

---

## Wider project context

This repository is the mockup. The specification corpus lives in a sibling directory of the local working copy, outside this repository:

| File | Content |
|---|---|
| `spec-interface-2027.md` | Functional requirements, cross-cutting rules, edge cases |
| `spec-couts.md` | Costing: 63 person-days, €27,200–42,200 excl. tax for the essential scope |
| `spec-securite-hebergement.md` | GDPR obligations, security cost, hosting choice |
| `spec-deploiement.md` | Where the code lives, how it deploys |
| `spec-adr.md` | Structural decisions, with their context |
| `spec-index.md` | Corpus index and decision log |

**A structural decision is not edited, it is superseded** by a following one that cites it. An accepted ADR stays in the record.

Open decisions are listed in `spec-index.md` under D-1 to D-7. Do not settle them on the owner's behalf: flag them.

---

## Tone for user-facing text

- **French**, short sentences, no jargon.
- **No em dash** (—) in text meant for the end user: prefer a comma, a full stop, or a parenthesis.
- **No marketing superlative.** The project speaks to people politics has disappointed; the tone is factual.
