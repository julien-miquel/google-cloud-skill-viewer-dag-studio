"""Zero-CDN interactive HTML portal renderer for Google Cloud Skill Viewer & Acyclic DAG Workflow Studio.

Renders a single self-contained English HTML page (strict CSP / `about:srcdoc` safe, zero external CDN scripts)
combining:
  - Enterprise Top Command Bar with Google Cloud IAP identity indicator & Light/Dark mode toggle
  - Multi-Source Connector Hub (Google Cloud Agent Registry, Gemini Enterprise & Google Cloud Skills Store,
    Local Directory / Browser Folder Picker, Drag-and-Drop `.zip`/`SKILL.md` Upload, GitHub / HTTPS URL)
  - Read-only Skill Explorer (Wave-layered SVG Acyclic DAG, Tools & Compliance, Dependency Graph, Mermaid, SKILL.md)
  - Visual Acyclic DAG Workflow Studio (Fan-Out / Fan-In, Live Cycle Guard, Pro-Code Sync, Undo/Redo)
  - Interactive Wave-by-Wave Dry-Run Simulator (Branch Selection + Transparent Human Validation Gate)
  - Pure-JS PKZIP bundle exporter + local server persistence API integration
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
  <!-- Enterprise Top Command Bar -->
  <header class="topbar">
    <div class="topbar-left">
      <div class="brand-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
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
        <input type="search" id="search-input" aria-label="Filter skills" placeholder="Filter by skill name, tool, source…">
      </div>
      <div class="source-chips" id="source-chips" role="group" aria-label="Filter by source"></div>
      <div class="skill-list" id="skill-list"></div>
    </aside>

    <main id="main-view"></main>
  </div>

  <!-- Global Drag & Drop Overlay -->
  <div class="global-drop-overlay" id="global-drop-overlay" aria-hidden="true">
    <div class="global-drop-box">
      <div style="font-size:36px;">📦</div>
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
        <button type="button" class="conn-tab" data-conn-tab="skills_store">🏪 Skills Store</button>
        <button type="button" class="conn-tab" data-conn-tab="local">📁 Local / Folder</button>
        <button type="button" class="conn-tab" data-conn-tab="upload">📤 Upload (.zip / .md)</button>
        <button type="button" class="conn-tab" data-conn-tab="github">🔗 GitHub / URL</button>
      </div>

      <div id="conn-status-msg" style="font-size:12px;color:var(--gcp-blue);font-weight:600;margin-bottom:10px;"></div>

      <!-- Tab 1: Google Cloud Agent Registry -->
      <div class="conn-panel active" data-conn-panel="agent_registry">
        <p style="margin:0 0 12px;font-size:12.5px;color:var(--text-muted);line-height:1.5;">
          Connect directly to <strong>Google Cloud Agent Registry</strong> (<code>agentregistry.googleapis.com/v1alpha</code>) via Application Default Credentials to inspect governed enterprise skills and active revision ZIPs.
        </p>
        <form id="form-conn-ar">
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-ar-project">GCP Project ID</label>
              <input type="text" id="conn-ar-project" required placeholder="e.g. sobi-1">
            </div>
            <div class="field">
              <label for="conn-ar-location">Location</label>
              <input type="text" id="conn-ar-location" value="global" required>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-ar-scope">Registry Scope</label>
              <select id="conn-ar-scope">
                <option value="private" selected>Private Enterprise Skills (Org-Owned)</option>
                <option value="all">All Registry Skills (Private + Publishers)</option>
              </select>
            </div>
            <div class="field">
              <label for="conn-ar-mode">Workspace Load Mode</label>
              <select id="conn-ar-mode">
                <option value="merge" selected>Merge into current workspace</option>
                <option value="replace">Replace current workspace</option>
              </select>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-ar-query">Keyword Filter (optional)</label>
              <input type="text" id="conn-ar-query" placeholder="e.g. marketing, sap, finance…">
            </div>
            <div class="field">
              <label for="conn-ar-limit">Max Skills to Hydrate</label>
              <input type="number" id="conn-ar-limit" value="16" min="1" max="80">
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
        <p style="margin:0 0 12px;font-size:12.5px;color:var(--text-muted);line-height:1.5;">
          Browse official curated catalogs from the <strong>Gemini Enterprise Skills Store</strong>, <strong>Google Cloud Skills Store</strong>, or inspect skills currently bound to a live Gemini Enterprise engine.
        </p>
        <div class="store-card-grid">
          <div class="store-card selected" data-store-cat="gemini_enterprise">
            <strong>Gemini Enterprise Store</strong>
            <p>Official business &amp; workflow skills (`discoveryengine` publisher).</p>
          </div>
          <div class="store-card" data-store-cat="google_cloud">
            <strong>Google Cloud Official</strong>
            <p>First-party GCP architecture, BigQuery &amp; Cloud Run skills.</p>
          </div>
          <div class="store-card" data-store-cat="gemini_engine">
            <strong>Live GE Engine Skills</strong>
            <p>Skills attached directly to a Discovery Engine Assistant.</p>
          </div>
        </div>
        <form id="form-conn-store">
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-store-project">GCP Project ID</label>
              <input type="text" id="conn-store-project" required placeholder="e.g. sobi-1">
            </div>
            <div class="field" id="conn-store-engine-wrap" style="display:none;">
              <label for="conn-store-engine">Gemini Enterprise Engine ID</label>
              <input type="text" id="conn-store-engine" value="global-gemini-enterprise">
            </div>
            <div class="field">
              <label for="conn-store-mode">Workspace Load Mode</label>
              <select id="conn-store-mode">
                <option value="merge" selected>Merge into current workspace</option>
                <option value="replace">Replace current workspace</option>
              </select>
            </div>
          </div>
          <div class="form-grid-2">
            <div class="field">
              <label for="conn-store-query">Search Store Catalog (optional)</label>
              <input type="text" id="conn-store-query" placeholder="e.g. bigquery, prior-auth, cloud-run…">
            </div>
            <div class="field">
              <label for="conn-store-limit">Max Skills to Load</label>
              <input type="number" id="conn-store-limit" value="16" min="1" max="80">
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:6px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action" id="btn-submit-store">Connect to Skills Store</button>
          </div>
        </form>
      </div>

      <!-- Tab 3: Local Directory / Browser Folder Picker -->
      <div class="conn-panel" data-conn-panel="local">
        <div class="field">
          <label for="browser-folder-input">Import Local Folder from Your Computer (Works on Cloud Run &amp; Local)</label>
          <span class="hint">Select any local <code>skills/</code> folder containing one or more <code>&lt;slug&gt;/SKILL.md</code> directories, scripts, and references.</span>
          <input type="file" id="browser-folder-input" webkitdirectory directory multiple>
        </div>
        <hr style="border:none;border-top:1px solid var(--border);margin:16px 0;">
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

      <!-- Tab 4: Upload (.zip / SKILL.md / Paste) -->
      <div class="conn-panel" data-conn-panel="upload">
        <div class="dropzone" id="upload-dropzone">
          <div style="font-size:28px;margin-bottom:6px;">📦</div>
          <div class="dropzone-title">Drop `.zip` Agent Registry Bundles or `SKILL.md` Files</div>
          <div class="dropzone-sub">or click here to browse files from your device</div>
          <input type="file" id="upload-file-input" accept=".zip,.md,.txt,application/zip,text/markdown" multiple style="display:none;">
        </div>
        <form id="form-upload-md">
          <div class="field">
            <label for="upload-raw-md">Or Paste Raw `SKILL.md` Content</label>
            <textarea
              id="upload-raw-md"
              required
              style="min-height:160px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;"
              placeholder="---&#10;name: custom-dag-skill&#10;description: &quot;Acyclic DAG skill workflow...&quot;&#10;---&#10;&#10;## 1. Parallel Phase&#10;- **[SPLIT1]** `(type: parallel | after: TRIG)` Split workflow"
            ></textarea>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action">Import &amp; Compile DAG</button>
          </div>
        </form>
      </div>

      <!-- Tab 5: GitHub / HTTPS URL -->
      <div class="conn-panel" data-conn-panel="github">
        <p style="margin:0 0 12px;font-size:12.5px;color:var(--text-muted);line-height:1.5;">
          Import skills directly from any public GitHub file (<code>blob</code>), GitHub repository directory (<code>tree</code>), raw <code>SKILL.md</code> URL, or remote <code>.zip</code> archive.
        </p>
        <form id="form-conn-url">
          <div class="field">
            <label for="conn-url-input">GitHub or Public HTTPS URL</label>
            <input type="url" id="conn-url-input" required placeholder="https://github.com/org/repo/blob/main/skills/my-skill/SKILL.md">
          </div>
          <div style="display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" data-close-dialog="dlg-sources">Cancel</button>
            <button type="submit" class="btn-action" id="btn-submit-url">Import from URL</button>
          </div>
        </form>
      </div>
    </div>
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
        <p id="delete-confirm-text" style="margin:0;font-size:13.5px;line-height:1.55;color:var(--text-muted);"></p>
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
