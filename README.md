# Google Cloud Skill Viewer & Acyclic DAG Studio

[![CI](https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Standard: agentskills.io](https://img.shields.io/badge/Standard-agentskills.io-1A73E8.svg)](https://agentskills.io)

An enterprise, **zero-CDN**, Light/Dark **Acyclic DAG Workflow Studio & Skill Viewer** built on the open **`agentskills.io`** standard (`SKILL.md` + `.zip`) and **Google Cloud Agent Registry**.

Designed to give engineering and business teams full visual clarity, deterministic parallel wave modeling, live cycle protection, and interactive dry-run simulation as organizations move from legacy Gemini Enterprise Agent Workflows to **Gemini Agent** — with **zero vendor lock-in**.

> **Live Demo Video (English, 1080p + Chapters + 9:16 Short):** [Watch Executive Walkthrough](https://gemini-agent.lab-demo.cloud/skill-viewer/index.html)  
> **Live Cloud Run Deployment (Google Cloud IAP Protected):** `https://skill-viewer-135221719426.europe-west9.run.app` (restricted via IAP to `@julienmiquel.altostrat.com` & `@google.com`)

---

## Executive Architecture

![Google Cloud Skill Viewer & Acyclic DAG Studio Architecture](assets/skill_viewer_architecture_infographic.jpg)

```mermaid
flowchart TB
    subgraph Users["1. Enterprise Identity & Access (Cloud Run Native IAP)"]
        U["Authenticated Users\n(@google.com & @julienmiquel.altostrat.com)"]
        IAP["Google Cloud Identity-Aware Proxy\n• X-Goog-Authenticated-User-Email\n• Zero-Trust OAuth 2.0 Enforcement"]
    end

    subgraph App["2. Skill Viewer & Acyclic DAG Studio (Cloud Run europe-west9)"]
        UI["Zero-CDN Light/Dark Enterprise Portal\n• Interactive SVG Acyclic DAG Canvas\n• Visual DAG Studio + Wave Dry-Run Simulator\n• Pure-JS PKZIP & SKILL.md Round-Trip"]
        DAG["Deterministic Acyclic DAG Engine\n• Kahn Topological Sort (Waves W0..Wn)\n• 3-Color DFS Live Cycle Guard\n• agentskills.io Compliance Auditor"]
        Conn["Multi-Source Runtime Connectors\n• SSRF-Guarded URL Importer\n• Parallel ThreadPool ZIP Hydrator"]
    end

    subgraph Sources["3. Connected Skill Ecosystems"]
        AR["Google Cloud Agent Registry\n(Private Enterprise Skills · ADC)"]
        Store["Gemini Enterprise & GCP Skills Store\n(discoveryengine & cloud.google.com)"]
        Local["Local Folders & Browser Directory Picker\n(SKILL.md + scripts/ + references/)"]
        Upload["Drag-and-Drop .zip / SKILL.md & GitHub URLs"]
    end

    U --> IAP --> UI
    UI <--> DAG
    UI <--> Conn
    Conn <--> AR
    Conn <--> Store
    Conn <--> Local
    Conn <--> Upload
```

<details>
<summary>View Exact Technical Mermaid Render (PNG)</summary>

![Technical Mermaid Architecture Diagram](assets/skill_viewer_architecture_mermaid.png)

</details>

---

## Key Capabilities

### 1. Multi-Source Runtime Skill Connectors
Connect, filter, and merge skills live from 5 enterprise sources inside the **Connect Skill Sources Hub**:

| Source | Protocol / Mechanism | Highlights |
| :--- | :--- | :--- |
| **Google Cloud Agent Registry** | `agentregistry.googleapis.com/v1alpha` (ADC) | Private organizational skills + parallel `ThreadPoolExecutor` revision ZIP hydration |
| **Gemini Enterprise & GCP Skills Store** | `discoveryengine` & `cloud.google.com` publishers | Browse curated official catalogs or discover skills attached to a live Discovery Engine Assistant |
| **Local Workspace & Browser Folder Picker** | Server directory OR `<input webkitdirectory>` | Works locally AND on Cloud Run — pick any local `skills/` directory directly from the browser |
| **Drag-and-Drop Upload** | Global window dropzone + `/api/import/upload` | Drop Agent Registry `.zip` archives, `SKILL.md` files, or paste raw Markdown |
| **GitHub / HTTPS URL Import** | `/api/import/url` with strict SSRF protection | Supports GitHub `blob` files, GitHub `tree` folders, raw `SKILL.md`, and `.zip` URLs |

### 2. Acyclic DAG Engine & Live Cycle Guard
- **Kahn Topological Wave Sort (`WAVE 0..Wn`)**: Automatically partitions parallel Fan-Out branches (`×N PARALLEL`) and Fan-In barriers (`join: all | any`).
- **3-Color DFS Cycle Guard**: Runs in sub-millisecond `O(V + E)` time on every Studio edge edit and API request (`HTTP 422`), immediately blocking self-loops and multi-hop back-edges while surfacing the exact loop path (`SPLIT1 → BQ1 → JOIN1 → COND1 → HITL1 → GUARD1 → END1 → SPLIT1`).
- **Lossless `SKILL.md` Round-Trip**: Human-readable Markdown annotations (`**[JOIN1]** `(type: merge | after: BQ1, FX1, AUD1 | join: all | output: consolidated_brief)``) compile bidirectionally with zero information loss — supporting both English (`after:`, `output:`, `join:`, `IF/ELSE`) and French (`après:`, `sortie:`, `fusion:`, `Si/Sinon`) skills.

### 3. Interactive Wave-by-Wave Dry-Run Simulator & Zero-CDN Light/Dark UI
- Step through topological waves, watch parallel branches illuminate concurrently, select conditional `YES` / `ELSE` paths interactively, and **Approve / Reject** transparent **Human-in-the-Loop Validation Gates**.
- Built with zero external CDN scripts (strict CSP / `about:srcdoc` safe), Light/Dark color-scheme support (`light-dark()` + FOUC-free `<meta name="color-scheme">`), and pure-JS offline PKZIP `.zip` bundle export.

---

## Interface Previews

| Acyclic DAG Explorer (Light Mode) | Visual DAG Studio & Live Cycle Guard |
| :---: | :---: |
| ![Acyclic DAG Explorer](assets/ui_preview_light.png) | ![Visual DAG Studio & Cycle Guard](assets/ui_preview_studio_cycleguard.png) |

| Connect Skill Sources Hub | Dark Mode & Wave Dry-Run Simulator |
| :---: | :---: |
| ![Connect Skill Sources Hub](assets/ui_preview_sources_hub.png) | ![Dark Mode & Wave Simulator](assets/ui_preview_dark_simulator.png) |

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

# 1. Grant Cloud Run runtime service account read access to Agent Registry & Discovery Engine
PROJECT_NUM=$(gcloud projects describe "$PROJECT_ID" --format="value(projectNumber)")
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com" \
  --role="roles/agentregistry.viewer"
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${PROJECT_NUM}-compute@developer.gserviceaccount.com" \
  --role="roles/discoveryengine.viewer"

# 2. Deploy Cloud Run service with Native IAP enabled
gcloud beta services identity create --service=iap.googleapis.com --project="$PROJECT_ID"
gcloud beta run deploy skill-viewer \
  --source=. \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --iap \
  --no-allow-unauthenticated \
  --memory=1Gi \
  --set-env-vars="SKILL_SOURCE=local,SKILLS_DIR=/app/skills,READ_ONLY=true,GCP_PROJECT=${PROJECT_ID},GCP_LOCATION=global"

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

---

## Running Tests

```bash
python3 -B -m unittest discover -s tests -v
```

Includes hermetic coverage for:
- Acyclic DAG Kahn + 3-color DFS cycle detection (self-loops & multi-hop cycles)
- Fan-Out ×3 / Fan-In `all` lossless `SKILL.md` round-trip
- Bilingual English (`IF/ELSE`, `after:`) & French (`Si/Sinon`, `après:`) compatibility
- Multi-source upload (`.zip`, folder tree, raw Markdown) & SSRF URL guard
- IAP header extraction (`X-Goog-Authenticated-User-Email`)
- Zero-CDN CSP verification & `node --check` validation on embedded JavaScript
