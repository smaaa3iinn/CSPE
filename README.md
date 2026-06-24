# CSPE — ATLAS : Exploration vocale et immersive d'un réseau de transport

Prototype couplant **visualisation immersive (2D / 3D / VR)** et **agent IA conversationnel** pour explorer le réseau de transport en commun d'**Île-de-France** (données GTFS) en langage naturel, au texte ou à la voix.

> Projet Étudiant P26 — *Couplage de la visualisation immersive avec une architecture agentique IA pour une interaction voice-to-command dédiée à l'exploration d'un graphe complexe de réseau de transport* — Université de Technologie de Troyes (UTT).

![Itinéraire République → Aéroport d'Orly sur la carte 2D](docs/images/itineraire-orly.webp)

| Graphe 3D / VR | Réseau ferré (RER / Transilien) |
|:---:|:---:|
| ![Graphe 3D du réseau métro avec l'itinéraire surligné](docs/images/graphe-3d.png) | ![Réseau ferré Île-de-France sur la carte 2D](docs/images/reseau-rail.webp) |
| **Fiche station et POI à proximité** | **Carte 3D** |
| ![Fiche station Louvres avec POI à proximité](docs/images/station-louvres.png) | ![Carte 3D des bâtiments autour de Bastille](docs/images/carte-3d.webp) |

**Exemples de commandes :** « Itinéraire de Châtelet à République », « Montre les arrêts autour de la gare de Lyon », « Passe en vue 3D », « Prochains départs de la ligne 11 ».

## Fonctionnalités

- **Carte 2D** Mapbox du réseau (métro, RER, train, bus…), itinéraires et zones d'exploration
- **Graphe 3D / VR** (GraphXR — Babylon.js + WebXR), compatible Meta Quest
- **Agent Atlas** : compréhension du langage naturel, planification et pilotage de l'interface
- **Commande vocale** (push-to-talk) et synthèse vocale des réponses
- **Calcul d'itinéraires** (plus court chemin sur le graphe GTFS, correspondances incluses)
- **Recherche** de stations, arrêts et POI à proximité d'un lieu
- **Infos temps réel** IDFM / Navitia : prochains départs, perturbations, horaires de service
- **Synchronisation** carte ↔ vue 3D ↔ agent via une file de commandes UI (SSE + polling)

## Démarrage Rapide

### Prérequis

- **Windows** + PowerShell (scripts de lancement `.ps1`)
- **Python** 3.11 ou 3.12
- **Node.js / npm**
- Navigateur récent (Chrome ou Edge)
- Casque VR compatible WebXR (optionnel, ex. Meta Quest) + **ngrok** pour le mode VR

### Installation

```powershell
# Cloner le projet
git clone https://github.com/smaaa3iinn/CSPE.git
cd CSPE
# L'agent Atlas est attendu dans src/work/atlas/ (dépôt séparé, non inclus)

# Environnement Python
.\setup_venv.ps1                 # ou : python -m venv .venv ; .venv\Scripts\pip install -r requirements.txt

# Dépendances frontend et viewer 3D
cd frontend; npm install; cd ..
cd viewers\graphxr; npm install; cd ..\..

# Clés API
# créer un fichier .env à la racine (voir « Configuration »)
```

> **Données :** le dossier `data/` (GTFS bruts et graphes pré-calculés) n'est pas versionné. Placez les flux GTFS Île-de-France dans `data/gtfs/`, puis reconstruisez le graphe :
> ```powershell
> python scripts\rebuild_routing_bundle.py   # -> data/derived/routing/graph_bundle.pkl
> python scripts\rebuild_poi_index.py        # index des POI
> ```

### Lancement

```powershell
.\run_web_app.ps1            # lance Atlas, le backend, GraphXR et le frontend
.\run_web_app.ps1 -QuestVR   # + proxy et tunnel HTTPS ngrok pour casque VR
.\stop_product_shell.ps1     # arrête les services
```

Options : `-SkipAtlas` (sans agent), `-SkipGraphXR` (sans viewer 3D), `-QuestVR` (mode casque).

### URLs d'accès

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://127.0.0.1:5173 | Interface principale (React + Vite) |
| Backend API | http://127.0.0.1:8787 | API FastAPI (Swagger sur `/docs`) |
| Atlas | http://127.0.0.1:5055 | Agent IA (Flask) |
| GraphXR | http://127.0.0.1:3000/viewer | Viewer 3D / WebXR |
| Proxy VR | http://127.0.0.1:8080 | Point d'entrée unique pour le casque (mode `-QuestVR`) |

## Architecture

```mermaid
flowchart LR
  User["Navigateur / Meta Quest"] --> FE["Frontend React :5173"]
  FE -->|/api| BE["Backend FastAPI :8787"]
  FE -->|iframe| GX["GraphXR 3D/VR :3000"]
  BE <-->|"chat / outils"| AT["Atlas (agent IA) :5055"]
  BE --> CORE["Core Python : graphe GTFS, routage, POI, Mapbox"]
  BE -->|"commandes UI (SSE)"| FE
  GX -->|"sessions 3D"| BE
```

Atlas ne pilote jamais le navigateur directement : ses outils appellent le backend, qui place des **commandes UI** dans une file consommée par le frontend.

```
CSPE/
├── frontend/                 # React 18 + TypeScript + Vite
│   └── src/
│       ├── components/       # AppShell, AtlasRailPanel, ShellCommandListener…
│       ├── modes/            # TransportMode (carte, 3D, HUD)
│       ├── transport/        # Logique transport & synchro 3D
│       ├── displaySession/   # Routage des commandes UI
│       ├── atlasRemote/      # Voix (push-to-talk, synthèse)
│       └── store.ts          # Store Zustand
├── backend/product_shell/    # API FastAPI (BFF)
│   ├── routers/              # chat, transport, shell, agent, atlas
│   ├── services/             # Client Atlas, outils agent, IDFM, warmup
│   └── transport_engine.py   # Chargement du graphe, routage, rendu carte
├── src/
│   ├── core/                 # Graphe GTFS (NetworkX), requêtes, stations, POI
│   ├── viz/                  # Génération des cartes Mapbox
│   └── work/atlas/           # Agent Atlas (sous-module)
├── viewers/graphxr/          # Next.js 16 + Babylon.js + WebXR
├── scripts/                  # Construction des données, diagnostics, tests live
├── tests/                    # Tests Python
├── docs/                     # Documentation technique, rapport, spec GTFS
│   └── images/               # Captures d'écran
├── proxy-vr.js               # Reverse proxy pour le mode casque
└── run_web_app.ps1           # Lanceur de la stack complète
```

## API Backend

Toutes les routes sont préfixées par `/api`.

### Transport (`/transport`)
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/transport/map` | Carte Mapbox (HTML) selon l'état de la vue |
| POST | `/transport/map/route-overlay` | Surbrillance d'un itinéraire |
| POST | `/transport/map/exploration-overlay` | Overlay d'exploration de zone |
| POST | `/transport/route` | Calcul d'itinéraire |
| GET | `/transport/stops/search` | Autocomplétion des arrêts |
| GET | `/transport/stops/nearby` | Arrêts à proximité |
| GET | `/transport/pois/nearby` | POI à proximité |
| POST | `/transport/area/explore` | Exploration d'une zone |
| POST | `/transport/area/filter` | Filtrage d'une zone |
| POST | `/transport/graph3d/session` | Créer une session 3D pour GraphXR |
| GET | `/transport/graph3d/session/{id}` | Données de la session 3D |
| POST / GET | `/transport/graph3d/sync` | Synchronisation carte ↔ 3D |
| GET | `/transport/stats` | Nombre de nœuds / arêtes |
| GET | `/transport/bundle-health` | État du graphe chargé |

### Agent & Chat
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/chat` | Message à Atlas (proxy) |
| GET | `/agent/context` | Contexte UI courant pour l'agent |
| POST | `/agent/transport/route` | Itinéraire demandé par l'agent |
| POST | `/agent/transport/place-lookup` | Recherche de lieu |
| POST / GET | `/agent/tasks` | Tâches de l'agent |
| POST | `/atlas/input-mode` | Basculer texte / voix |

### File de commandes UI (`/shell`)
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/shell/enqueue` | Ajouter une commande pour le navigateur |
| GET | `/shell/stream` | Flux SSE des commandes |
| GET | `/shell/poll` | Polling de secours |

## Modes de visualisation

| Mode | Description |
|------|-------------|
| `geographic` | Carte 2D Mapbox (par défaut) |
| `network_3d` | Carte 3D du réseau |
| `graph3d` | Graphe 3D plein écran / VR via GraphXR |

Filtres réseau : tout, métro, RER / train, bus… Le mode VR nécessite HTTPS : utilisez `-QuestVR` et ouvrez l'URL ngrok affichée dans le navigateur du casque.

## Configuration

Fichier `.env` à la racine :

```env
OPENAI_API_KEY=        # Agent Atlas (requis pour le chat)
MAPBOX_TOKEN=          # Carte 2D (requis)
IDFM_API_KEY=          # Départs / perturbations temps réel (optionnel)
AZURE_SPEECH_KEY=      # Synthèse vocale (optionnel)
AZURE_SPEECH_REGION=   # défaut : francecentral
SERPAPI_API_KEY=       # Recherche web (optionnel)
ATLAS_PYTHON=          # Python utilisé pour Atlas (optionnel)
```

## Tests

```powershell
# Backend / agent
.venv\Scripts\python -m unittest discover tests

# Frontend
cd frontend; npm test
```

## Documentation Complémentaire

- [GUIDE_UTILISATION.md](GUIDE_UTILISATION.md) — Guide d'installation et d'utilisation pas à pas
- [docs/PROJECT_ARCHITECTURE.md](docs/PROJECT_ARCHITECTURE.md) — Architecture détaillée (diagrammes)
- [docs/PROJECT_FULL_TECHNICAL_OVERVIEW.md](docs/PROJECT_FULL_TECHNICAL_OVERVIEW.md) — Vue technique complète
- [docs/DISPLAY_SESSION_ARCHITECTURE.md](docs/DISPLAY_SESSION_ARCHITECTURE.md) — Synchronisation des affichages
- [docs/LOCAL_PLANNER.md](docs/LOCAL_PLANNER.md) — Planificateur local de l'agent
- [docs/opendata_gtfs.pdf](docs/opendata_gtfs.pdf) — Spécification des fichiers GTFS IDFM (comprendre les données)

## Crédits

Le viewer 3D / VR (`viewers/graphxr/`) est adapté du viewer du projet A25-iviz (Babylon.js + WebXR), étendu ici pour le graphe de transport, la synchronisation avec la carte et le mode casque.

## Licence

© 2026 Ismail Khouna — Tous droits réservés. Ce dépôt est publié en consultation uniquement ; toute copie, modification ou réutilisation nécessite une autorisation écrite. Voir [LICENSE](LICENSE).

## Auteur

**Ismail KHOUNA** — Projet Étudiant CSPE, UTT
Tuteur : Babiga BIRREGAH
