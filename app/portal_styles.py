"""Enterprise Light/Dark CSS stylesheet for Google Cloud Skill Viewer & Acyclic DAG Studio.

Implements `modern-web-guidance` best practices:
  - `dark-mode-toggle`: `:root { color-scheme: light dark }` mapped from `<meta name="color-scheme">`
    with `light-dark(...)` semantic tokens.
  - `prevent-page-scroll-under-modal-dialog`: `overscroll-behavior: contain` on `dialog:modal`
    and `overflow: hidden; overscroll-behavior: contain` on `dialog::backdrop`.
  - `browser-ui-theming`: `accent-color`, `::selection`, `scrollbar-color` (with `scrollbar-width: auto`),
    `:is(:user-invalid, .user-invalid-fallback)`, `resize: vertical` on `<textarea>`, `::file-selector-button`.
"""

PORTAL_CSS = r"""
:root {
  color-scheme: light dark;
  accent-color: light-dark(#1A73E8, #60A5FA);

  /* Semantic Light/Dark Surfaces */
  --bg-app: light-dark(#F6F8FC, #090E1A);
  --bg-card: light-dark(#FFFFFF, #111827);
  --bg-elevated: light-dark(#FFFFFF, #162033);
  --bg-subtle: light-dark(#F1F5F9, #1A2438);
  --bg-hover: light-dark(#EEF4FF, #1E2D47);
  --bg-canvas: light-dark(#FAFCFF, #0B1221);
  --grid-dot: light-dark(#CBD5E1, #24334C);

  /* Borders */
  --border: light-dark(#E2E8F0, #233047);
  --border-strong: light-dark(#CBD5E1, #334563);

  /* Text (WCAG AA >= 4.5:1) */
  --text-main: light-dark(#0F172A, #F1F5F9);
  --text-muted: light-dark(#475569, #CBD5E1);
  --text-dim: light-dark(#64748B, #94A3B8);

  /* Google Cloud Brand & Semantic Accents */
  --gcp-blue: light-dark(#1A73E8, #60A5FA);
  --gcp-blue-solid: #1A73E8;
  --gcp-blue-dark: #1557B0;
  --gcp-green: light-dark(#137333, #34D399);
  --gcp-amber: light-dark(#B45309, #FBBF24);
  --gcp-red: light-dark(#C5221F, #F87171);
  --gcp-purple: light-dark(#7C3AED, #C084FC);
  --gcp-cyan: light-dark(#0369A1, #38BDF8);
  --gcp-indigo: light-dark(#4338CA, #818CF8);

  /* Tinted surfaces */
  --tint-blue-bg: light-dark(#EFF6FF, rgba(59, 130, 246, 0.16));
  --tint-blue-bd: light-dark(#BFDBFE, rgba(96, 165, 250, 0.42));
  --tint-green-bg: light-dark(#E6F4EA, rgba(16, 185, 129, 0.15));
  --tint-green-bd: light-dark(#A8DAB5, rgba(52, 211, 153, 0.42));
  --tint-amber-bg: light-dark(#FEF7E0, rgba(245, 158, 11, 0.16));
  --tint-amber-bd: light-dark(#FDE68A, rgba(251, 191, 36, 0.42));
  --tint-red-bg: light-dark(#FCE8E6, rgba(239, 68, 68, 0.16));
  --tint-red-bd: light-dark(#F6AEA9, rgba(248, 113, 113, 0.44));
  --tint-purple-bg: light-dark(#F3E8FD, rgba(168, 85, 247, 0.16));
  --tint-purple-bd: light-dark(#D8B4FE, rgba(192, 132, 252, 0.42));
  --tint-cyan-bg: light-dark(#E0F2FE, rgba(14, 165, 233, 0.16));
  --tint-cyan-bd: light-dark(#7DD3FC, rgba(56, 189, 248, 0.42));
  --tint-indigo-bg: light-dark(#EEF2FF, rgba(99, 102, 241, 0.16));
  --tint-indigo-bd: light-dark(#C7D2FE, rgba(129, 140, 248, 0.42));

  --shadow-sm: light-dark(0 1px 2px rgba(15, 23, 42, 0.05), 0 1px 3px rgba(0, 0, 0, 0.35));
  --shadow-md: light-dark(0 6px 20px rgba(15, 23, 42, 0.08), 0 8px 24px rgba(0, 0, 0, 0.45));
  --shadow-lg: light-dark(0 24px 52px rgba(15, 23, 42, 0.18), 0 28px 60px rgba(0, 0, 0, 0.65));

  scrollbar-color: light-dark(#94A3B8 #F1F5F9, #475569 #0F172A);
  scrollbar-width: auto;

  &:has(> head > meta[name="color-scheme"][content="dark"]) {
    color-scheme: dark;
  }
  &:has(> head > meta[name="color-scheme"][content="light"]) {
    color-scheme: light;
  }
}

::selection {
  background: light-dark(rgba(26, 115, 232, 0.22), rgba(96, 165, 250, 0.34));
  color: var(--text-main);
}

* { box-sizing: border-box; }

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
  background: var(--bg-app);
  color: var(--text-main);
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
}

.visually-hidden:where(:not(:focus-within, :active)) {
  position: absolute !important;
  clip-path: inset(50%) !important;
  overflow: hidden !important;
  width: 1px !important;
  height: 1px !important;
  margin: -1px !important;
  padding: 0 !important;
  border: 0 !important;
  white-space: nowrap !important;
}

/* Theme toggle visibility without JS class reliance (dark-mode-toggle) */
.theme-icon-light { display: none; }
.theme-icon-dark { display: inline-flex; align-items: center; gap: 5px; }
@media (prefers-color-scheme: dark) {
  :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .theme-icon-dark { display: none; }
  :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .theme-icon-light { display: inline-flex; align-items: center; gap: 5px; }
}
:root:has(> head > meta[name="color-scheme"][content="dark"]) .theme-icon-dark { display: none; }
:root:has(> head > meta[name="color-scheme"][content="dark"]) .theme-icon-light { display: inline-flex; align-items: center; gap: 5px; }
:root:has(> head > meta[name="color-scheme"][content="light"]) .theme-icon-light { display: none; }
:root:has(> head > meta[name="color-scheme"][content="light"]) .theme-icon-dark { display: inline-flex; align-items: center; gap: 5px; }

/* Enterprise Top Command Bar */
.topbar {
  height: 58px;
  flex-shrink: 0;
  background: var(--bg-card);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 18px;
  gap: 14px;
  z-index: 20;
  box-shadow: var(--shadow-sm);
}
.topbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--tint-blue-bg);
  border: 1px solid var(--tint-blue-bd);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.brand-titles {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.brand-titles h1 {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-sub {
  font-size: 11px;
  color: var(--text-dim);
  display: flex;
  align-items: center;
  gap: 6px;
}
.topbar-divider {
  width: 1px;
  height: 24px;
  background: var(--border);
  flex-shrink: 0;
}
.source-status-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--bg-subtle);
  color: var(--text-main);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.14s ease, background 0.14s ease;
  white-space: nowrap;
}
.source-status-btn:hover {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: #10B981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.22);
}
.topbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.iap-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 999px;
  background: var(--tint-green-bg);
  border: 1px solid var(--tint-green-bd);
  color: var(--gcp-green);
  font-size: 11.5px;
  font-weight: 600;
  max-width: 240px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.iap-pill.local {
  background: var(--bg-subtle);
  border-color: var(--border-strong);
  color: var(--text-muted);
}

/* Workspace Shell */
.shell {
  display: flex;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

/* Sidebar */
aside {
  width: 308px;
  flex-shrink: 0;
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  transition: width 0.18s ease;
}
body.studio-active aside {
  width: 248px;
}
.search-box {
  padding: 12px 14px 10px;
  border-bottom: 1px solid var(--border);
}
.search-box input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border-strong);
  border-radius: 9px;
  font-size: 13px;
  background: var(--bg-app);
  color: var(--text-main);
  outline: none;
  transition: border-color 0.14s ease, box-shadow 0.14s ease;
}
.search-box input:focus {
  border-color: var(--gcp-blue);
  box-shadow: 0 0 0 3px rgba(26, 115, 232, 0.16);
}
.source-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  padding: 8px 14px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-app);
}
.source-chip {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--bg-card);
  color: var(--text-muted);
  cursor: pointer;
  user-select: none;
  transition: all 0.12s ease;
}
.source-chip:hover {
  border-color: var(--gcp-blue);
  color: var(--gcp-blue);
}
.source-chip.active {
  background: var(--gcp-blue-solid);
  border-color: var(--gcp-blue-solid);
  color: #FFFFFF;
}
.skill-list {
  flex: 1;
  overflow-y: auto;
  padding: 10px 12px;
}
.skill-card {
  position: relative;
  padding: 11px 13px 11px 15px;
  border: 1px solid var(--border);
  border-radius: 11px;
  margin-bottom: 8px;
  cursor: pointer;
  background: var(--bg-card);
  transition: border-color 0.14s ease, background 0.14s ease, transform 0.12s ease, box-shadow 0.14s ease;
}
.skill-card:hover {
  border-color: var(--gcp-blue);
  box-shadow: var(--shadow-sm);
}
.skill-card.active {
  border-color: var(--gcp-blue);
  background: var(--bg-hover);
  box-shadow: var(--shadow-sm);
}
.skill-card.active::before {
  content: "";
  position: absolute;
  left: 0;
  top: 8px;
  bottom: 8px;
  width: 3.5px;
  border-radius: 0 4px 4px 0;
  background: var(--gcp-blue-solid);
}
.skill-card-title {
  font-weight: 600;
  font-size: 12.5px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
  color: var(--text-main);
  word-break: break-word;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.skill-card-desc {
  margin-top: 4px;
  font-size: 11.5px;
  color: var(--text-dim);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.skill-card-meta {
  margin-top: 7px;
  font-size: 10.5px;
  color: var(--text-dim);
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}
.dirty-dot {
  font-size: 10px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--tint-amber-bg);
  color: var(--gcp-amber);
  border: 1px solid var(--tint-amber-bd);
  flex-shrink: 0;
}

/* Source Origin Pills */
.src-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  letter-spacing: 0.02em;
  white-space: nowrap;
}
.src-pill.agent_registry { background: var(--tint-blue-bg); color: var(--gcp-blue); border: 1px solid var(--tint-blue-bd); }
.src-pill.skills_store { background: var(--tint-purple-bg); color: var(--gcp-purple); border: 1px solid var(--tint-purple-bd); }
.src-pill.local { background: var(--tint-green-bg); color: var(--gcp-green); border: 1px solid var(--tint-green-bd); }
.src-pill.upload { background: var(--tint-amber-bg); color: var(--gcp-amber); border: 1px solid var(--tint-amber-bd); }
.src-pill.github { background: var(--tint-cyan-bg); color: var(--gcp-cyan); border: 1px solid var(--tint-cyan-bd); }

/* Badges */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.01em;
  white-space: nowrap;
}
.badge.pass { background: var(--tint-green-bg); color: var(--gcp-green); border: 1px solid var(--tint-green-bd); }
.badge.warn { background: var(--tint-amber-bg); color: var(--gcp-amber); border: 1px solid var(--tint-amber-bd); }
.badge.fail { background: var(--tint-red-bg); color: var(--gcp-red); border: 1px solid var(--tint-red-bd); }
.badge.info { background: var(--tint-blue-bg); color: var(--gcp-blue); border: 1px solid var(--tint-blue-bd); }
.badge.purple { background: var(--tint-purple-bg); color: var(--gcp-purple); border: 1px solid var(--tint-purple-bd); }
.badge.cyan { background: var(--tint-cyan-bg); color: var(--gcp-cyan); border: 1px solid var(--tint-cyan-bd); }
.badge.indigo { background: var(--tint-indigo-bg); color: var(--gcp-indigo); border: 1px solid var(--tint-indigo-bd); }
.badge.neutral { background: var(--bg-subtle); color: var(--text-muted); border: 1px solid var(--border-strong); }

/* Buttons */
.btn, button.btn-action, button.btn-secondary, button.btn-danger, button.btn-ghost {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: 9px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease, transform 0.08s ease;
  white-space: nowrap;
}
button:disabled { opacity: 0.45; cursor: not-allowed; }
.btn-action {
  background: var(--gcp-blue-solid);
  color: #FFFFFF;
  border: 1px solid var(--gcp-blue-solid);
}
.btn-action:hover:not(:disabled) { background: var(--gcp-blue-dark); border-color: var(--gcp-blue-dark); }
.btn-secondary {
  background: var(--bg-card);
  color: var(--text-main);
  border: 1px solid var(--border-strong);
}
.btn-secondary:hover:not(:disabled) { background: var(--bg-subtle); border-color: var(--gcp-blue); }
.btn-ghost {
  background: transparent;
  color: var(--text-muted);
  border: 1px solid transparent;
}
.btn-ghost:hover:not(:disabled) { background: var(--bg-subtle); color: var(--text-main); }
.btn-danger {
  background: var(--tint-red-bg);
  color: var(--gcp-red);
  border: 1px solid var(--tint-red-bd);
}
.btn-danger:hover:not(:disabled) { filter: brightness(0.95); }
.btn-sm { padding: 5px 10px; font-size: 11.5px; border-radius: 7px; }

/* Main Content */
main {
  flex: 1;
  overflow-y: auto;
  padding: 18px 24px 32px;
  min-width: 0;
}
.panel {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 18px 20px;
  margin-bottom: 16px;
  box-shadow: var(--shadow-sm);
}
.header-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  flex-wrap: wrap;
}
.skill-heading {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.02em;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.skill-heading code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 18px;
}
.skill-desc {
  margin: 7px 0 0;
  font-size: 13.5px;
  color: var(--text-muted);
  line-height: 1.52;
  max-width: 820px;
}
.header-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px;
  margin-top: 12px;
}
.urn-chip {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 11px;
  padding: 3px 9px;
  border-radius: 7px;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  color: var(--text-muted);
  max-width: 380px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

/* Segmented Mode Switch */
.seg-switch {
  display: inline-flex;
  background: var(--bg-subtle);
  padding: 3px;
  border-radius: 10px;
  border: 1px solid var(--border);
}
.seg-switch button {
  padding: 5px 12px;
  border-radius: 7px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.seg-switch button.active {
  background: var(--bg-card);
  color: var(--gcp-blue);
  box-shadow: var(--shadow-sm);
}

/* KPI Strip */
.dag-kpi-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}
.dag-kpi {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 11px 14px;
  box-shadow: var(--shadow-sm);
}
.dag-kpi-label {
  font-size: 11px;
  color: var(--text-dim);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.dag-kpi-val {
  font-size: 17px;
  font-weight: 700;
  margin-top: 4px;
  color: var(--text-main);
}
.dag-kpi-val.ok { color: var(--gcp-green); }
.dag-kpi-val.bad { color: var(--gcp-red); }

/* Tabs */
.tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.tab-btn {
  padding: 9px 15px;
  border: none;
  border-bottom: 2.5px solid transparent;
  background: transparent;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
  transition: color 0.12s ease, border-color 0.12s ease;
}
.tab-btn:hover { color: var(--text-main); }
.tab-btn.active {
  color: var(--gcp-blue);
  border-bottom-color: var(--gcp-blue);
}

/* Flowchart Canvas & Toolbar */
.canvas-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.legend-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 11.5px;
  color: var(--text-muted);
}
.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.legend-swatch {
  width: 10px;
  height: 10px;
  border-radius: 3px;
}
.svg-stage-wrap {
  display: grid;
  grid-template-columns: 1fr 310px;
  gap: 14px;
  align-items: start;
}
.svg-stage-wrap.no-side {
  grid-template-columns: 1fr;
}
.svg-canvas-box {
  background-color: var(--bg-canvas);
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 20px 20px;
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: auto;
  min-height: 460px;
  max-height: 70vh;
  padding: 14px;
  position: relative;
}
.svg-canvas-box svg {
  display: block;
  margin: 0 auto;
  transform-origin: top left;
  transition: transform 0.12s ease;
}
.flow-node { cursor: pointer; }
.flow-node rect.node-card {
  transition: stroke-width 0.12s ease, filter 0.12s ease;
}
.flow-node:hover rect.node-card {
  filter: drop-shadow(0 4px 10px rgba(26, 115, 232, 0.22));
}
.flow-node.selected rect {
  stroke: #1A73E8 !important;
  stroke-width: 2.8px !important;
  filter: drop-shadow(0 0 0 3px rgba(26, 115, 232, 0.28));
}
.flow-node.sim-active rect {
  stroke: #0284C7 !important;
  stroke-width: 3.2px !important;
  filter: drop-shadow(0 0 10px rgba(2, 132, 199, 0.45));
}
.flow-node.sim-done rect {
  stroke: #10B981 !important;
  stroke-width: 2.4px !important;
}
.flow-node.sim-blocked rect {
  stroke: #EF4444 !important;
  stroke-width: 3px !important;
}
.flow-node.cycle-err rect {
  stroke: #EF4444 !important;
  stroke-width: 3px !important;
  stroke-dasharray: 5 3;
}
.phase-band {
  fill: light-dark(rgba(226, 232, 240, 0.34), rgba(30, 41, 59, 0.48));
  stroke: var(--border);
  stroke-dasharray: 4 4;
}
.dep-node { cursor: pointer; }

/* Inspector Card */
.inspector-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
  position: sticky;
  top: 0;
}
.inspector-card h3 {
  margin: 0 0 8px;
  font-size: 13.5px;
  font-weight: 700;
}

/* Simulation Banner */
.sim-banner {
  background: var(--tint-cyan-bg);
  border: 1px solid var(--tint-cyan-bd);
  border-radius: 12px;
  padding: 12px 16px;
  margin-bottom: 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.sim-banner.hitl-pause {
  background: var(--tint-amber-bg);
  border-color: var(--tint-amber-bd);
}
.sim-banner.complete {
  background: var(--tint-green-bg);
  border-color: var(--tint-green-bd);
}
.sim-banner.rejected {
  background: var(--tint-red-bg);
  border-color: var(--tint-red-bd);
}
.sim-banner-text {
  font-size: 13px;
  line-height: 1.45;
  flex: 1;
  min-width: 240px;
}
.sim-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* Studio 3-Pane Editor */
.studio-layout {
  display: grid;
  grid-template-columns: 248px 1fr 318px;
  gap: 14px;
  align-items: start;
}
@media (max-width: 1240px) {
  .studio-layout {
    grid-template-columns: 220px 1fr;
  }
}
.studio-pane {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 13px 14px;
  max-height: 74vh;
  overflow-y: auto;
}
.studio-pane h3 {
  margin: 0 0 10px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-dim);
}
.palette-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 6px;
}
.palette-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  text-align: left;
  padding: 7px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-app);
  color: var(--text-main);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.12s ease, background 0.12s ease;
}
.palette-btn:hover {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}

/* Forms & Validation (modern-web-guidance) */
.field {
  margin-bottom: 12px;
}
.field label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 4px;
  color: var(--text-main);
}
.field .hint {
  display: block;
  font-size: 11px;
  color: var(--text-dim);
  margin-bottom: 5px;
  line-height: 1.4;
}
.field input[type="text"],
.field input[type="url"],
.field input[type="number"],
.field input[type="search"],
.field select,
.field textarea {
  width: 100%;
  padding: 7px 10px;
  border-radius: 8px;
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  color: var(--text-main);
  font-size: 12.5px;
  font-family: inherit;
  outline: none;
}
.field textarea {
  resize: vertical;
  min-height: 76px;
}
.field input:focus,
.field select:focus,
.field textarea:focus {
  border-color: var(--gcp-blue);
  box-shadow: 0 0 0 3px rgba(26, 115, 232, 0.16);
}
.field input:not(input[type="range"]):is(:user-invalid, .user-invalid-fallback),
.field textarea:is(:user-invalid, .user-invalid-fallback) {
  border-color: var(--gcp-red);
  background: var(--tint-red-bg);
}
.error-msg {
  display: none;
  margin-top: 4px;
  font-size: 11.5px;
  color: var(--gcp-red);
  font-weight: 600;
}
.field:has(:is(:user-invalid, .user-invalid-fallback)) .error-msg {
  display: block;
}
input[type="file"]::file-selector-button {
  padding: 6px 12px;
  border-radius: 7px;
  border: 1px solid var(--border-strong);
  background: var(--bg-card);
  color: var(--text-main);
  font-weight: 600;
  font-size: 12px;
  margin-right: 10px;
  cursor: pointer;
}
input[type="file"]::file-selector-button:hover {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}

/* Edge List & Preset Chips */
.edge-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 6px 8px;
  border-radius: 7px;
  background: var(--bg-app);
  border: 1px solid var(--border);
  margin-bottom: 5px;
  font-size: 11.5px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.preset-row {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 6px;
}
.preset-btn {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  color: var(--text-muted);
  cursor: pointer;
}
.preset-btn:hover { border-color: var(--gcp-blue); color: var(--gcp-blue); background: var(--tint-blue-bg); }

/* Tables, Code Blocks & Wave Grid */
.code-box {
  background: light-dark(#0F172A, #050811);
  color: #E2E8F0;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px 16px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
  font-size: 12px;
  line-height: 1.55;
  overflow: auto;
  max-height: 460px;
  white-space: pre;
}
.compliance-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.compliance-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 9px;
  background: var(--bg-app);
  border: 1px solid var(--border);
  font-size: 13px;
}
.wave-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 10px;
}
.wave-card {
  background: var(--bg-app);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 11px 13px;
}
.wave-card-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--gcp-blue);
  text-transform: uppercase;
  margin-bottom: 7px;
  letter-spacing: 0.04em;
}

/* Native Modal Dialogs (prevent-page-scroll-under-modal-dialog compliant) */
dialog {
  border: 1px solid var(--border-strong);
  border-radius: 16px;
  padding: 0;
  max-width: 720px;
  width: calc(100vw - 32px);
  box-shadow: var(--shadow-lg);
  background: var(--bg-card);
  color: var(--text-main);
}
dialog:modal {
  overscroll-behavior: contain;
}
dialog::backdrop {
  background-color: rgba(15, 23, 42, 0.52);
  backdrop-filter: blur(3px);
  overflow: hidden;
  overscroll-behavior: contain;
}
.dlg-head {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.dlg-head h1 {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
}
.dlg-close {
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  border-radius: 8px;
  width: 30px;
  height: 30px;
  font-size: 15px;
  cursor: pointer;
  color: var(--text-muted);
}
.dlg-close:hover { border-color: var(--gcp-blue); color: var(--text-main); }
.dlg-body {
  padding: 18px 20px;
  max-height: 72vh;
  overflow-y: auto;
}
.dlg-foot {
  padding: 12px 20px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
  background: var(--bg-app);
}

/* Connector Hub Tabs & Dropzone */
.conn-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 10px;
}
.conn-tab {
  padding: 7px 12px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--bg-app);
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}
.conn-tab.active {
  background: var(--tint-blue-bg);
  border-color: var(--gcp-blue);
  color: var(--gcp-blue);
}
.conn-panel { display: none; }
.conn-panel.active { display: block; }
.form-grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
@media (max-width: 640px) {
  .form-grid-2 { grid-template-columns: 1fr; }
}
.store-card-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 9px;
  margin-bottom: 14px;
}
@media (max-width: 640px) {
  .store-card-grid { grid-template-columns: 1fr; }
}
.store-card, .template-card {
  padding: 11px 13px;
  border: 1.5px solid var(--border);
  border-radius: 10px;
  cursor: pointer;
  background: var(--bg-app);
  transition: border-color 0.12s ease, background 0.12s ease;
}
.store-card:hover, .template-card:hover { border-color: var(--gcp-blue); }
.store-card.selected, .template-card.selected {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}
.store-card strong, .template-card strong {
  display: block;
  font-size: 12.5px;
  color: var(--text-main);
}
.store-card p, .template-card p {
  margin: 4px 0 0;
  font-size: 11.5px;
  color: var(--text-muted);
  line-height: 1.4;
}
.template-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 9px;
  margin-top: 8px;
}
.dropzone {
  border: 2px dashed var(--border-strong);
  border-radius: 12px;
  padding: 24px 18px;
  text-align: center;
  background: var(--bg-app);
  transition: border-color 0.15s ease, background 0.15s ease;
  cursor: pointer;
  margin-bottom: 14px;
}
.dropzone.dragover {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}
.dropzone-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-main);
}
.dropzone-sub {
  font-size: 12px;
  color: var(--text-dim);
  margin-top: 4px;
}

/* Global Window Drag-and-Drop Overlay */
.global-drop-overlay {
  position: fixed;
  inset: 0;
  z-index: 999;
  background: rgba(15, 23, 42, 0.72);
  backdrop-filter: blur(4px);
  display: none;
  align-items: center;
  justify-content: center;
}
.global-drop-overlay.visible { display: flex; }
.global-drop-box {
  background: var(--bg-card);
  border: 2.5px dashed var(--gcp-blue);
  border-radius: 20px;
  padding: 40px 56px;
  text-align: center;
  box-shadow: var(--shadow-lg);
}
.global-drop-box h2 { margin: 8px 0 6px; font-size: 20px; }
.global-drop-box p { margin: 0; font-size: 13.5px; color: var(--text-muted); }

/* Toast Region */
.toast-stack {
  position: fixed;
  bottom: 20px;
  right: 22px;
  z-index: 1200;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 440px;
}
.toast {
  padding: 11px 15px;
  border-radius: 11px;
  font-size: 13px;
  font-weight: 600;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-main);
  line-height: 1.4;
}
.toast.ok { border-color: var(--tint-green-bd); background: var(--tint-green-bg); color: var(--gcp-green); }
.toast.err { border-color: var(--tint-red-bd); background: var(--tint-red-bg); color: var(--gcp-red); }
.toast.warn { border-color: var(--tint-amber-bg); background: var(--tint-amber-bg); color: var(--gcp-amber); }
.toast.info { border-color: var(--tint-blue-bd); background: var(--tint-blue-bg); color: var(--gcp-blue); }

.empty-state {
  text-align: center;
  padding: 56px 24px;
  color: var(--text-muted);
}
.empty-state h2 { color: var(--text-main); margin-bottom: 8px; }
"""
