"""Modern Enterprise Light/Dark CSS stylesheet for Google Cloud Skill Viewer & Acyclic DAG Studio v3.

Implements `modern-web-guidance` best practices:
  - `dark-mode-toggle`: `:root { color-scheme: light dark }` mapped from `<meta name="color-scheme">`
    with `light-dark(...)` semantic tokens.
  - `prevent-page-scroll-under-modal-dialog`: `overscroll-behavior: contain` on `dialog:modal`
    and `overflow: hidden; overscroll-behavior: contain` on `dialog::backdrop`.
  - `slider`: Native `<input type="range">` styled with separate WebKit & Firefox pseudo-element blocks,
    `progress()` with `@supports not` `calc()` fallback, and WCAG 3:1 `:focus-visible` indicator.
  - `browser-ui-theming`: `accent-color`, `::selection`, `scrollbar-color`, `:is(:user-invalid, .user-invalid-fallback)`,
    `resize: vertical` on `<textarea>`, `::file-selector-button`.
"""

PORTAL_CSS = r"""
:root {
  color-scheme: light dark;
  accent-color: light-dark(#1A73E8, #60A5FA);

  /* Modern Semantic Light/Dark Surface Hierarchy */
  --bg-app: light-dark(#F4F7FB, #070B14);
  --bg-card: light-dark(#FFFFFF, #0F172A);
  --bg-elevated: light-dark(rgba(255, 255, 255, 0.88), rgba(15, 23, 42, 0.86));
  --bg-subtle: light-dark(#F1F5F9, #162033);
  --bg-hover: light-dark(#EEF4FF, #1B2942);
  --bg-canvas: light-dark(#F9FBFF, #0A101E);
  --grid-dot: light-dark(#CBD5E1, #1F2E46);

  /* Crisp Hairline Borders */
  --border: light-dark(#E2E8F0, #1E293B);
  --border-strong: light-dark(#CBD5E1, #334155);

  /* High-Contrast Typography (WCAG AA >= 4.5:1) */
  --text-main: light-dark(#0F172A, #F8FAFC);
  --text-muted: light-dark(#475569, #CBD5E1);
  --text-dim: light-dark(#64748B, #94A3B8);

  /* Brand & Semantic Accents */
  --gcp-blue: light-dark(#1A73E8, #60A5FA);
  --gcp-blue-solid: #1A73E8;
  --gcp-blue-dark: #1557B0;
  --gcp-green: light-dark(#137333, #34D399);
  --gcp-amber: light-dark(#B45309, #FBBF24);
  --gcp-red: light-dark(#C5221F, #F87171);
  --gcp-purple: light-dark(#7C3AED, #C084FC);
  --gcp-cyan: light-dark(#0369A1, #38BDF8);
  --gcp-indigo: light-dark(#4338CA, #818CF8);

  /* Translucent Tints */
  --tint-blue-bg: light-dark(#EFF6FF, rgba(59, 130, 246, 0.15));
  --tint-blue-bd: light-dark(#BFDBFE, rgba(96, 165, 250, 0.38));
  --tint-green-bg: light-dark(#E6F4EA, rgba(16, 185, 129, 0.14));
  --tint-green-bd: light-dark(#A8DAB5, rgba(52, 211, 153, 0.38));
  --tint-amber-bg: light-dark(#FEF7E0, rgba(245, 158, 11, 0.15));
  --tint-amber-bd: light-dark(#FDE68A, rgba(251, 191, 36, 0.38));
  --tint-red-bg: light-dark(#FCE8E6, rgba(239, 68, 68, 0.15));
  --tint-red-bd: light-dark(#F6AEA9, rgba(248, 113, 113, 0.42));
  --tint-purple-bg: light-dark(#F3E8FD, rgba(168, 85, 247, 0.15));
  --tint-purple-bd: light-dark(#D8B4FE, rgba(192, 132, 252, 0.38));
  --tint-cyan-bg: light-dark(#E0F2FE, rgba(14, 165, 233, 0.15));
  --tint-cyan-bd: light-dark(#7DD3FC, rgba(56, 189, 248, 0.38));
  --tint-indigo-bg: light-dark(#EEF2FF, rgba(99, 102, 241, 0.15));
  --tint-indigo-bd: light-dark(#C7D2FE, rgba(129, 140, 248, 0.38));

  --shadow-xs: light-dark(0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 2px rgba(0, 0, 0, 0.35));
  --shadow-sm: light-dark(0 2px 6px rgba(15, 23, 42, 0.05), 0 2px 8px rgba(0, 0, 0, 0.4));
  --shadow-md: light-dark(0 10px 28px rgba(15, 23, 42, 0.08), 0 12px 32px rgba(0, 0, 0, 0.5));
  --shadow-lg: light-dark(0 24px 56px rgba(15, 23, 42, 0.16), 0 28px 64px rgba(0, 0, 0, 0.68));

  scrollbar-color: light-dark(#94A3B8 #F1F5F9, #334155 #0B1221);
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
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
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

/* Theme toggle visibility (`dark-mode-toggle`) */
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

/* Frosted Enterprise Top Command Bar */
.topbar {
  height: 54px;
  flex-shrink: 0;
  background: var(--bg-elevated);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  gap: 12px;
  z-index: 30;
}
.topbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
.brand-mark {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: linear-gradient(135deg, var(--tint-blue-bg), var(--tint-indigo-bg));
  border: 1px solid var(--tint-blue-bd);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-xs);
}
.brand-titles {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.brand-titles h1 {
  margin: 0;
  font-size: 14px;
  font-weight: 700;
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-sub {
  font-size: 10.5px;
  color: var(--text-dim);
  display: flex;
  align-items: center;
  gap: 5px;
}
.topbar-divider {
  width: 1px;
  height: 22px;
  background: var(--border);
  flex-shrink: 0;
}
.source-status-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--bg-subtle);
  color: var(--text-main);
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.14s ease, background 0.14s ease, transform 0.1s ease;
  white-space: nowrap;
  max-width: 360px;
  overflow: hidden;
  text-overflow: ellipsis;
}
.source-status-btn:hover {
  border-color: var(--gcp-blue);
  background: var(--tint-blue-bg);
}
.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #10B981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
  flex-shrink: 0;
}
.topbar-right {
  display: flex;
  align-items: center;
  gap: 7px;
  flex-shrink: 0;
}
.iap-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--tint-green-bg);
  border: 1px solid var(--tint-green-bd);
  color: var(--gcp-green);
  font-size: 11px;
  font-weight: 600;
  max-width: 230px;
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

/* Sleek Sidebar with Rich Sub-Filters */
aside {
  width: 312px;
  flex-shrink: 0;
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  transition: width 0.18s ease;
}
body.studio-active aside {
  width: 256px;
}
.search-box {
  padding: 10px 12px 8px;
  border-bottom: 1px solid var(--border);
}
.search-box input {
  width: 100%;
  padding: 7px 11px;
  border: 1px solid var(--border-strong);
  border-radius: 9px;
  font-size: 12.5px;
  background: var(--bg-app);
  color: var(--text-main);
  outline: none;
  transition: border-color 0.14s ease, box-shadow 0.14s ease;
}
.search-box input:focus {
  border-color: var(--gcp-blue);
  box-shadow: 0 0 0 3px rgba(26, 115, 232, 0.15);
}
.source-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 7px 12px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-app);
}
.source-chip {
  font-size: 10.5px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 999px;
  border: 1px solid var(--border);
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

/* Sub-Filter Panel inside Sidebar */
.subfilter-bar {
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-card);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.subfilter-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}
.subfilter-select {
  width: 100%;
  padding: 5px 8px;
  border-radius: 7px;
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  color: var(--text-main);
  font-size: 11px;
  font-weight: 500;
  outline: none;
  cursor: pointer;
}
.subfilter-select:focus {
  border-color: var(--gcp-blue);
}
.trait-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
}
.trait-pill {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg-subtle);
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.12s ease;
}
.trait-pill:hover {
  border-color: var(--gcp-blue);
  color: var(--gcp-blue);
}
.trait-pill.active {
  background: var(--tint-indigo-bg);
  border-color: var(--gcp-indigo);
  color: var(--gcp-indigo);
}
.filter-count-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 10.5px;
  color: var(--text-dim);
  padding: 4px 12px 0;
}

.skill-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 10px 16px;
}
.skill-card {
  position: relative;
  padding: 10px 12px 10px 14px;
  border: 1px solid var(--border);
  border-radius: 10px;
  margin-bottom: 7px;
  cursor: pointer;
  background: var(--bg-card);
  transition: border-color 0.14s ease, background 0.14s ease, box-shadow 0.14s ease;
}
.skill-card:hover {
  border-color: var(--gcp-blue);
  box-shadow: var(--shadow-xs);
}
.skill-card.active {
  border-color: var(--gcp-blue);
  background: var(--bg-hover);
  box-shadow: var(--shadow-xs);
}
.skill-card.active::before {
  content: "";
  position: absolute;
  left: 0;
  top: 7px;
  bottom: 7px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--gcp-blue-solid);
}
.skill-card-title {
  font-weight: 600;
  font-size: 12px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
  color: var(--text-main);
  word-break: break-word;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.skill-card-desc {
  margin-top: 3px;
  font-size: 11px;
  color: var(--text-dim);
  line-height: 1.38;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.skill-card-meta {
  margin-top: 6px;
  font-size: 10px;
  color: var(--text-dim);
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}
.dirty-dot {
  font-size: 9.5px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--tint-amber-bg);
  color: var(--gcp-amber);
  border: 1px solid var(--tint-amber-bd);
  flex-shrink: 0;
}

/* Source Origin & Category Pills */
.src-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  letter-spacing: 0.01em;
  white-space: nowrap;
  max-width: 180px;
  overflow: hidden;
  text-overflow: ellipsis;
}
.src-pill.agent_registry { background: var(--tint-blue-bg); color: var(--gcp-blue); border: 1px solid var(--tint-blue-bd); }
.src-pill.skills_store { background: var(--tint-purple-bg); color: var(--gcp-purple); border: 1px solid var(--tint-purple-bd); }
.src-pill.local { background: var(--tint-green-bg); color: var(--gcp-green); border: 1px solid var(--tint-green-bd); }
.src-pill.upload { background: var(--tint-amber-bg); color: var(--gcp-amber); border: 1px solid var(--tint-amber-bd); }
.src-pill.github { background: var(--tint-cyan-bg); color: var(--gcp-cyan); border: 1px solid var(--tint-cyan-bd); }

.cat-pill {
  display: inline-flex;
  align-items: center;
  font-size: 9.5px;
  font-weight: 600;
  padding: 1px 6px;
  border-radius: 5px;
  background: var(--bg-subtle);
  color: var(--text-muted);
  border: 1px solid var(--border);
  white-space: nowrap;
}

/* Badges */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2.5px 8px;
  border-radius: 999px;
  font-size: 10.5px;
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
.badge.neutral { background: var(--bg-subtle); color: var(--text-muted); border: 1px solid var(--border); }

/* Modern Buttons */
.btn, button.btn-action, button.btn-secondary, button.btn-danger, button.btn-ghost, button.btn-cloud {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease, box-shadow 0.12s ease;
  white-space: nowrap;
}
button:disabled { opacity: 0.45; cursor: not-allowed; }
.btn-action {
  background: linear-gradient(180deg, #2563EB 0%, #1A73E8 100%);
  color: #FFFFFF;
  border: 1px solid #1A73E8;
  box-shadow: 0 1px 2px rgba(26, 115, 232, 0.28);
}
.btn-action:hover:not(:disabled) { background: linear-gradient(180deg, #1D4ED8 0%, #1557B0 100%); border-color: #1557B0; }
.btn-cloud {
  background: linear-gradient(180deg, #7C3AED 0%, #6D28D9 100%);
  color: #FFFFFF;
  border: 1px solid #6D28D9;
  box-shadow: 0 1px 2px rgba(109, 40, 217, 0.25);
}
.btn-cloud:hover:not(:disabled) { background: linear-gradient(180deg, #6D28D9 0%, #5B21B6 100%); border-color: #5B21B6; }
.btn-secondary {
  background: var(--bg-card);
  color: var(--text-main);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-xs);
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
.btn-sm { padding: 4.5px 9px; font-size: 11.5px; border-radius: 7px; }
.btn-xs { padding: 3px 7px; font-size: 10.5px; border-radius: 6px; }

/* Main Content Area */
main {
  flex: 1;
  overflow-y: auto;
  padding: 14px 20px 24px;
  min-width: 0;
}
.panel {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 13px;
  padding: 14px 18px;
  margin-bottom: 12px;
  box-shadow: var(--shadow-xs);
}
.header-panel {
  padding: 14px 18px 12px;
}
.header-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  flex-wrap: wrap;
}
.skill-heading {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.02em;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.skill-heading code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 16.5px;
}
.skill-heading .src-pill {
  max-width: 340px;
}
.skill-desc {
  margin: 5px 0 0;
  font-size: 12.5px;
  color: var(--text-muted);
  line-height: 1.48;
  max-width: 860px;
}
.header-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 9px;
}
.urn-chip {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 10.5px;
  padding: 2.5px 8px;
  border-radius: 6px;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  color: var(--text-muted);
  max-width: 360px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

/* Segmented Mode Switch */
.seg-switch {
  display: inline-flex;
  background: var(--bg-subtle);
  padding: 2.5px;
  border-radius: 9px;
  border: 1px solid var(--border);
}
.seg-switch button {
  padding: 4px 10px;
  border-radius: 6.5px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.12s ease;
}
.seg-switch button.active {
  background: var(--bg-card);
  color: var(--gcp-blue);
  box-shadow: var(--shadow-xs);
}

/* Sleek Compact Inline Metrics Bar (Replaces bulky tall KPI boxes) */
.metrics-strip {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0;
  margin-top: 11px;
  padding-top: 10px;
  border-top: 1px solid var(--border);
}
.metric-cell {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
  padding: 2px 14px 2px 0;
  margin-right: 14px;
  border-right: 1px solid var(--border);
}
.metric-cell:last-child {
  border-right: none;
  margin-right: 0;
  padding-right: 0;
}
.metric-lbl {
  font-size: 10.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-dim);
}
.metric-val {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-main);
}
.metric-val.ok { color: var(--gcp-green); }
.metric-val.bad { color: var(--gcp-red); }

/* Pill Tabs */
.tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 14px;
  padding-bottom: 0;
  flex-wrap: wrap;
}
.tab-btn {
  padding: 8px 13px;
  border: none;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
  transition: color 0.12s ease, border-color 0.12s ease;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.tab-btn:hover { color: var(--text-main); }
.tab-btn.active {
  color: var(--gcp-blue);
  border-bottom-color: var(--gcp-blue);
}
.tab-count {
  font-size: 10px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--bg-subtle);
  color: var(--text-dim);
}
.tab-btn.active .tab-count {
  background: var(--tint-blue-bg);
  color: var(--gcp-blue);
}

/* Flowchart & Graph Canvas + Floating Zoom HUD (10% - 200%) */
.canvas-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.legend-row {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  font-size: 11px;
  color: var(--text-muted);
}
.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.legend-swatch {
  width: 9px;
  height: 9px;
  border-radius: 3px;
}
.svg-stage-wrap {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 12px;
  align-items: start;
}
.svg-stage-wrap.no-side {
  grid-template-columns: 1fr;
}
.canvas-shell {
  position: relative;
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  background-color: var(--bg-canvas);
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 18px 18px;
}
.svg-canvas-box {
  overflow: auto;
  min-height: 440px;
  max-height: 68vh;
  padding: 54px 16px 28px;
  position: relative;
}
.svg-canvas-box svg {
  display: block;
  margin: 0 auto;
  transform-origin: top left;
}

/* Floating Top-Right Frosted Zoom HUD (10% - 200%, always visible above the fold) */
.zoom-hud {
  position: absolute;
  top: 10px;
  right: 12px;
  z-index: 12;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 999px;
  background: var(--bg-elevated);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-md);
}
.zoom-hud-pct {
  font-size: 11.5px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  min-width: 38px;
  text-align: center;
  color: var(--text-main);
}
.zoom-preset-btn {
  padding: 2.5px 6px;
  border-radius: 6px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--text-muted);
  font-size: 10.5px;
  font-weight: 600;
  cursor: pointer;
}
.zoom-preset-btn:hover {
  background: var(--bg-subtle);
  color: var(--text-main);
}
.zoom-preset-btn.active {
  background: var(--tint-blue-bg);
  color: var(--gcp-blue);
  border-color: var(--tint-blue-bd);
}

/* Brand-Consistent Native Range Slider (`modern-web-guidance` slider guide) */
input[type="range"].zoom-slider {
  --slider-track-size: 5px;
  --slider-thumb-size: 14px;
  --slider-track-radius: 999px;
  --slider-thumb-radius: 50%;
  --slider-track-color: light-dark(#CBD5E1, #334155);
  --slider-fill-color: light-dark(#1A73E8, #60A5FA);
  --slider-thumb-color: var(--slider-fill-color);
  --slider-direction: to right;
  --attr-min: 10;
  --attr-max: 200;
  --control-value: 100;
  --slider-progress: calc(progress(var(--control-value), var(--attr-min), var(--attr-max)) * 100%);

  appearance: none;
  inline-size: 96px;
  block-size: 24px;
  margin: 0;
  padding: 0;
  border: 0;
  background: transparent;
  cursor: pointer;
}
@supports not (opacity: progress(1, 0, 100)) {
  input[type="range"].zoom-slider {
    --slider-progress: calc((var(--control-value) - var(--attr-min)) / (var(--attr-max) - var(--attr-min)) * 100%);
  }
}
input[type="range"].zoom-slider::-webkit-slider-runnable-track {
  block-size: var(--slider-track-size);
  border: 0;
  border-radius: var(--slider-track-radius);
  background: linear-gradient(
    var(--slider-direction),
    var(--slider-fill-color) var(--slider-progress),
    var(--slider-track-color) var(--slider-progress)
  );
}
input[type="range"].zoom-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  inline-size: var(--slider-thumb-size);
  block-size: var(--slider-thumb-size);
  margin-block-start: calc((var(--slider-track-size) - var(--slider-thumb-size)) / 2);
  border: 2px solid var(--bg-card);
  border-radius: var(--slider-thumb-radius);
  background: var(--slider-thumb-color);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.25);
}
input[type="range"].zoom-slider::-moz-range-track {
  block-size: var(--slider-track-size);
  border: 0;
  border-radius: var(--slider-track-radius);
  background: var(--slider-track-color);
}
input[type="range"].zoom-slider::-moz-range-progress {
  block-size: var(--slider-track-size);
  border-radius: var(--slider-track-radius);
  background: var(--slider-fill-color);
}
input[type="range"].zoom-slider::-moz-range-thumb {
  inline-size: var(--slider-thumb-size);
  block-size: var(--slider-thumb-size);
  border: 2px solid var(--bg-card);
  border-radius: var(--slider-thumb-radius);
  background: var(--slider-thumb-color);
}
input[type="range"].zoom-slider:focus-visible {
  outline: 2px solid var(--slider-fill-color);
  outline-offset: 3px;
  border-radius: 6px;
}

/* SVG Node & Edge Interactive States */
.flow-node { cursor: pointer; }
.flow-node rect.node-card { transition: stroke-width 0.12s ease, filter 0.12s ease; }
.flow-node:hover rect.node-card { filter: drop-shadow(0 4px 10px rgba(26, 115, 232, 0.22)); }
.flow-node.selected rect.node-card {
  stroke: #1A73E8 !important;
  stroke-width: 2.6px !important;
  filter: drop-shadow(0 0 0 3px rgba(26, 115, 232, 0.25));
}
.flow-node.sim-active rect.node-card {
  stroke: #0284C7 !important;
  stroke-width: 3px !important;
  filter: drop-shadow(0 0 10px rgba(2, 132, 199, 0.45));
}
.flow-node.sim-done rect.node-card { stroke: #10B981 !important; stroke-width: 2.4px !important; }
.flow-node.sim-blocked rect.node-card { stroke: #EF4444 !important; stroke-width: 3px !important; }
.flow-node.cycle-err rect.node-card { stroke: #EF4444 !important; stroke-width: 3px !important; stroke-dasharray: 5 3; }
.phase-band {
  fill: light-dark(rgba(226, 232, 240, 0.3), rgba(30, 41, 59, 0.42));
  stroke: var(--border);
  stroke-dasharray: 4 4;
}

/* Complex Dependency Graph Interactive Focus */
.dep-node { cursor: pointer; transition: opacity 0.16s ease; }
.dep-edge { transition: opacity 0.16s ease, stroke-width 0.16s ease; }
.dep-svg.has-focus .dep-node:not(.focus-hit) { opacity: 0.2; }
.dep-svg.has-focus .dep-edge:not(.focus-hit) { opacity: 0.08; }
.dep-svg.has-focus .dep-edge.focus-hit { stroke-width: 2.6px; }
.dep-node.focus-center rect.dep-card {
  stroke: #1A73E8 !important;
  stroke-width: 2.6px !important;
  filter: drop-shadow(0 4px 12px rgba(26, 115, 232, 0.28));
}
.dep-cluster-box {
  fill: light-dark(rgba(241, 245, 249, 0.65), rgba(15, 23, 42, 0.55));
  stroke: var(--border);
  stroke-dasharray: 5 4;
}

/* Mermaid Compiler Split View */
.mermaid-split {
  display: grid;
  grid-template-columns: 1.18fr 0.82fr;
  gap: 14px;
  align-items: start;
}
@media (max-width: 1120px) {
  .mermaid-split { grid-template-columns: 1fr; }
}
.mermaid-error-box {
  background: var(--tint-red-bg);
  border: 1px solid var(--tint-red-bd);
  color: var(--gcp-red);
  border-radius: 9px;
  padding: 9px 12px;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 10px;
}

/* Inspector Card */
.inspector-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 13px 15px;
  position: sticky;
  top: 0;
}
.inspector-card h3 {
  margin: 0 0 7px;
  font-size: 13px;
  font-weight: 700;
}

/* Simulation Banner */
.sim-banner {
  background: var(--tint-cyan-bg);
  border: 1px solid var(--tint-cyan-bd);
  border-radius: 11px;
  padding: 10px 14px;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.sim-banner.hitl-pause { background: var(--tint-amber-bg); border-color: var(--tint-amber-bd); }
.sim-banner.complete { background: var(--tint-green-bg); border-color: var(--tint-green-bd); }
.sim-banner.rejected { background: var(--tint-red-bg); border-color: var(--tint-red-bd); }
.sim-banner-text { font-size: 12.5px; line-height: 1.45; flex: 1; min-width: 220px; }
.sim-actions { display: flex; gap: 7px; flex-wrap: wrap; }

/* Studio 3-Pane Editor */
.studio-layout {
  display: grid;
  grid-template-columns: 236px 1fr 308px;
  gap: 12px;
  align-items: start;
}
@media (max-width: 1240px) {
  .studio-layout { grid-template-columns: 214px 1fr; }
}
.studio-pane {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 12px 13px;
  max-height: 75vh;
  overflow-y: auto;
}
.studio-pane h3 {
  margin: 0 0 9px;
  font-size: 11.5px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-dim);
}
.palette-grid { display: grid; grid-template-columns: 1fr; gap: 5px; }
.palette-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  text-align: left;
  padding: 6.5px 9px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-app);
  color: var(--text-main);
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.12s ease, background 0.12s ease;
}
.palette-btn:hover { border-color: var(--gcp-blue); background: var(--tint-blue-bg); }

/* Forms & Validation (modern-web-guidance) */
.field { margin-bottom: 11px; }
.field label {
  display: block;
  font-size: 11.5px;
  font-weight: 600;
  margin-bottom: 4px;
  color: var(--text-main);
}
.field .hint {
  display: block;
  font-size: 10.5px;
  color: var(--text-dim);
  margin-bottom: 4px;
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
  font-size: 12px;
  font-family: inherit;
  outline: none;
}
.field textarea { resize: vertical; min-height: 72px; }
.field input:focus,
.field select:focus,
.field textarea:focus {
  border-color: var(--gcp-blue);
  box-shadow: 0 0 0 3px rgba(26, 115, 232, 0.15);
}
.field input:not(input[type="range"]):is(:user-invalid, .user-invalid-fallback),
.field textarea:is(:user-invalid, .user-invalid-fallback) {
  border-color: var(--gcp-red);
  background: var(--tint-red-bg);
}
.error-msg {
  display: none;
  margin-top: 4px;
  font-size: 11px;
  color: var(--gcp-red);
  font-weight: 600;
}
.field:has(:is(:user-invalid, .user-invalid-fallback)) .error-msg { display: block; }
input[type="file"]::file-selector-button {
  padding: 6px 12px;
  border-radius: 7px;
  border: 1px solid var(--border-strong);
  background: var(--bg-card);
  color: var(--text-main);
  font-weight: 600;
  font-size: 11.5px;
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
  padding: 5.5px 8px;
  border-radius: 7px;
  background: var(--bg-app);
  border: 1px solid var(--border);
  margin-bottom: 5px;
  font-size: 11px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.preset-row { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
.preset-btn {
  font-size: 11px;
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  color: var(--text-muted);
  cursor: pointer;
}
.preset-btn:hover { border-color: var(--gcp-blue); color: var(--gcp-blue); background: var(--tint-blue-bg); }

/* Tables, Code Blocks & Wave Grid */
.code-box {
  background: light-dark(#0F172A, #040710);
  color: #E2E8F0;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 13px 15px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
  font-size: 11.5px;
  line-height: 1.55;
  overflow: auto;
  max-height: 500px;
  white-space: pre;
}
.compliance-list { display: flex; flex-direction: column; gap: 7px; }
.compliance-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 9px;
  background: var(--bg-app);
  border: 1px solid var(--border);
  font-size: 12.5px;
}
.wave-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 9px;
}
.wave-card {
  background: var(--bg-app);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 12px;
}
.wave-card-title {
  font-size: 10.5px;
  font-weight: 700;
  color: var(--gcp-blue);
  text-transform: uppercase;
  margin-bottom: 6px;
  letter-spacing: 0.04em;
}

/* Native Modal Dialogs (`prevent-page-scroll-under-modal-dialog` compliant) */
dialog {
  border: 1px solid var(--border-strong);
  border-radius: 16px;
  padding: 0;
  max-width: 760px;
  width: calc(100vw - 32px);
  box-shadow: var(--shadow-lg);
  background: var(--bg-card);
  color: var(--text-main);
}
dialog:modal { overscroll-behavior: contain; }
dialog::backdrop {
  background-color: rgba(15, 23, 42, 0.56);
  backdrop-filter: blur(4px);
  overflow: hidden;
  overscroll-behavior: contain;
}
.dlg-head {
  padding: 14px 18px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.dlg-head h1 { margin: 0; font-size: 16px; font-weight: 700; letter-spacing: -0.01em; }
.dlg-close {
  border: 1px solid var(--border-strong);
  background: var(--bg-app);
  border-radius: 8px;
  width: 28px;
  height: 28px;
  font-size: 14px;
  cursor: pointer;
  color: var(--text-muted);
}
.dlg-close:hover { border-color: var(--gcp-blue); color: var(--text-main); }
.dlg-body { padding: 16px 18px; max-height: 76vh; overflow-y: auto; }
.dlg-foot {
  padding: 11px 18px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
  background: var(--bg-app);
}

/* Discovery Banner inside Modals */
.discover-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  padding: 9px 12px;
  border-radius: 10px;
  background: var(--tint-blue-bg);
  border: 1px solid var(--tint-blue-bd);
  margin-bottom: 14px;
  font-size: 11.5px;
}
.discover-counts {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}

/* Connector Hub Tabs & Store Cards */
.conn-tabs {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 9px;
}
.conn-tab {
  padding: 6.5px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-app);
  color: var(--text-muted);
  font-size: 12px;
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
.form-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.form-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
@media (max-width: 640px) {
  .form-grid-2, .form-grid-3 { grid-template-columns: 1fr; }
}
.store-card-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 13px;
}
@media (max-width: 640px) {
  .store-card-grid { grid-template-columns: 1fr; }
}
.store-card, .template-card {
  padding: 10px 12px;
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
.store-card strong, .template-card strong { display: block; font-size: 12px; color: var(--text-main); }
.store-card p, .template-card p { margin: 3px 0 0; font-size: 11px; color: var(--text-muted); line-height: 1.38; }
.template-grid { display: grid; grid-template-columns: 1fr; gap: 8px; margin-top: 7px; }
.dropzone {
  border: 2px dashed var(--border-strong);
  border-radius: 12px;
  padding: 22px 16px;
  text-align: center;
  background: var(--bg-app);
  transition: border-color 0.15s ease, background 0.15s ease;
  cursor: pointer;
  margin-bottom: 12px;
}
.dropzone.dragover { border-color: var(--gcp-blue); background: var(--tint-blue-bg); }
.dropzone-title { font-size: 13.5px; font-weight: 700; color: var(--text-main); }
.dropzone-sub { font-size: 11.5px; color: var(--text-dim); margin-top: 4px; }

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
  padding: 36px 52px;
  text-align: center;
  box-shadow: var(--shadow-lg);
}
.global-drop-box h2 { margin: 8px 0 6px; font-size: 19px; }
.global-drop-box p { margin: 0; font-size: 13px; color: var(--text-muted); }

/* Toast Region */
.toast-stack {
  position: fixed;
  bottom: 18px;
  right: 20px;
  z-index: 1200;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 440px;
}
.toast {
  padding: 10px 14px;
  border-radius: 10px;
  font-size: 12.5px;
  font-weight: 600;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-main);
  line-height: 1.4;
}
.toast.ok { border-color: var(--tint-green-bd); background: var(--tint-green-bg); color: var(--gcp-green); }
.toast.err { border-color: var(--tint-red-bd); background: var(--tint-red-bg); color: var(--gcp-red); }
.toast.warn { border-color: var(--tint-amber-bd); background: var(--tint-amber-bg); color: var(--gcp-amber); }
.toast.info { border-color: var(--tint-blue-bd); background: var(--tint-blue-bg); color: var(--gcp-blue); }

.empty-state { text-align: center; padding: 52px 24px; color: var(--text-muted); }
.empty-state h2 { color: var(--text-main); margin-bottom: 8px; }
"""
