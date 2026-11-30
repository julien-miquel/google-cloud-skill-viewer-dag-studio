"""Zero-CDN interactive HTML portal renderer for Google Cloud Skill Viewer & Acyclic DAG Workflow Studio v3.

Renders a single self-contained English HTML page (strict CSP / `about:srcdoc` safe, zero external CDN scripts)
combining:
  - Frosted Enterprise Top Command Bar with Google Cloud IAP identity indicator & Light/Dark mode toggle
  - Multi-Source Connector Hub with live GCP Locations & Discovery Engine discovery, rich sub-filters,
    and full recursive GitHub repo/folder import
  - Cloud Publish / Update modal pushing edits directly back to Agent Registry (new revision .zip)
    and/or Gemini Enterprise Skills Store (`skillAgentDefinition`)
  - Sidebar with Source Pills + Sub-Source / Domain Category / DAG Trait sub-filters
  - Interactive Acyclic DAG Flow (10%-200% zoom HUD + Fit + Wheel zoom), Visual DAG Studio,
    Clustered Interactive Dependency Graph, Live Zero-CDN Mermaid Graph Compiler, and Pro-Code SKILL.md
"""

from __future__ import annotations

import html
import json
from typing import Any

from portal_script import PORTAL_JS
from portal_styles import PORTAL_CSS


def render_portal_html(
    catalog: list[dict[str, Any]],
    dep_graph: dict[str, Any],
    title: str = "Skill Viewer & DAG Studio",
    writable: bool = False,
    source_mode: str = "local",
    defaults: dict[str, str] | None = None,
    iap_user: str = "",
) -> str:
    """Renders a 100% self-contained, zero-CDN HTML portal (strict CSP safe)."""
    safe_catalog_json = json.dumps(catalog, ensure_ascii=False).replace("</", "<\\/")
    safe_graph_json = json.dumps(dep_graph, ensure_ascii=False).replace("</", "<\\/")
    safe_caps_json = json.dumps(
        {
            "writable": bool(writable),
            "source": source_mode,
            "defaults": defaults or {"project": "sobi-1", "location": "global", "engine_id": "global-gemini-enterprise"},
            "iap_user": iap_user or "",
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")
    escaped_title = html.escape(title)

    js_block = (
        PORTAL_JS.replace("__CATALOG_JSON__", safe_catalog_json)
        .replace("__DEP_GRAPH_JSON__", safe_graph_json)
        .replace("__CAPABILITIES_JSON__", safe_caps_json)
    )

    page = _HTML_SHELL
    page = page.replace("__TITLE__", escaped_title)
    page = page.replace("__PORTAL_CSS__", PORTAL_CSS)
    page = page.replace("__PORTAL_JS__", js_block)
    return page


_HTML_SHELL = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light dark">
  <script data-fouc-theme>
    try {
      const s = localStorage.getItem("color-scheme");
      if (s === "light" || s === "dark") document.querySelector('meta[name="color-scheme"]').content = s;
    } catch (_) {}
  </script>
  <title>__TITLE__</title>
  <style>__PORTAL_CSS__</style>
</head>
<body>
  <!-- Frosted Enterprise Top Command Bar -->
  <header class="topbar">
    <div class="topbar-left">
      <div class="brand-mark" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
          <circle cx="5" cy="12" r="3" fill="#4285F4"/>
          <circle cx="19" cy="6" r="3" fill="#34A853"/>
          <circle cx="19" cy="18" r="3" fill="#FBBC04"/>
          <path d="M7.8 10.8L16.2 7.2M7.8 13.2L16.2 16.8" stroke="#EA4335" stroke-width="2.1" stroke-linecap="round"/>
        </svg>
      </div>
      <div class="brand-titles">
        <h1>__TITLE__</h1>
        <div class="brand-sub">
          <span>Google Cloud Agent Registry</span>
          <span>·</span>
          <span>agentskills.io Acyclic DAG</span>
        </div>
      </div>
      <span class="topbar-divider" aria-hidden="true"></span>
      <button type="button" class="source-status-btn" id="btn-source-status" title="Manage connected skill sources">
        <span class="status-dot" aria-hidden="true"></span>
        <span id="connected-summary-text">Loading sources…</span>
      </button>
    </div>

    <div class="topbar-right">
      <button type="button" class="btn-secondary btn-sm" id="btn-connect-sources">⚡ Connect Sources</button>
      <button type="button" class="btn-secondary btn-sm" id="btn-quick-github">🔗 GitHub Repo</button>
      <button type="button" class="btn-secondary btn-sm" id="btn-quick-upload">📥 Upload</button>
      <button type="button" class="btn-action btn-sm" id="btn-new-skill">+ New DAG</button>
      <button type="button" class="btn-ghost btn-sm" id="btn-theme-toggle" aria-label="Toggle color theme" title="Switch Light / Dark mode">
        <span class="theme-icon-dark">🌙 <span class="visually-hidden">Switch to dark theme</span></span>
        <span class="theme-icon-light">☀️ <span class="visually-hidden">Switch to light theme</span></span>
      </button>
      <span id="iap-user-pill" class="iap-pill local">Cloud Studio</span>
    </div>
  </header>

  <!-- Main Workspace Shell -->
  <div class="shell">
    <aside aria-label="Skill Catalog">
      <div class="search-box">
        <input type="search" id="search-input" aria-label="Filter skills" placeholder="Search skills, tools, descriptions…">
      </div>
      <div class="source-chips" id="source-chips" role="group" aria-label="Filter by source"></div>
      <div class="subfilter-bar" id="sidebar-subfilters" aria-label="Sub-filters for Skills Store and Agent Registry"></div>
      <div class="filter-count-row" id="sidebar-count"></div>
      <div class="skill-list" id="skill-list"></div>
    </aside>

    <main id="main-view"></main>
  </div>

  <!-- Global Drag & Drop Overlay -->
  <div class="global-drop-overlay" id="global-drop-overlay" aria-hidden="true">
    <div class="global-drop-box">
      <div style="font-size:34px;">📦</div>
      <h2>Drop Agent Skill Bundle Here</h2>
      <p>Supports Agent Registry <code>.zip</code> archives and <code>SKILL.md</code> files — instant Acyclic DAG compilation.</p>
    </div>
  </div>

  <!-- Toast Stack -->
  <div class="toast-stack" id="toast-stack"></div>

  <!-- Native Modal Dialog: Connect Skill Sources Hub -->
  <dialog id="dlg-sources" closedby="any" aria-labelledby="dlg-sources-title">
    <div class="dlg-head">
      <h1 id="dlg-sources-title">Connect Skill Sources</h1>
      <button type="button" class="dlg-close" data-close-dialog="dlg-sources" aria-label="Close modal">✕</button>
    </div>
    <div class="dlg-body">
      <div class="conn-tabs" role="tablist" aria-label="Skill source connectors">
        <button type="button" class="conn-tab active" data-conn-tab="agent_registry">☁️ Agent Registry</button>
        <button type="button" class="conn-tab" data-conn-tab="skills_store">🏪 Skills Store &amp; GE</button>
        <button type="button" class="conn-tab" data-conn-tab="github">🔗 GitHub Repo / URL</button>
        <button type="button" class="conn-tab" data-conn-tab="local">📁 Local / Folder</button>
        <button type="button" class="conn-tab" data-conn-tab="upload">📤 Upload (.zip / .md)</button>
      </div>

      <div id="conn-status-msg" style="font-size:12px;color:var(--gcp-blue);font-weight:600;margin-bottom:10px;"></div>

      <!-- Tab 1: Google Cloud Agent Registry -->
      <div class="conn-panel active" data-conn-panel="agent_registry">
        <div class="discover-strip">
          <div class="discover-counts" id="discover-summary-ar">
            <span>Discover available GCP locations, Gemini Enterprise engines &amp; catalog counts.</span>
          </div>
          <button type="button" class="btn-secondary btn-xs" id="btn-discover-ar">🔍 Load Available Locations</button>
        </div>
        <form id="form-conn-ar">
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-ar-project">GCP Project ID</label>
              <input type="text" id="conn-ar-project" required placeholder="e.g. sobi-1">
            </div>
            <div class="field">
              <label for="conn-ar-location">Agent Registry Location</label>
              <select id="conn-ar-location">
                <option value="global" selected>global</option>
                <option value="eu">eu</option>
                <option value="us">us</option>
                <option value="europe-west9">europe-west9</option>
                <option value="europe-west1">europe-west1</option>
                <option value="us-central1">us-central1</option>
              </select>
            </div>
          </div>
          <div class="form-grid-3">
            <div class="field">
              <label for="conn-ar-scope">Publisher / Scope Sub-Filter</label>
              <select id="conn-ar-scope">
                <option value="private" selected>Private Enterprise (Org)</option>
                <option value="gemini_enterprise">Gemini Enterprise Store</option>
                <option value="google_cloud">Google Cloud Official</option>
                <option value="all">All Registry Publishers</option>
              </select>
            </div>
            <div class="field">
              <label for="conn-ar-category">Domain Category Sub-Filter</label>
              <select id="conn-ar-category">
                <option value="all" selected>All Categories</option>
                <option value="bigquery">BigQuery &amp; Data</option>
                <option value="cloud-run">Cloud Run &amp; Infra</option>
                <option value="vertex-ai">Vertex AI &amp; Agents</option>
                <option value="marketing">Marketing &amp; Growth</option>
                <option value="finance">Finance &amp; ERP</option>
                <option value="security">Security &amp; Governance</option>
                <option value="workspace">Google Workspace</option>
                <option value="design-ui">Design &amp; Motion UI</option>
                <option value="science">Life Sciences</option>
                <option value="general">General &amp; Ops</option>
              </select>
            </div>
            <div class="field">
              <label for="conn-ar-mode">Load Mode</label>
              <select id="conn-ar-mode">
                <option value="merge" selected>Merge into workspace</option>
                <option value="replace">Replace workspace</option>
              </select>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-ar-query">Keyword Sub-Filter (optional)</label>
              <input type="text" id="conn-ar-query" placeholder="e.g. marketing, sap, finance…">
            </div>
            <div class="field">
              <label for="conn-ar-limit">Max Skills to Hydrate</label>
              <input type="number" id="conn-ar-limit" value="24" min="1" max="100">
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:6px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action" id="btn-submit-ar">Connect to Agent Registry</button>
          </div>
        </form>
      </div>

      <!-- Tab 2: Gemini Enterprise & Google Cloud Skills Store -->
      <div class="conn-panel" data-conn-panel="skills_store">
        <div class="discover-strip">
          <div class="discover-counts" id="discover-summary-store">
            <span>Auto-detect available locations (<code>global</code>, <code>eu</code>, <code>us</code>) &amp; live Gemini Enterprise engines.</span>
          </div>
          <button type="button" class="btn-secondary btn-xs" id="btn-discover-store">🔍 Load Locations &amp; Engines</button>
        </div>
        <div class="store-card-grid">
          <div class="store-card selected" data-store-cat="gemini_enterprise">
            <strong>Gemini Enterprise Store</strong>
            <p>Curated business &amp; workflow skills (<code>discoveryengine</code>).</p>
          </div>
          <div class="store-card" data-store-cat="google_cloud">
            <strong>Google Cloud Official</strong>
            <p>First-party GCP BigQuery, Cloud Run &amp; Vertex skills.</p>
          </div>
          <div class="store-card" data-store-cat="gemini_engine">
            <strong>Live GE Engine Skills</strong>
            <p>Skills attached to a specific Discovery Engine app.</p>
          </div>
        </div>
        <form id="form-conn-store">
          <div class="form-grid-3">
            <div class="field">
              <label for="conn-store-project">GCP Project ID</label>
              <input type="text" id="conn-store-project" required placeholder="e.g. sobi-1">
            </div>
            <div class="field">
              <label for="conn-store-location">Location</label>
              <select id="conn-store-location">
                <option value="global" selected>global</option>
                <option value="eu">eu</option>
                <option value="us">us</option>
              </select>
            </div>
            <div class="field" id="conn-store-engine-wrap" style="display:none;">
              <label for="conn-store-engine">Gemini Enterprise Engine</label>
              <select id="conn-store-engine">
                <option value="global-gemini-enterprise" selected>global-gemini-enterprise (global)</option>
              </select>
            </div>
            <div class="field" id="conn-store-pub-wrap">
              <label for="conn-store-pub">Sub-Catalog / Publisher</label>
              <select id="conn-store-pub">
                <option value="all" selected>All in Selected Store</option>
                <option value="private">Private Org Only</option>
                <option value="gemini_enterprise">Gemini Enterprise Publisher</option>
                <option value="google_cloud">Google Cloud Publisher</option>
              </select>
            </div>
          </div>
          <div class="form-grid-3">
            <div class="field">
              <label for="conn-store-category">Domain Category Sub-Filter</label>
              <select id="conn-store-category">
                <option value="all" selected>All Categories</option>
                <option value="bigquery">BigQuery &amp; Data</option>
                <option value="cloud-run">Cloud Run &amp; Infra</option>
                <option value="vertex-ai">Vertex AI &amp; Agents</option>
                <option value="marketing">Marketing &amp; Growth</option>
                <option value="finance">Finance &amp; ERP</option>
                <option value="security">Security &amp; Governance</option>
                <option value="workspace">Google Workspace</option>
                <option value="design-ui">Design &amp; Motion UI</option>
                <option value="science">Life Sciences</option>
                <option value="general">General &amp; Ops</option>
              </select>
            </div>
            <div class="field">
              <label for="conn-store-query">Keyword Sub-Filter</label>
              <input type="text" id="conn-store-query" placeholder="e.g. bigquery, trading, cloud-run…">
            </div>
            <div class="field">
              <label for="conn-store-mode">Load Mode</label>
              <select id="conn-store-mode">
                <option value="merge" selected>Merge into workspace</option>
                <option value="replace">Replace workspace</option>
              </select>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-store-limit">Max Skills to Load</label>
              <input type="number" id="conn-store-limit" value="24" min="1" max="100">
            </div>
            <div class="field" id="conn-store-custom-engine-wrap" style="display:none;">
              <label for="conn-store-engine-custom">Or Custom Engine ID Override</label>
              <input type="text" id="conn-store-engine-custom" placeholder="Leave blank to use dropdown above">
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:6px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action" id="btn-submit-store">Connect to Skills Store</button>
          </div>
        </form>
      </div>

      <!-- Tab 3: GitHub Repository / Folder / File / ZIP URL -->
      <div class="conn-panel" data-conn-panel="github">
        <p style="margin:0 0 10px;font-size:12px;color:var(--text-muted);line-height:1.5;">
          Load <strong>ALL skills recursively</strong> from any public GitHub repository, subfolder (<code>/tree/&lt;branch&gt;/&lt;folder&gt;</code>), single <code>SKILL.md</code> file, or remote <code>.zip</code> archive — including companion files (<code>RECIPES.md</code>, <code>scripts/</code>).
        </p>
        <form id="form-conn-url">
          <div class="field">
            <label for="conn-url-input">GitHub Repository, Subfolder, or Public HTTPS URL</label>
            <input type="url" id="conn-url-input" required placeholder="https://github.com/emilkowalski/skills/tree/main/skills">
            <div class="preset-row">
              <button type="button" class="preset-btn" data-url-preset="https://github.com/emilkowalski/skills/tree/main/skills">✨ emilkowalski/skills (20 skills)</button>
              <button type="button" class="preset-btn" data-url-preset="https://github.com/julien-miquel/google-cloud-skill-viewer-dag-studio/tree/main/examples">🚀 Flagship Acyclic DAG Examples</button>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-url-limit">Max Skills to Load (Recursive)</label>
              <input type="number" id="conn-url-limit" value="100" min="1" max="200">
            </div>
            <div class="field">
              <label for="conn-url-mode">Workspace Load Mode</label>
              <select id="conn-url-mode">
                <option value="merge" selected>Merge into workspace</option>
                <option value="replace">Replace workspace</option>
              </select>
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action" id="btn-submit-url">Import All Skills from GitHub / URL</button>
          </div>
        </form>
      </div>

      <!-- Tab 4: Local Directory / Browser Folder Picker -->
      <div class="conn-panel" data-conn-panel="local">
        <div class="field">
          <label for="browser-folder-input">Import Local Folder from Your Computer (Works on Cloud Run &amp; Local)</label>
          <span class="hint">Select any local <code>skills/</code> folder containing one or more <code>&lt;slug&gt;/SKILL.md</code> directories, scripts, and references.</span>
          <input type="file" id="browser-folder-input" webkitdirectory directory multiple>
        </div>
        <hr style="border:none;border-top:1px solid var(--border);margin:14px 0;">
        <form id="form-conn-local">
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-local-dir">Server Directory Path (Local CLI / Container)</label>
              <input type="text" id="conn-local-dir" placeholder="/app/skills or ./examples">
            </div>
            <div class="field">
              <label for="conn-local-mode">Load Mode</label>
              <select id="conn-local-mode">
                <option value="merge" selected>Merge into workspace</option>
                <option value="replace">Replace workspace</option>
              </select>
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action">Load Server Directory</button>
          </div>
        </form>
      </div>

      <!-- Tab 5: Upload (.zip / SKILL.md / Paste) -->
      <div class="conn-panel" data-conn-panel="upload">
        <div class="dropzone" id="upload-dropzone">
          <div style="font-size:26px;margin-bottom:5px;">📦</div>
          <div class="dropzone-title">Drop <code>.zip</code> Agent Registry Bundles or <code>SKILL.md</code> Files</div>
          <div class="dropzone-sub">or click here to browse files from your device</div>
          <input type="file" id="upload-file-input" accept=".zip,.md,.txt,application/zip,text/markdown" multiple style="display:none;">
        </div>
        <form id="form-upload-md">
          <div class="field">
            <label for="upload-raw-md">Or Paste Raw <code>SKILL.md</code> Content</label>
            <textarea
              id="upload-raw-md"
              required
              style="min-height:150px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;"
              placeholder="---&#10;name: custom-dag-skill&#10;description: &quot;Acyclic DAG skill workflow...&quot;&#10;---&#10;&#10;## 1. Parallel Phase&#10;- **[SPLIT1]** `(type: parallel | after: TRIG)` Split workflow"
            ></textarea>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action">Import &amp; Compile DAG</button>
          </div>
        </form>
      </div>
    </div>
  </dialog>

  <!-- Native Modal Dialog: Publish / Update Skill in Agent Registry or Skills Store -->
  <dialog id="dlg-publish" closedby="any" aria-labelledby="dlg-publish-title">
    <div class="dlg-head">
      <h1 id="dlg-publish-title">Publish / Update Skill in Google Cloud</h1>
      <button type="button" class="dlg-close" data-close-dialog="dlg-publish" aria-label="Close modal">✕</button>
    </div>
    <form id="form-publish-skill">
      <div class="dlg-body">
        <div id="pub-preflight-bar" class="discover-strip"></div>

        <label style="display:block;font-size:11.5px;font-weight:600;margin-bottom:6px;">Cloud Publish Target</label>
        <div class="store-card-grid">
          <div class="store-card selected" data-pub-target="agent_registry">
            <strong>☁️ Agent Registry</strong>
            <p>Creates skill or uploads new immutable <code>.zip</code> revision.</p>
          </div>
          <div class="store-card" data-pub-target="skills_store">
            <strong>🏪 Gemini Enterprise Store</strong>
            <p>Creates/updates live <code>skillAgentDefinition</code> on Engine.</p>
          </div>
          <div class="store-card" data-pub-target="both">
            <strong>⚡ Dual-Plane Sync (Both)</strong>
            <p>Publishes to Agent Registry <code>.zip</code> AND GE Skills Store.</p>
          </div>
        </div>

        <div class="form-grid-3">
          <div class="field">
            <label for="pub-project">GCP Project ID</label>
            <input type="text" id="pub-project" required placeholder="sobi-1">
          </div>
          <div class="field">
            <label for="pub-location">Location</label>
            <select id="pub-location">
              <option value="global" selected>global</option>
              <option value="eu">eu</option>
              <option value="us">us</option>
            </select>
          </div>
          <div class="field" id="pub-engine-wrap" style="display:none;">
            <label for="pub-engine">Gemini Enterprise Engine</label>
            <select id="pub-engine">
              <option value="global-gemini-enterprise" selected>global-gemini-enterprise (global)</option>
            </select>
          </div>
          <div class="field" id="pub-scope-wrap" style="display:none;">
            <label for="pub-scope">GE Sharing Scope</label>
            <select id="pub-scope">
              <option value="ALL_USERS" selected>ALL_USERS (Org-wide)</option>
              <option value="PRIVATE">PRIVATE (Owner only)</option>
            </select>
          </div>
        </div>

        <div id="pub-result-box" style="display:none;padding:10px 12px;border-radius:9px;font-size:12px;line-height:1.5;margin-top:4px;"></div>
      </div>
      <div class="dlg-foot">
        <button type="button" class="btn-secondary btn-sm" id="btn-discover-pub">🔍 Refresh Locations</button>
        <button type="button" class="btn-secondary" data-close-dialog="dlg-publish">Cancel</button>
        <button type="submit" class="btn-cloud" id="btn-submit-publish">☁️ Publish / Update Now</button>
      </div>
    </form>
  </dialog>

  <!-- Native Modal Dialog: Create New Acyclic DAG Skill -->
  <dialog id="dlg-new-skill" closedby="any" aria-labelledby="dlg-new-title">
    <div class="dlg-head">
      <h1 id="dlg-new-title">Create New Acyclic DAG Skill</h1>
      <button type="button" class="dlg-close" data-close-dialog="dlg-new-skill" aria-label="Close modal">✕</button>
    </div>
    <form id="form-new-skill">
      <div class="dlg-body">
        <div class="field">
          <label for="new-skill-slug">Skill Identifier (kebab-case slug)</label>
          <span id="new-slug-hint" class="hint">Lowercase letters, digits, and hyphens only, 1–64 chars (e.g. supplier-risk-dag).</span>
          <input
            type="text"
            id="new-skill-slug"
            name="slug"
            required
            pattern="^[a-z0-9]+(?:-[a-z0-9]+)*$"
            maxlength="64"
            placeholder="e.g. parallel-finance-dag"
            aria-describedby="new-slug-hint"
            autofocus
          >
          <div class="error-msg">Enter a valid kebab-case slug (e.g. parallel-finance-dag).</div>
        </div>
        <div class="field">
          <label for="new-skill-desc">Business Description (for Gemini Agent &amp; Agent Registry)</label>
          <span id="new-desc-hint" class="hint">Describe trigger conditions and expected outputs (max 1,024 chars).</span>
          <textarea
            id="new-skill-desc"
            name="description"
            required
            maxlength="1024"
            placeholder="Orchestrates parallel BigQuery, FX, and compliance checks with a transparent CFO approval gate."
            aria-describedby="new-desc-hint"
          ></textarea>
          <div class="error-msg">Description is required (1–1,024 chars).</div>
        </div>
        <div class="field">
          <label>Starter Blueprint (Acyclic DAG Template)</label>
          <div class="template-grid" id="template-grid"></div>
        </div>
      </div>
      <div class="dlg-foot">
        <button type="button" class="btn-secondary" data-close-dialog="dlg-new-skill">Cancel</button>
        <button type="submit" class="btn-action">Create &amp; Open in DAG Studio</button>
      </div>
    </form>
  </dialog>

  <!-- Native Modal Dialog: Confirm Delete -->
  <dialog id="dlg-delete-skill" closedby="closerequest" aria-labelledby="dlg-delete-title">
    <div class="dlg-head">
      <h1 id="dlg-delete-title">Delete Skill?</h1>
      <button type="button" class="dlg-close" data-close-dialog="dlg-delete-skill" aria-label="Close modal">✕</button>
    </div>
    <form method="dialog">
      <div class="dlg-body">
        <p id="delete-confirm-text" style="margin:0;font-size:13px;line-height:1.55;color:var(--text-muted);"></p>
      </div>
      <div class="dlg-foot">
        <button type="submit" value="cancel" class="btn-secondary" autofocus>Cancel</button>
        <button type="submit" value="confirm" class="btn-danger">Confirm Delete</button>
      </div>
    </form>
  </dialog>

  <script>__PORTAL_JS__</script>
</body>
</html>
"""
