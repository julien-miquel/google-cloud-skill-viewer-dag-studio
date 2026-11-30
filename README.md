# Google Cloud Skill Viewer & Acyclic DAG Studio (v3.0)

[![CI](https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Standard: agentskills.io](https://img.shields.io/badge/Standard-agentskills.io-1A73E8.svg)](https://agentskills.io)

An enterprise, **zero-CDN**, Light/Dark **Acyclic DAG Workflow Studio, Live Mermaid Compiler & Multi-Source Skill Viewer** built on the open **`agentskills.io`** standard (`SKILL.md` + `.zip`), **Google Cloud Agent Registry**, and **Gemini Enterprise Skills Store**.

Designed to give engineering and business teams full visual clarity, deterministic parallel wave modeling, live cycle protection, multi-repo GitHub ingestion, bidirectional Cloud publishing, and interactive dry-run simulation — with **zero external CDN dependencies** and **zero vendor lock-in**.

> **Live Demo Video (English, 1080p + Chapters + 9:16 Short):** [Watch Executive Walkthrough](https://gemini-agent.lab-demo.cloud/skill-viewer/index.html)  
> **Live Cloud Run Deployment (Google Cloud IAP Protected):** `https://skill-viewer-135221719426.europe-west9.run.app` (restricted via IAP to `@julienmiquel.altostrat.com` & `@google.com`)

---

## Executive Architecture

```mermaid
flowchart TB
    subgraph Users["1. Enterprise Identity & Access (Cloud Run Native IAP)"]
        U["Authenticated Users\n(@google.com & @julienmiquel.altostrat.com)"]
        IAP["Google Cloud Identity-Aware Proxy\n• External OAuth 2.0 Client (Cross-Org)\n• X-Goog-Authenticated-User-Email"]
    end

    subgraph App["2. Skill Viewer & Acyclic DAG Studio v3.0 (Cloud Run europe-west9)"]
        UI["Zero-CDN Modern Light/Dark Portal\n• 10%–200% Zoom HUD + Native Range Slider\n• Pure-JS Live Mermaid Compiler (TD/LR + SVG Export)\n• Multi-Chain Clustered Dependency Graph"]
        DAG["Deterministic Acyclic DAG Engine\n• Kahn Topological Sort (Waves W0..Wn)\n• 3-Color DFS Live Cycle Guard (HTTP 422)\n• agentskills.io Compliance Auditor"]
        Conn["Multi-Source Connectors & Cloud Publisher\n• Live Location & Engine Discovery (/api/sources/discover)\n• Recursive GitHub Git Trees Importer (1 API Call)\n• Bidirectional Publish / Update (/api/sources/publish)"]
    end

    subgraph Sources["3. Connected Skill Ecosystems"]
        AR["Google Cloud Agent Registry\n(46 Locations · Private Enterprise Skills)"]
        Store["Gemini Enterprise & GCP Skills Store\n(Regional discoveryengine: global / eu / us)"]
        GitHub["Public GitHub Repositories & Folders\n(Recursive SKILL.md + Companion Files)"]
        Local["Local Folders, Browser Picker & Drag-and-Drop .zip"]
    end

    U --> IAP --> UI
    UI <--> DAG
    UI <--> Conn
    Conn <--> AR
    Conn <--> Store
    Conn <--> GitHub
    Conn <--> Local
```

![Google Cloud Skill Viewer & Acyclic DAG Studio Architecture](README_architecture_infographic.jpg)

<details>
<summary>View Exact Technical Mermaid Render (PNG)</summary>

![Technical Mermaid Architecture Diagram](README_architecture_mermaid.png)

</details>

---

## What's New in v3.0

### 1. Recursive GitHub Repository & Subfolder Ingestion
- Point to any GitHub repository or subfolder (e.g. `https://github.com/emilkowalski/skills/tree/main/skills`) and import **all skills in one click** via the GitHub Git Trees recursive API (`/git/trees/{branch}?recursive=1`) with parallel `ThreadPoolExecutor` hydration from `raw.githubusercontent.com` — including companion files (`RECIPES.md`, `scripts/`, `references/`).

### 2. Multi-Source Discovery, Sub-Filters & Bidirectional Cloud Publishing
- **Live GCP Discovery (`GET /api/sources/discover`)**: Auto-detects all available Agent Registry locations (46 regions) and live Discovery Engine locations (`global`, `eu`, `us`) + Gemini Enterprise engines (`global-gemini-enterprise`) with regional host routing (`eu-discoveryengine`, `us-discoveryengine`).
- **Rich Sub-Filtering**: Filter Skills Store, Gemini Enterprise, Agent Registry, and the unified workspace sidebar by **Sub-Source / Publisher**, **Domain Category** (BigQuery, Cloud Run, Vertex AI, Marketing, Finance, Design & Motion UI, Security, Life Sciences), **Compliance/DAG traits** (`PASS`, `Parallel ×2+`, `Human Gate`, `Sub-Skills`), and keyword search.
- **Publish / Update Back to Google Cloud (`POST /api/sources/publish`)**: Push edited or newly authored Acyclic DAG skills straight back to **Agent Registry** (creating the skill or uploading a new immutable `.zip` revision), **Gemini Enterprise Skills Store** (`skillAgentDefinition` create/patch on the target Engine), or **Dual-Plane Sync (Both)** — protected by a server-side HTTP 422 Acyclic DAG Cycle Guard.

### 3. Modern Zero-CDN UI, `10%–200%` Zoom Engine, Live Mermaid Compiler & Multi-Chain Dependency Graph
- **10%–200% Zoom HUD**: Always visible top-right on every canvas with a smooth native range slider, `10%` / `25%` / `50%` / `100%` / `Fit` presets, and `Ctrl/Cmd + Wheel` zoom.
- **Zero-CDN Live Mermaid Graph Compiler**: Parses `flowchart TD/LR`, node shapes (`([...])`, `[...]`, `{...}`, `{{...}}`, `[[...]]`), subgraphs, edge labels, and `classDef` styles directly in browser JavaScript — toggle `TD`/`LR`, export `.svg`, or click **Sync → DAG** to push edits back into the Visual DAG Studio.
- **Readable Multi-Chain Dependency Graph**: Decomposes complex skill graphs into independent weakly connected delegation chains packed side-by-side in horizontal shelves (Sugiyama left-to-right layers + barycenter edge-crossing minimization), groups standalone skills into domain cards, filters out CSS at-rules / Swift / Java / npm `@` noise, and offers click-to-focus spotlighting with automatic canvas centering.

---

## Interface Previews (Live v3.0 on Cloud Run + IAP)

| Acyclic DAG Explorer (10%–200% Zoom HUD) | Multi-Chain Clustered Dependency Graph |
| :---: | :---: |
| ![Acyclic DAG Explorer v3.0](assets/ui_v3_dag_flow.png) | ![Dependency Graph v3.0](assets/ui_v3_dependency_graph.png) |

| Zero-CDN Live Mermaid Graph Compiler | Connect Sources Hub (Live Discovery & Sub-Filters) |
| :---: | :---: |
| ![Mermaid Visual Compiler v3.0](assets/ui_v3_mermaid_compiler.png) | ![Connect Sources Hub v3.0](assets/ui_v3_sources_hub.png) |

| Publish / Update to Agent Registry & Gemini Enterprise |
| :---: |
| ![Publish / Update to Google Cloud v3.0](assets/ui_v3_cloud_publish.png) |

---

## Quickstart (Local Development)

```bash
git clone https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio.git
cd google-cloud-skill-viewer-dag-studio

python3 -m venv .venv && source .venv/bin/activate
pip install -r app/requirements.txt

# Start interactive portal + writable local Studio on http://localhost:8080
python3 app/app.py serve --skills-dir examples --port 8080
```

### CLI Audit & Standalone Export

```bash
# Audit Agent Registry quotas & Acyclic DAG compliance
python3 app/app.py check --skills-dir examples

# Export a 100% self-contained zero-CDN HTML portal (includes Studio + Simulator + PKZIP export)
python3 app/app.py export --skills-dir examples --out skill_viewer_standalone.html
```

---

## Deploy on Google Cloud Run with Native IAP

```bash
export PROJECT_ID="your-gcp-project"
export REGION="europe-west9"
export ENGINE_ID="global-gemini-enterprise"

# 1. Grant Cloud Run runtime service account permissions for Discovery, Read & Cloud Publish
PROJECT_NUM=$(gcloud projects describe "$PROJECT_ID" --format="value(projectNumber)")
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com" \
  --role="roles/agentregistry.admin"
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com" \
  --role="roles/discoveryengine.admin"

# 2. Deploy Cloud Run service with Native IAP enabled
gcloud beta services identity create --service=iap.googleapis.com --project="$PROJECT_ID"
gcloud run deploy skill-viewer \
  --source=. \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --iap \
  --no-allow-unauthenticated \
  --memory=1Gi \
  --timeout=120 \
  --set-env-vars="SKILL_SOURCE=local,SKILLS_DIR=/app/skills,READ_ONLY=true,GCP_PROJECT=${PROJECT_ID},GCP_LOCATION=global,GE_ENGINE_ID=${ENGINE_ID},PORTAL_TITLE=Google Cloud Skill Viewer & DAG Studio"

# 3. Allow IAP service agent to invoke Cloud Run
gcloud run services add-iam-policy-binding skill-viewer \
  --project="$PROJECT_ID" --region="$REGION" \
  --member="serviceAccount:service-${PROJECT_NUM}@gcp-sa-iap.iam.gserviceaccount.com" \
  --role="roles/run.invoker"

# 4. Grant domain-level IAP access
gcloud beta iap web add-iam-policy-binding \
  --project="$PROJECT_ID" --region="$REGION" \
  --resource-type=cloud-run --service=skill-viewer \
  --member="domain:julienmiquel.altostrat.com" \
  --role="roles/iap.httpsResourceAccessor"

gcloud beta iap web add-iam-policy-binding \
  --project="$PROJECT_ID" --region="$REGION" \
  --resource-type=cloud-run --service=skill-viewer \
  --member="domain:google.com" \
  --role="roles/iap.httpsResourceAccessor"
```

> **Cross-Org IAP Note:** When granting IAP access to domains outside the GCP project's home organization (e.g., `@google.com` accessing a service hosted in `@julienmiquel.altostrat.com`), configure **Google Auth Platform** as **External (Published to Production)**, create a Web OAuth 2.0 Client with redirect URI `https://iap.googleapis.com/v1/oauth/clientIds/<CLIENT_ID>:handleRedirect`, and bind it via `gcloud iap settings set` on the Cloud Run IAP resource.

---

## Running Tests

```bash
python3 -B -m unittest discover -s tests -v
```

Includes hermetic coverage for:
- Acyclic DAG Kahn + 3-color DFS cycle detection (self-loops & multi-hop cycles)
- Fan-Out ×3 / Fan-In `all` lossless `SKILL.md` round-trip
- Bilingual English (`IF/ELSE`, `after:`) & French (`Si/Sinon`, `après:`) compatibility
- Multi-source upload (`.zip`, folder tree, raw Markdown), GitHub URL normalization, regional Discovery Engine routing & SSRF URL guard
- Cloud publish cycle-guard (`HTTP 422`) & strict lowercase sub-skill extraction (excluding CSS at-rules, Swift/Java decorators, and npm scopes)
- IAP header extraction (`X-Goog-Authenticated-User-Email`)
- Zero-CDN CSP verification & `node --check` validation on embedded JavaScript
