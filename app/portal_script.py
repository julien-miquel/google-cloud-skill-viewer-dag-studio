"""Zero-CDN client-side JavaScript engine for Google Cloud Skill Viewer & Acyclic DAG Studio.

Includes:
  - Light/Dark 2-state theme controller (`dark-mode-toggle` compliant + cross-tab sync)
  - Kahn's topological sort + 3-color DFS Cycle Guard (`validateDagAcyclicJS`)
  - Lossless English `SKILL.md` serializer & Mermaid generator
  - Pure-JS CRC32 + PKZIP bundle builder (`buildZipBlob`)
  - Interactive Light/Dark-aware inline SVG Acyclic DAG renderer & Dependency Graph
  - Wave-by-Wave Dry-Run Simulator (parallel waves + IF/ELSE + Human Validation Gate)
  - Multi-Source Connector Hub (Agent Registry, Skills Store, Local/Folder, Upload/DnD, GitHub URL)
"""

PORTAL_JS = r"""
  (() => {
    const INITIAL_CATALOG = __CATALOG_JSON__;
    const INITIAL_CAPS = __CAPABILITIES_JSON__;

    let CATALOG = INITIAL_CATALOG.map(s => JSON.parse(JSON.stringify(s)));
    let CAPS = Object.assign({
      writable: false,
      source: 'local',
      defaults: { project: 'sobi-1', location: 'global', engine_id: 'global-gemini-enterprise', skills_dir: '' },
      iap_user: '',
    }, INITIAL_CAPS || {});

    const STATE = {
      activeId: CATALOG.length ? CATALOG[0].id : null,
      activeTab: 'flow', // 'flow' | 'studio' | 'audit' | 'deps' | 'code'
      selectedNodeId: null,
      sourceFilter: 'all',
      searchQuery: '',
      zoom: 1,
      dirtyIds: new Set(),
      undoStacks: {},
      redoStacks: {},
      customPos: {}, // { [skillId]: { [nodeId]: {x, y} } }
      sim: null, // { running, waveIdx, doneIds, activeIds, skippedIds, pausedKind, pausedNodeId, blocked, log }
      newTemplateKey: 'parallel_dag',
      storeCatalogKey: 'gemini_enterprise',
      activeConnTab: 'agent_registry',
      pendingDeleteId: null,
    };

    const NODE_TYPES = {
      trigger:   { label: 'Trigger',          accent: '#1A73E8', tint: 'var(--tint-blue-bg)',   badge: 'TRIGGER' },
      step:      { label: 'LLM Step',         accent: '#64748B', tint: 'var(--bg-subtle)',      badge: 'STEP' },
      tool:      { label: 'MCP Tool / Script',accent: '#137333', tint: 'var(--tint-green-bg)',  badge: 'TOOL' },
      parallel:  { label: 'Parallel Fan-Out', accent: '#0284C7', tint: 'var(--tint-cyan-bg)',   badge: 'FAN-OUT' },
      merge:     { label: 'Fan-In Merge',     accent: '#4F46E5', tint: 'var(--tint-indigo-bg)', badge: 'FAN-IN' },
      branch:    { label: 'IF Condition',     accent: '#D97706', tint: 'var(--tint-amber-bg)',  badge: 'BRANCH' },
      subskill:  { label: 'Sub-Skill',        accent: '#7C3AED', tint: 'var(--tint-purple-bg)', badge: 'SUB-SKILL' },
      hitl:      { label: 'Human Gate',       accent: '#E37400', tint: 'var(--tint-amber-bg)',  badge: 'HUMAN GATE' },
      guardrail: { label: 'Guardrail',        accent: '#475569', tint: 'var(--bg-subtle)',      badge: 'GUARDRAIL' },
      stop:      { label: 'Stop / Output',    accent: '#D93025', tint: 'var(--tint-red-bg)',    badge: 'OUTPUT' },
    };

    const TEMPLATES = [
      {
        key: 'parallel_dag',
        title: 'Parallel Fan-Out / Fan-In Acyclic DAG + Human Gate',
        desc: 'Launches 3 concurrent streams (BigQuery, Sub-Skill, Script), merges with Fan-In ALL, routes via IF/ELSE, and pauses for CFO Human Approval.',
        build: (slug, desc) => ({
          trigger_type: 'schedule',
          trigger_schedule: '0 7 * * 1-5',
          input_variables: ['closing_period (string, required)', 'entity_scope (string, optional, default=GLOBAL)'],
          nodes: [
            { id: 'TRIG', kind: 'trigger', phase: 'Trigger', label: '/' + slug, detail: desc, tools: [], subskills: [] },
            { id: 'SPLIT1', kind: 'parallel', phase: '1. Parallel Verification (Fan-Out)', label: 'Launch 3 concurrent verification streams', detail: 'Execute BigQuery, FX sub-skill, and threshold audit concurrently.', tools: [], subskills: [] },
            { id: 'BQ1', kind: 'tool', phase: '1. Parallel Verification (Fan-Out)', label: 'Query BigQuery ledger variance', detail: 'Call `bigquery_execute_sql_readonly` on `finance_mart.vw_monthly_ebit_flash`.', tools: ['bigquery_execute_sql_readonly'], subskills: [], output_var: 'ledger_df' },
            { id: 'FX1', kind: 'subskill', phase: '1. Parallel Verification (Fan-Out)', label: 'Normalize FX via @fx-reconciliation', detail: 'Delegate multi-currency closing rate check to `@fx-reconciliation`.', tools: [], subskills: ['fx-reconciliation'], output_var: 'fx_df' },
            { id: 'AUD1', kind: 'tool', phase: '1. Parallel Verification (Fan-Out)', label: 'Run deterministic policy audit script', detail: 'Execute `python3 scripts/check_thresholds.py` against local thresholds.', tools: ['python3 scripts/check_thresholds.py'], subskills: [], output_var: 'policy_flags' },
            { id: 'JOIN1', kind: 'merge', phase: '2. Convergence & Routing (Fan-In)', label: 'Consolidate all 3 verification streams', detail: 'Merge `ledger_df`, `fx_df`, and `policy_flags` when all branches complete.', tools: [], subskills: [], join_policy: 'all', output_var: 'consolidated_brief' },
            { id: 'COND1', kind: 'branch', phase: '2. Convergence & Routing (Fan-In)', label: 'IF variance > 5.0% OR stale FX > 24 h ?', detail: 'variance > 5.0% OR stale FX > 24 h', tools: [], subskills: [] },
            { id: 'HITL1', kind: 'hitl', phase: '3. Governed Execution', label: 'Request explicit Human-in-the-Loop approval', detail: 'Pause and present exact variance figures to the CFO for explicit sign-off.', tools: [], subskills: [], branch: 'YES' },
            { id: 'DRAFT1', kind: 'tool', phase: '3. Governed Execution', label: 'Draft routine summary via Gmail', detail: 'Call `gmail_create_draft` to prepare the automated within-tolerance summary.', tools: ['gmail_create_draft'], subskills: [], branch: 'ELSE' },
            { id: 'END1', kind: 'stop', phase: '3. Governed Execution', label: 'Publish Connected Sheet & archive close', detail: 'Call `create_connected_sheet` and finalize the auditable close package.', tools: ['create_connected_sheet'], subskills: [] },
          ],
          edges: [
            { from: 'TRIG', to: 'SPLIT1', label: '' },
            { from: 'SPLIT1', to: 'BQ1', label: '' },
            { from: 'SPLIT1', to: 'FX1', label: '' },
            { from: 'SPLIT1', to: 'AUD1', label: '' },
            { from: 'BQ1', to: 'JOIN1', label: '' },
            { from: 'FX1', to: 'JOIN1', label: '' },
            { from: 'AUD1', to: 'JOIN1', label: '' },
            { from: 'JOIN1', to: 'COND1', label: '' },
            { from: 'COND1', to: 'HITL1', label: 'YES' },
            { from: 'COND1', to: 'DRAFT1', label: 'ELSE' },
            { from: 'HITL1', to: 'END1', label: '' },
            { from: 'DRAFT1', to: 'END1', label: '' },
          ],
        }),
      },
      {
        key: 'workspace_triage',
        title: 'Workspace Triage + Conditional Escalation',
        desc: 'Scans Gmail & Drive evidence, evaluates risk severity, applies a compliance guardrail, and pauses for human confirmation.',
        build: (slug, desc) => ({
          trigger_type: 'manual',
          input_variables: ['customer_account (string, required)'],
          nodes: [
            { id: 'TRIG', kind: 'trigger', phase: 'Trigger', label: '/' + slug, detail: desc, tools: [], subskills: [] },
            { id: 'S1', kind: 'tool', phase: '1. Context Gathering', label: 'Search Drive & Gmail context', detail: 'Call `drive_search_files` and `gmail_search_messages` for `{{customer_account}}`.', tools: ['drive_search_files', 'gmail_search_messages'], subskills: [], output_var: 'context_pack' },
            { id: 'COND1', kind: 'branch', phase: '2. Risk Assessment', label: 'IF SLA breach risk detected ?', detail: 'SLA breach risk detected', tools: [], subskills: [] },
            { id: 'HITL1', kind: 'hitl', phase: '3. Action', label: 'Confirm executive escalation with owner', detail: 'Pause for explicit human confirmation before sending escalation.', tools: [], subskills: [], branch: 'YES' },
            { id: 'G1', kind: 'guardrail', phase: '3. Action', label: 'Never leak confidential contract pricing externally', detail: 'Never expose confidential contract terms outside approved workspace domains.', tools: [], subskills: [] },
            { id: 'S2', kind: 'tool', phase: '3. Action', label: 'Draft response in Gmail', detail: 'Call `gmail_create_draft` with grounded citations.', tools: ['gmail_create_draft'], subskills: [], branch: 'ELSE' },
          ],
          edges: [
            { from: 'TRIG', to: 'S1', label: '' },
            { from: 'S1', to: 'COND1', label: '' },
            { from: 'COND1', to: 'HITL1', label: 'YES' },
            { from: 'HITL1', to: 'G1', label: '' },
            { from: 'COND1', to: 'S2', label: 'ELSE' },
          ],
        }),
      },
      {
        key: 'blank_dag',
        title: 'Blank Acyclic DAG Starter',
        desc: 'Minimal Trigger → Step skeleton ready for custom visual DAG authoring.',
        build: (slug, desc) => ({
          trigger_type: 'manual',
          input_variables: [],
          nodes: [
            { id: 'TRIG', kind: 'trigger', phase: 'Trigger', label: '/' + slug, detail: desc, tools: [], subskills: [] },
            { id: 'S1', kind: 'step', phase: '1. Execution', label: 'Define your first workflow step', detail: 'Edit this node in the inspector or add Parallel / Tool / Human Gate blocks.', tools: [], subskills: [] },
          ],
          edges: [{ from: 'TRIG', to: 'S1', label: '' }],
        }),
      },
    ];

    /* ========= Theme Toggle (`dark-mode-toggle` modern-web-guidance compliant) ========= */
    function initThemeToggle() {
      const meta = document.querySelector('meta[name="color-scheme"]');
      const btn = document.getElementById('btn-theme-toggle');
      if (!meta || !btn) return;

      const getSystem = () => (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
      const getStored = () => {
        try {
          const v = localStorage.getItem('color-scheme');
          return v === 'light' || v === 'dark' ? v : null;
        } catch (_) {
          return null;
        }
      };
      const applyScheme = (stored) => {
        meta.content = stored || 'light dark';
      };

      btn.addEventListener('click', () => {
        const system = getSystem();
        const currentRendered = getStored() || system;
        const target = currentRendered === 'dark' ? 'light' : 'dark';
        let nextStored = null;
        if (target !== system) {
          nextStored = target;
          try { localStorage.setItem('color-scheme', target); } catch (_) {}
        } else {
          try { localStorage.removeItem('color-scheme'); } catch (_) {}
        }
        applyScheme(nextStored);
        showToast('info', nextStored ? `Theme switched to ${nextStored} mode` : 'Theme reverted to system preference');
      });

      window.addEventListener('storage', (ev) => {
        if (ev.key === 'color-scheme') {
          const v = ev.newValue === 'light' || ev.newValue === 'dark' ? ev.newValue : null;
          applyScheme(v);
        }
      });
    }

    /* ========= Utilities ========= */
    function esc(str) {
      return String(str == null ? '' : str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function safeSetHTML(el, markup) {
      if (!el) return;
      el.innerHTML = markup;
    }

    function overallStatus(checks) {
      const arr = Array.isArray(checks) ? checks : [];
      if (arr.some(c => c.status === 'FAIL')) return 'FAIL';
      if (arr.some(c => c.status === 'WARN')) return 'WARN';
      return 'PASS';
    }

    function getActiveSkill() {
      return CATALOG.find(s => s.id === STATE.activeId) || null;
    }

    function sourceMetaBadge(s) {
      const t = s.source_type || 'local';
      const lbl = s.source_label || (
        t === 'agent_registry' ? 'Agent Registry' :
        t === 'skills_store' ? 'Skills Store' :
        t === 'upload' ? 'Uploaded' :
        t === 'github' ? 'GitHub' : 'Local'
      );
      return `<span class="src-pill ${esc(t)}">${esc(lbl)}</span>`;
    }

    /* ========= Acyclic DAG Engine (Kahn + 3-Color DFS) ========= */
    function validateDagAcyclicJS(nodes, edges) {
      const nodeIds = [];
      const nodeSet = new Set();
      (nodes || []).forEach(n => {
        const id = String(n.id || '').trim();
        if (id && !nodeSet.has(id)) { nodeIds.push(id); nodeSet.add(id); }
      });

      const adj = {};
      const inDeg = {};
      const outDeg = {};
      nodeIds.forEach(id => { adj[id] = []; inDeg[id] = 0; outDeg[id] = 0; });

      const dangling = [];
      const seen = new Set();
      const cycles = [];

      (edges || []).forEach(e => {
        const src = String(e.from || '').trim();
        const dst = String(e.to || '').trim();
        const lbl = String(e.label || '').trim();
        if (!nodeSet.has(src) || !nodeSet.has(dst)) {
          dangling.push({ from: src, to: dst, label: lbl });
          return;
        }
        const k = `${src}|${dst}|${lbl}`;
        if (seen.has(k)) return;
        seen.add(k);
        if (src === dst) cycles.push([src, dst]);
        if (!adj[src].includes(dst)) {
          adj[src].push(dst);
          inDeg[dst] += 1;
          outDeg[src] += 1;
        }
      });

      const workIn = Object.assign({}, inDeg);
      const q = nodeIds.filter(id => workIn[id] === 0);
      const topo = [];
      const level = {};
      nodeIds.forEach(id => { level[id] = 0; });

      while (q.length) {
        const u = q.shift();
        topo.push(u);
        adj[u].forEach(v => {
          if (level[u] + 1 > level[v]) level[v] = level[u] + 1;
          workIn[v] -= 1;
          if (workIn[v] === 0) q.push(v);
        });
      }

      const isAcyclic = topo.length === nodeIds.length && cycles.length === 0;
      if (!isAcyclic && cycles.length === 0) {
        const color = {};
        nodeIds.forEach(id => { color[id] = 0; });
        const stack = [];
        const pos = {};
        const sigs = new Set();
        const dfs = (u) => {
          color[u] = 1;
          pos[u] = stack.length;
          stack.push(u);
          adj[u].forEach(v => {
            if (color[v] === 1) {
              const path = stack.slice(pos[v]).concat([v]);
              const core = path.slice(0, -1);
              let minIdx = 0;
              for (let i = 1; i < core.length; i++) if (core[i] < core[minIdx]) minIdx = i;
              const sig = core.slice(minIdx).concat(core.slice(0, minIdx)).join('->');
              if (!sigs.has(sig) && cycles.length < 6) { sigs.add(sig); cycles.push(path); }
            } else if (color[v] === 0) {
              dfs(v);
            }
          });
          stack.pop();
          delete pos[u];
          color[u] = 2;
        };
        nodeIds.forEach(id => { if (color[id] === 0 && workIn[id] > 0) dfs(id); });
        if (!cycles.length) nodeIds.forEach(id => { if (color[id] === 0) dfs(id); });
      }

      const waveMap = {};
      (isAcyclic ? topo : nodeIds).forEach(id => {
        const w = level[id] || 0;
        if (!waveMap[w]) waveMap[w] = [];
        waveMap[w].push(id);
      });
      const waves = Object.keys(waveMap).map(Number).sort((a, b) => a - b).map(k => waveMap[k]);
      const roots = nodeIds.filter(id => inDeg[id] === 0);
      const sinks = nodeIds.filter(id => outDeg[id] === 0);

      const trigIds = (nodes || []).filter(n => n.kind === 'trigger' && nodeSet.has(n.id)).map(n => n.id);
      const starts = trigIds.length ? trigIds : roots.slice(0, 1);
      const reach = new Set();
      const bfs = starts.slice();
      while (bfs.length) {
        const cur = bfs.shift();
        if (reach.has(cur)) continue;
        reach.add(cur);
        (adj[cur] || []).forEach(nxt => { if (!reach.has(nxt)) bfs.push(nxt); });
      }
      const orphans = nodeIds.filter(id => !reach.has(id) && !starts.includes(id));

      return {
        is_acyclic: isAcyclic,
        cycles,
        topo_order: topo,
        waves,
        node_wave: level,
        orphans,
        dangling_edges: dangling,
        fan_out_nodes: nodeIds.filter(id => outDeg[id] >= 2),
        fan_in_nodes: nodeIds.filter(id => inDeg[id] >= 2),
        roots,
        sinks,
        max_depth: waves.length,
        max_parallelism: waves.reduce((m, w) => Math.max(m, w.length), 0),
        edge_count: seen.size,
      };
    }

    function renderMermaidClient(nodes, edges) {
      const icons = {
        trigger: '⚡', tool: '🔧', subskill: '🧩', branch: '🔀',
        parallel: '⚡', merge: '🔗', hitl: '👤', guardrail: '🛡️', stop: '🛑', step: '•',
      };
      const lines = ['flowchart TD'];
      (nodes || []).forEach(n => {
        const id = n.id || 'N';
        const k = n.kind || 'step';
        const lbl = String(n.label || id).replace(/[`*"\[\]{}|]/g, '').replace(/</g, '#lt;').slice(0, 64);
        const ic = icons[k] || '•';
        if (k === 'trigger') lines.push(`    ${id}(["${ic} ${lbl}"]):::trigger`);
        else if (k === 'branch') lines.push(`    ${id}{"${ic} ${lbl}"}:::branch`);
        else if (k === 'parallel') lines.push(`    ${id}{{"${ic} ${lbl}"}}:::parallel`);
        else if (k === 'merge') lines.push(`    ${id}(("${ic} ${lbl}")):::merge`);
        else if (k === 'subskill') lines.push(`    ${id}[["${ic} ${lbl}"]]:::subskill`);
        else if (['hitl', 'stop', 'tool', 'guardrail'].includes(k)) lines.push(`    ${id}["${ic} ${lbl}"]:::${k}`);
        else lines.push(`    ${id}["${lbl}"]`);
      });
      (edges || []).forEach(e => {
        if (!e.from || !e.to) return;
        if (e.label) lines.push(`    ${e.from} -->|"${e.label}"| ${e.to}`);
        else lines.push(`    ${e.from} --> ${e.to}`);
      });
      lines.push(
        '    classDef trigger fill:#1a73e8,stroke:#1557b0,color:#ffffff,stroke-width:2px;',
        '    classDef tool fill:#e6f4ea,stroke:#1e8e3e,color:#0d652d,stroke-width:2px;',
        '    classDef subskill fill:#f3e8fd,stroke:#9334e6,color:#681da8,stroke-width:2px;',
        '    classDef branch fill:#fef7e0,stroke:#f9ab00,color:#b06000,stroke-width:2px;',
        '    classDef parallel fill:#e0f2fe,stroke:#0284c7,color:#075985,stroke-width:2px;',
        '    classDef merge fill:#eef2ff,stroke:#4f46e5,color:#3730a3,stroke-width:2px;',
        '    classDef hitl fill:#fef7e0,stroke:#e37400,color:#b06000,stroke-width:2px;',
        '    classDef guardrail fill:#f1f5f9,stroke:#475569,color:#1e293b,stroke-dasharray: 4 2;',
        '    classDef stop fill:#fce8e6,stroke:#d93025,color:#a50e0e,stroke-width:2px;'
      );
      return lines.join('\n');
    }

    function yamlQuoteJS(v) {
      return '"' + String(v || '').replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\r?\n/g, ' ').trim() + '"';
    }

    function serializeSkillToMarkdownJS(s) {
      const nodes = s.workflow.nodes || [];
      const edges = s.workflow.edges || [];
      const dag = validateDagAcyclicJS(nodes, edges);
      if (!dag.is_acyclic) {
        const cyc = dag.cycles.length ? dag.cycles[0].join(' → ') : 'cycle';
        throw new Error(`Cycle detected (${cyc}). Resolve cycle before serializing.`);
      }
      const slug = String(s.name || s.id || 'new-dag-skill').trim().toLowerCase();
      const allowed = [];
      (s.allowed_tools || []).forEach(t => { if (t && !allowed.includes(t)) allowed.push(t); });
      nodes.forEach(n => (n.tools || []).forEach(t => { if (t && !t.includes(' ') && !allowed.includes(t)) allowed.push(t); }));

      const fm = [
        '---',
        `name: ${slug}`,
        `description: ${yamlQuoteJS(s.description || 'Acyclic DAG workflow skill.')}`,
        `license: ${s.license || 'Apache-2.0'}`,
      ];
      if (allowed.length) {
        fm.push('allowed-tools:');
        allowed.forEach(t => fm.push(`  - ${t}`));
      }
      const md = s.metadata || {};
      fm.push('metadata:');
      fm.push(`  owner: ${yamlQuoteJS(md.owner || 'enterprise-workflow')}`);
      fm.push(`  version: ${yamlQuoteJS(md.version || '1.0.0')}`);
      fm.push('  workflow_mode: "dag"');
      fm.push(`  trigger_type: ${yamlQuoteJS(s.trigger_type || 'manual')}`);
      if (s.trigger_schedule) fm.push(`  trigger_schedule: ${yamlQuoteJS(s.trigger_schedule)}`);
      if (s.trigger_event) fm.push(`  trigger_event: ${yamlQuoteJS(s.trigger_event)}`);
      if (Array.isArray(s.input_variables) && s.input_variables.length) {
        fm.push('  input_variables:');
        s.input_variables.forEach(v => fm.push(`    - ${yamlQuoteJS(v)}`));
      }
      if (allowed.length) {
        fm.push('  adk_additional_tools:');
        allowed.forEach(t => fm.push(`    - ${t}`));
      }
      fm.push('---');

      const incoming = {};
      edges.forEach(e => {
        if (!e.from || !e.to) return;
        if (!incoming[e.to]) incoming[e.to] = [];
        incoming[e.to].push([e.from, (e.label || '').trim()]);
      });

      const byId = {};
      nodes.forEach(n => { byId[n.id] = n; });
      const ordered = dag.topo_order.filter(id => byId[id] && byId[id].kind !== 'trigger');
      nodes.forEach(n => { if (n.kind !== 'trigger' && !ordered.includes(n.id)) ordered.push(n.id); });

      const title = slug.split('-').map(w => w ? w[0].toUpperCase() + w.slice(1) : '').join(' ');
      const body = [`# ${title}`, ''];
      const phaseOrder = [];
      const phaseMap = {};
      ordered.forEach(id => {
        const n = byId[id];
        const ph = (n.phase || '1. Workflow').trim();
        if (!phaseMap[ph]) { phaseMap[ph] = []; phaseOrder.push(ph); }
        phaseMap[ph].push(n);
      });

      phaseOrder.forEach(ph => {
        body.push(`## ${ph}`);
        phaseMap[ph].forEach(n => {
          const deps = incoming[n.id] || [];
          const depStr = deps.length ? deps.map(([p, l]) => (l ? `${p} [${l}]` : p)).join(', ') : 'none';
          const parts = [`type: ${n.kind || 'step'}`, `after: ${depStr}`];
          if (n.output_var) parts.push(`output: ${n.output_var}`);
          if (n.kind === 'merge' && (n.join_policy === 'all' || n.join_policy === 'any')) {
            parts.push(`join: ${n.join_policy}`);
          }
          const detailText = String(n.detail || n.label || 'Step').trim();
          const lines = detailText.split(/\r?\n/);
          body.push(`- **[${n.id}]** \`(${parts.join(' | ')})\` ${lines[0]}`);
          lines.slice(1).forEach(ln => { if (ln.trim()) body.push(`    ${ln}`); });
        });
        body.push('');
      });
      return fm.join('\n') + '\n\n' + body.join('\n').trim() + '\n';
    }

    function recomputeSkillDerived(s) {
      const wf = s.workflow;
      const dag = validateDagAcyclicJS(wf.nodes, wf.edges);
      wf.dag = dag;
      wf.mermaid = renderMermaidClient(wf.nodes, wf.edges);
      const toolSet = new Set(s.allowed_tools || []);
      const subSet = new Set();
      let toolsCnt = 0, brCnt = 0, hitlCnt = 0, guardCnt = 0, parCnt = 0, merCnt = 0;
      wf.nodes.forEach(n => {
        (n.tools || []).forEach(t => toolSet.add(t));
        (n.subskills || []).forEach(sb => subSet.add(sb));
        if (n.kind === 'tool') toolsCnt++;
        else if (n.kind === 'branch') brCnt++;
        else if (n.kind === 'hitl') hitlCnt++;
        else if (n.kind === 'guardrail') guardCnt++;
        else if (n.kind === 'parallel') parCnt++;
        else if (n.kind === 'merge') merCnt++;
      });
      wf.tools = Array.from(toolSet).sort();
      wf.subskills = Array.from(subSet).sort();
      wf.stats = {
        phases: new Set(wf.nodes.filter(n => n.kind !== 'trigger').map(n => n.phase || 'Workflow')).size,
        steps: wf.nodes.filter(n => n.kind !== 'trigger').length,
        tools: toolsCnt,
        branches: brCnt,
        hitl_gates: hitlCnt,
        guardrails: guardCnt,
        parallel_nodes: parCnt,
        merge_nodes: merCnt,
        waves: dag.max_depth,
        max_parallelism: dag.max_parallelism,
        edges: dag.edge_count,
        is_acyclic: dag.is_acyclic,
      };
      if (dag.is_acyclic) {
        try { s.full_skill_md = serializeSkillToMarkdownJS(s); } catch (_) {}
      }
      const slugOk = /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s.name || '') && (s.name || '').length <= 64;
      const descLen = (s.description || '').length;
      const checks = [
        { status: 'PASS', rule: 'Root file named `SKILL.md` (exact case)' },
        { status: slugOk ? 'PASS' : 'FAIL', rule: slugOk ? `Valid \`name\` identifier (\`${s.name}\`, kebab-case <= 64)` : `Invalid \`name\` identifier (\`${s.name}\`)` },
        { status: descLen >= 1 && descLen <= 1024 ? 'PASS' : 'FAIL', rule: `Compliant \`description\` field (${descLen} / 1024 chars)` },
      ];
      if (!dag.is_acyclic) {
        const cyc = dag.cycles.length ? dag.cycles[0].join(' → ') : 'cycle detected';
        checks.push({ status: 'FAIL', rule: `Cyclic DAG graph prohibited: ${cyc}` });
      } else if (dag.orphans.length) {
        checks.push({ status: 'WARN', rule: `Acyclic DAG (${dag.max_depth} waves) with ${dag.orphans.length} unreachable node(s): ${dag.orphans.join(', ')}` });
      } else {
        checks.push({ status: 'PASS', rule: `Valid Acyclic DAG (${dag.max_depth} wave(s), max parallelism ×${dag.max_parallelism}, ${dag.fan_in_nodes.length} fan-in merge(s))` });
      }
      const mdBytes = new TextEncoder().encode(s.full_skill_md || '').length;
      checks.push({ status: mdBytes <= 500000 ? 'PASS' : 'FAIL', rule: `Agent Registry quotas met (${mdBytes} bytes <= 10 MB)` });
      s.compliance = checks;
    }

    function pushUndoSnapshot(s) {
      if (!STATE.undoStacks[s.id]) STATE.undoStacks[s.id] = [];
      STATE.undoStacks[s.id].push(JSON.stringify({ name: s.name, description: s.description, workflow: s.workflow, extra_files: s.extra_files }));
      if (STATE.undoStacks[s.id].length > 35) STATE.undoStacks[s.id].shift();
      STATE.redoStacks[s.id] = [];
      STATE.dirtyIds.add(s.id);
    }

    function applySnapshot(s, snapJson) {
      const snap = JSON.parse(snapJson);
      s.name = snap.name;
      s.description = snap.description;
      s.workflow = snap.workflow;
      s.extra_files = snap.extra_files || [];
      recomputeSkillDerived(s);
    }

    function undoSkill(s) {
      const st = STATE.undoStacks[s.id];
      if (!st || !st.length) return;
      if (!STATE.redoStacks[s.id]) STATE.redoStacks[s.id] = [];
      STATE.redoStacks[s.id].push(JSON.stringify({ name: s.name, description: s.description, workflow: s.workflow, extra_files: s.extra_files }));
      applySnapshot(s, st.pop());
      showToast('info', 'Undid last DAG change');
      renderAll();
    }

    function redoSkill(s) {
      const st = STATE.redoStacks[s.id];
      if (!st || !st.length) return;
      if (!STATE.undoStacks[s.id]) STATE.undoStacks[s.id] = [];
      STATE.undoStacks[s.id].push(JSON.stringify({ name: s.name, description: s.description, workflow: s.workflow, extra_files: s.extra_files }));
      applySnapshot(s, st.pop());
      showToast('info', 'Redid DAG change');
      renderAll();
    }

    /* ========= Accessible Toast Notifications ========= */
    function showToast(kind, text) {
      const stack = document.getElementById('toast-stack');
      if (!stack) return;
      const el = document.createElement('div');
      el.className = `toast ${kind || 'info'}`;
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      el.textContent = text;
      stack.appendChild(el);
      setTimeout(() => { el.remove(); }, 4600);
    }

    /* ========= Pure-JS PKZIP Builder (Zero-CDN Offline Export) ========= */
    function crc32Bytes(u8) {
      let crc = 0xFFFFFFFF;
      for (let i = 0; i < u8.length; i++) {
        crc ^= u8[i];
        for (let b = 0; b < 8; b++) crc = (crc >>> 1) ^ (0xEDB88320 & -(crc & 1));
      }
      return (crc ^ 0xFFFFFFFF) >>> 0;
    }

    function buildZipBlob(entries) {
      const enc = new TextEncoder();
      const parts = [];
      const central = [];
      let offset = 0;
      entries.forEach(({ name, content }) => {
        const nameBytes = enc.encode(name);
        const dataBytes = content instanceof Uint8Array ? content : enc.encode(String(content || ''));
        const crc = crc32Bytes(dataBytes);
        const lh = new ArrayBuffer(30);
        const dv = new DataView(lh);
        dv.setUint32(0, 0x04034b50, true);
        dv.setUint16(4, 20, true);
        dv.setUint16(6, 0x0800, true);
        dv.setUint16(8, 0, true);
        dv.setUint32(14, crc, true);
        dv.setUint32(18, dataBytes.length, true);
        dv.setUint32(22, dataBytes.length, true);
        dv.setUint16(26, nameBytes.length, true);
        parts.push(new Uint8Array(lh), nameBytes, dataBytes);

        const ch = new ArrayBuffer(46);
        const cdv = new DataView(ch);
        cdv.setUint32(0, 0x02014b50, true);
        cdv.setUint16(4, 20, true);
        cdv.setUint16(6, 20, true);
        cdv.setUint16(8, 0x0800, true);
        cdv.setUint16(10, 0, true);
        cdv.setUint32(16, crc, true);
        cdv.setUint32(20, dataBytes.length, true);
        cdv.setUint32(24, dataBytes.length, true);
        cdv.setUint16(28, nameBytes.length, true);
        cdv.setUint32(42, offset, true);
        central.push(new Uint8Array(ch), nameBytes);
        offset += 30 + nameBytes.length + dataBytes.length;
      });
      const cdSize = central.reduce((a, b) => a + b.length, 0);
      const eocd = new ArrayBuffer(22);
      const edv = new DataView(eocd);
      edv.setUint32(0, 0x06054b50, true);
      edv.setUint16(8, entries.length, true);
      edv.setUint16(10, entries.length, true);
      edv.setUint32(12, cdSize, true);
      edv.setUint32(16, offset, true);
      return new Blob([...parts, ...central, new Uint8Array(eocd)], { type: 'application/zip' });
    }

    function triggerDownloadBlob(blob, filename) {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1200);
    }

    /* ========= Zero-CDN Inline SVG Acyclic DAG Renderer ========= */
    function nodeIconMarkup(kind, tx, ty, color) {
      const icons = {
        trigger:   `<path d="M9 1L2 10h6l-1 7 8-9H9l1-7z" fill="${color}"/>`,
        tool:      `<path d="M13.7 4.3a4 4 0 0 0-5.4 5.4l-5.6 5.6a1 1 0 0 0 1.4 1.4l5.6-5.6a4 4 0 0 0 5.4-5.4l-2.1 2.1-2-2 2.7-1.5z" fill="${color}"/>`,
        parallel:  `<path d="M3 3h4v4H3V3zm8 0h4v4h-4V3zM7 11h4v4H7v-4zM5 7v2h8V7m-4 2v2" stroke="${color}" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
        merge:     `<path d="M3 4l6 5 6-5M9 9v7" stroke="${color}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
        branch:    `<path d="M9 2l7 7-7 7-7-7 7-7z" stroke="${color}" stroke-width="1.8" fill="none"/>`,
        subskill:  `<rect x="2" y="2" width="6" height="6" rx="1.5" fill="${color}"/><rect x="10" y="10" width="6" height="6" rx="1.5" fill="${color}"/><path d="M8 5h4v5" stroke="${color}" stroke-width="1.7" fill="none"/>`,
        hitl:      `<circle cx="9" cy="5.5" r="3" fill="${color}"/><path d="M3 15c0-3 2.7-4.5 6-4.5s6 1.5 6 4.5" stroke="${color}" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
        guardrail: `<path d="M9 2l6 2.5v4.5c0 3.7-2.6 6.4-6 7.5-3.4-1.1-6-3.8-6-7.5V4.5L9 2z" stroke="${color}" stroke-width="1.8" fill="none"/>`,
        stop:      `<rect x="3.5" y="3.5" width="11" height="11" rx="2.5" fill="${color}"/>`,
        step:      `<circle cx="9" cy="9" r="5" stroke="${color}" stroke-width="2" fill="none"/><circle cx="9" cy="9" r="2" fill="${color}"/>`,
      };
      return `<g transform="translate(${tx},${ty})">${icons[kind] || icons.step}</g>`;
    }

    function wrapSvgLines(text, maxChars, maxLines = 3) {
      const words = String(text || '').trim().split(/\s+/).filter(Boolean);
      const lines = [];
      let cur = '';
      for (const w of words) {
        if (!cur) { cur = w.slice(0, maxChars); continue; }
        if ((cur + ' ' + w).length <= maxChars) cur += ' ' + w;
        else {
          lines.push(cur);
          cur = w.slice(0, maxChars);
          if (lines.length >= maxLines - 1) break;
        }
      }
      if (cur && lines.length < maxLines) lines.push(cur);
      if (lines.length === maxLines && words.join(' ').length > lines.join(' ').length + 2) {
        lines[maxLines - 1] = lines[maxLines - 1].slice(0, Math.max(4, maxChars - 1)) + '…';
      }
      return lines.length ? lines : ['Step'];
    }

    function renderFlowchartSVG(wf, opts = {}) {
      const nodes = wf.nodes || [];
      const edges = wf.edges || [];
      const dag = wf.dag || validateDagAcyclicJS(nodes, edges);
      const skillId = opts.skillId || '';
      const custom = (STATE.customPos[skillId] || {});
      const sim = STATE.sim;

      const nodeW = 226;
      const nodeH = 86;
      const colGap = 22;
      const rowGap = 46;
      const leftGutter = 98;
      const rightPad = 24;
      const padY = 26;

      const waves = dag.waves && dag.waves.length ? dag.waves : [nodes.map(n => n.id)];
      const maxCols = Math.max(1, ...waves.map(w => w.length));
      const contentW = maxCols * nodeW + (maxCols - 1) * colGap;
      const totalW = Math.max(660, leftGutter + contentW + rightPad);
      const pos = {};
      const byId = {};
      nodes.forEach(n => { byId[n.id] = n; });

      const waveBands = [];
      waves.forEach((wIds, wIdx) => {
        const y = padY + wIdx * (nodeH + rowGap);
        const rowW = wIds.length * nodeW + (wIds.length - 1) * colGap;
        const availW = totalW - leftGutter - rightPad;
        const startX = leftGutter + Math.max(0, (availW - rowW) / 2);
        wIds.forEach((id, cIdx) => {
          if (custom[id]) {
            pos[id] = { x: custom[id].x, y: custom[id].y, w: nodeW, h: nodeH };
          } else {
            pos[id] = { x: startX + cIdx * (nodeW + colGap), y, w: nodeW, h: nodeH };
          }
        });
        waveBands.push({ wIdx, y: y - 12, h: nodeH + 24, count: wIds.length });
      });

      const maxY = Object.values(pos).reduce((m, p) => Math.max(m, p.y + p.h), 300);
      const maxX = Object.values(pos).reduce((m, p) => Math.max(m, p.x + p.w), totalW - rightPad);
      const svgW = Math.max(totalW, maxX + rightPad);
      const svgH = maxY + 34;

      const cycleSet = new Set();
      (dag.cycles || []).forEach(c => c.forEach(id => cycleSet.add(id)));

      const widthCss = `${Math.round(STATE.zoom * 100)}%`;
      let out = `<svg id="dag-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${svgW} ${svgH}" style="width:${widthCss};height:auto;max-width:none;">`;
      out += `<defs>
        <marker id="arr-def" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="var(--border-strong)"/>
        </marker>
        <marker id="arr-yes" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#10B981"/>
        </marker>
        <marker id="arr-else" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#64748B"/>
        </marker>
        <marker id="arr-err" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#EF4444"/>
        </marker>
      </defs>`;

      // Topological Wave Swimlane Bands
      waveBands.forEach(wb => {
        const isParallel = wb.count >= 2;
        out += `<rect class="phase-band" x="10" y="${wb.y}" width="${svgW - 20}" height="${wb.h}" rx="11"/>`;
        out += `<text x="20" y="${wb.y + 21}" font-size="10" font-weight="700" fill="var(--text-dim)" letter-spacing="0.06em">WAVE ${wb.wIdx}</text>`;
        if (isParallel) {
          out += `<rect x="18" y="${wb.y + 28}" width="72" height="18" rx="9" fill="var(--tint-cyan-bg)" stroke="var(--tint-cyan-bd)"/>`;
          out += `<text x="54" y="${wb.y + 40}" text-anchor="middle" font-size="9" font-weight="700" fill="var(--gcp-cyan)">×${wb.count} PARALLEL</text>`;
        } else if (wb.wIdx === 0) {
          out += `<text x="20" y="${wb.y + 36}" font-size="9" font-weight="600" fill="var(--text-dim)">ENTRY</text>`;
        }
      });

      // Smooth Cubic Bézier Edges
      edges.forEach((e, idx) => {
        const a = pos[e.from];
        const b = pos[e.to];
        if (!a || !b) return;
        const x1 = a.x + a.w / 2;
        const y1 = a.y + a.h;
        const x2 = b.x + b.w / 2;
        const y2 = b.y;
        const dy = Math.max(24, Math.abs(y2 - y1) * 0.48);
        const d = y2 >= y1
          ? `M ${x1} ${y1} C ${x1} ${y1 + dy}, ${x2} ${y2 - dy}, ${x2} ${y2}`
          : `M ${x1} ${a.y + a.h / 2} C ${x1 + 120} ${a.y - 36}, ${x2 + 120} ${b.y - 36}, ${x2} ${b.y}`;

        const lbl = (e.label || '').trim();
        const upper = lbl.toUpperCase();
        const isCycleEdge = cycleSet.has(e.from) && cycleSet.has(e.to) && y2 <= y1;
        const stroke = isCycleEdge ? '#EF4444'
          : (upper === 'YES' || upper === 'OUI') ? '#10B981'
          : (upper === 'ELSE' || upper === 'SINON') ? '#64748B'
          : 'var(--border-strong)';
        const marker = isCycleEdge ? 'url(#arr-err)'
          : (upper === 'YES' || upper === 'OUI') ? 'url(#arr-yes)'
          : (upper === 'ELSE' || upper === 'SINON') ? 'url(#arr-else)'
          : 'url(#arr-def)';

        out += `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${isCycleEdge ? 2.6 : 2}" ${isCycleEdge ? 'stroke-dasharray="6 4"' : ''} marker-end="${marker}" data-edge-idx="${idx}"/>`;
        if (lbl) {
          const mx = (x1 + x2) / 2;
          const my = (y1 + y2) / 2;
          const bw = Math.max(40, lbl.length * 7.2 + 14);
          const bgFill = (upper === 'YES' || upper === 'OUI') ? 'var(--tint-green-bg)' : 'var(--bg-card)';
          out += `<rect x="${mx - bw / 2}" y="${my - 10}" width="${bw}" height="19" rx="9.5" fill="${bgFill}" stroke="${stroke}" stroke-width="1.2"/>`;
          out += `<text x="${mx}" y="${my + 3}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${stroke}">${esc(lbl)}</text>`;
        }
      });

      // Elevated Node Cards
      nodes.forEach(n => {
        const p = pos[n.id];
        if (!p) return;
        const meta = NODE_TYPES[n.kind] || NODE_TYPES.step;
        const classes = ['flow-node'];
        if (STATE.selectedNodeId === n.id) classes.push('selected');
        if (cycleSet.has(n.id)) classes.push('cycle-err');
        if (sim && sim.running) {
          if (sim.blocked && sim.pausedNodeId === n.id) classes.push('sim-blocked');
          else if (sim.activeIds.has(n.id)) classes.push('sim-active');
          else if (sim.doneIds.has(n.id)) classes.push('sim-done');
        }
        const lines = wrapSvgLines(n.label || n.id, 27, 2);
        const outChip = n.output_var ? `→ ${n.output_var}` : (n.kind === 'merge' && n.join_policy ? `JOIN ${n.join_policy.toUpperCase()}` : (n.tools && n.tools.length ? n.tools[0] : (n.subskills && n.subskills.length ? '@' + n.subskills[0] : '')));

        out += `<g class="${classes.join(' ')}" data-node-id="${esc(n.id)}" transform="translate(${p.x},${p.y})">`;
        out += `<rect class="node-card" width="${p.w}" height="${p.h}" rx="11" fill="var(--bg-card)" stroke="var(--border-strong)" stroke-width="1.4"/>`;
        out += `<rect x="0" y="0" width="5.5" height="${p.h}" rx="3" fill="${meta.accent}"/>`;
        out += nodeIconMarkup(n.kind, 13, 10, meta.accent);
        out += `<text x="35" y="22" font-size="10" font-weight="700" fill="${meta.accent}" letter-spacing="0.04em">${esc(meta.badge)}</text>`;
        out += `<text x="${p.w - 10}" y="22" text-anchor="end" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="var(--text-dim)">${esc(n.id)}</text>`;
        lines.forEach((ln, li) => {
          out += `<text x="14" y="${43 + li * 15}" font-size="11.6" font-weight="600" fill="var(--text-main)"><tspan>${esc(ln)}</tspan></text>`;
        });
        if (outChip) {
          const shortChip = outChip.length > 29 ? outChip.slice(0, 28) + '…' : outChip;
          out += `<text x="14" y="${p.h - 10}" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="var(--text-dim)">${esc(shortChip)}</text>`;
        }
        out += `</g>`;
      });

      out += '</svg>';
      return out;
    }

    function renderDependencySVG() {
      const known = {};
      CATALOG.forEach(s => { known[s.id.toLowerCase()] = s.id; known[(s.name || '').toLowerCase()] = s.id; });
      const edges = [];
      const seen = new Set();
      CATALOG.forEach(s => {
        (s.workflow.subskills || []).forEach(sub => {
          const target = known[sub.toLowerCase()] || sub;
          const k = `${s.id}->${target}`;
          if (s.id !== target && !seen.has(k)) {
            seen.add(k);
            edges.push({ source: s.id, target, external: !CATALOG.some(c => c.id === target) });
          }
        });
      });

      const allNodeIds = CATALOG.map(s => s.id);
      edges.forEach(e => { if (!allNodeIds.includes(e.target)) allNodeIds.push(e.target); });

      const cols = Math.min(3, Math.max(1, allNodeIds.length));
      const w = 250, h = 76, gx = 48, gy = 46, px = 36, py = 36;
      const pos = {};
      allNodeIds.forEach((id, i) => {
        const c = i % cols;
        const r = Math.floor(i / cols);
        pos[id] = { x: px + c * (w + gx), y: py + r * (h + gy) };
      });
      const svgW = Math.max(680, px * 2 + cols * w + (cols - 1) * gx);
      const rows = Math.ceil(allNodeIds.length / cols) || 1;
      const svgH = Math.max(260, py * 2 + rows * h + (rows - 1) * gy);

      let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}">
        <defs><marker id="dep-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1 L 9 5 L 0 9 z" fill="#7C3AED"/>
        </marker></defs>`;

      edges.forEach(e => {
        const a = pos[e.source], b = pos[e.target];
        if (!a || !b) return;
        const x1 = a.x + w / 2, y1 = a.y + h / 2;
        const x2 = b.x + w / 2, y2 = b.y + h / 2;
        svg += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#7C3AED" stroke-width="2" ${e.external ? 'stroke-dasharray="5 4"' : ''} marker-end="url(#dep-arr)"/>`;
      });

      allNodeIds.forEach(id => {
        const p = pos[id];
        const sk = CATALOG.find(c => c.id === id);
        const isExt = !sk;
        const active = id === STATE.activeId;
        svg += `<g class="dep-node" data-dep-id="${esc(id)}" transform="translate(${p.x},${p.y})">
          <rect width="${w}" height="${h}" rx="12" fill="var(--bg-card)" stroke="${active ? '#1A73E8' : (isExt ? '#7C3AED' : 'var(--border-strong)')}" stroke-width="${active ? 2.4 : 1.5}" ${isExt ? 'stroke-dasharray="4 3"' : ''}/>
          <text x="14" y="28" font-size="12.5" font-weight="700" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="var(--text-main)">${esc(id.slice(0, 28))}</text>
          <text x="14" y="48" font-size="11" fill="var(--text-dim)">${isExt ? 'External Sub-Skill Reference' : `${sk.workflow.stats.steps} steps · ${sk.workflow.tools.length} tools · ${sk.source_label || 'Local'}`}</text>
        </g>`;
      });

      svg += '</svg>';
      return svg;
    }

    /* ========= Wave-by-Wave Dry-Run Simulator ========= */
    function startSimulation(s) {
      const dag = s.workflow.dag || validateDagAcyclicJS(s.workflow.nodes, s.workflow.edges);
      if (!dag.is_acyclic) {
        showToast('err', 'Cannot simulate a cyclic DAG. Break the cycle first.');
        return;
      }
      STATE.sim = {
        running: true,
        waveIdx: 0,
        doneIds: new Set(),
        activeIds: new Set(dag.waves[0] || []),
        skippedIds: new Set(),
        pausedKind: null,
        pausedNodeId: null,
        blocked: false,
        completed: false,
        log: [`Started dry-run on /${s.name} (${dag.waves.length} waves, max parallelism ×${dag.max_parallelism})`],
      };
      renderMain();
    }

    function stopSimulation() {
      STATE.sim = null;
      renderMain();
    }

    function advanceSimulation(s, decisionChoice = null) {
      const sim = STATE.sim;
      if (!sim || !sim.running || sim.completed || sim.blocked) return;
      const dag = s.workflow.dag || validateDagAcyclicJS(s.workflow.nodes, s.workflow.edges);
      const byId = {};
      s.workflow.nodes.forEach(n => { byId[n.id] = n; });

      // Handle explicit decision response if paused
      if (sim.pausedKind === 'hitl') {
        if (decisionChoice === 'reject') {
          sim.blocked = true;
          sim.log.push(`Human Gate ${sim.pausedNodeId} REJECTED — execution safely halted.`);
          renderMain();
          return;
        }
        sim.doneIds.add(sim.pausedNodeId);
        sim.activeIds.delete(sim.pausedNodeId);
        sim.log.push(`Human Gate ${sim.pausedNodeId} APPROVED — proceeding.`);
        sim.pausedKind = null;
        sim.pausedNodeId = null;
      } else if (sim.pausedKind === 'branch') {
        const condId = sim.pausedNodeId;
        const outgoing = s.workflow.edges.filter(e => e.from === condId);
        outgoing.forEach(e => {
          const lbl = (e.label || '').toUpperCase();
          if (decisionChoice && lbl && lbl !== decisionChoice.toUpperCase()) {
            sim.skippedIds.add(e.to);
          }
        });
        sim.doneIds.add(condId);
        sim.activeIds.delete(condId);
        sim.log.push(`Branch ${condId} evaluated → ${decisionChoice || 'DEFAULT'}.`);
        sim.pausedKind = null;
        sim.pausedNodeId = null;
      } else {
        // Complete current active nodes unless one needs interactive pause
        const activeArr = Array.from(sim.activeIds);
        const hitlNode = activeArr.map(id => byId[id]).find(n => n && n.kind === 'hitl');
        if (hitlNode) {
          sim.pausedKind = 'hitl';
          sim.pausedNodeId = hitlNode.id;
          sim.log.push(`Paused at transparent Human Validation Gate [${hitlNode.id}].`);
          renderMain();
          return;
        }
        const branchNode = activeArr.map(id => byId[id]).find(n => n && n.kind === 'branch');
        if (branchNode) {
          sim.pausedKind = 'branch';
          sim.pausedNodeId = branchNode.id;
          sim.log.push(`Evaluating conditional router [${branchNode.id}]: ${branchNode.label}`);
          renderMain();
          return;
        }
        activeArr.forEach(id => { sim.doneIds.add(id); });
        sim.log.push(`Wave ${sim.waveIdx} completed (${activeArr.join(', ')}).`);
      }

      sim.waveIdx += 1;
      if (sim.waveIdx >= dag.waves.length) {
        sim.activeIds = new Set();
        sim.completed = true;
        sim.log.push('Acyclic DAG dry-run completed cleanly (0 cycles, 100% deterministic).');
      } else {
        const nextWave = (dag.waves[sim.waveIdx] || []).filter(id => !sim.skippedIds.has(id));
        sim.activeIds = new Set(nextWave);
      }
      renderMain();
    }

    function renderSimBannerHtml(s) {
      const sim = STATE.sim;
      if (!sim || !sim.running) return '';
      const cls = sim.blocked ? 'rejected' : sim.completed ? 'complete' : sim.pausedKind === 'hitl' ? 'hitl-pause' : '';
      const lastMsg = sim.log[sim.log.length - 1] || '';
      let actions = '';
      if (sim.pausedKind === 'hitl') {
        actions = `
          <button type="button" class="btn-action btn-sm" id="btn-sim-approve">✓ Approve &amp; Continue</button>
          <button type="button" class="btn-danger btn-sm" id="btn-sim-reject">✕ Reject &amp; Halt</button>
        `;
      } else if (sim.pausedKind === 'branch') {
        const condOut = s.workflow.edges.filter(e => e.from === sim.pausedNodeId).map(e => e.label).filter(Boolean);
        const optA = condOut[0] || 'YES';
        const optB = condOut[1] || 'ELSE';
        actions = `
          <button type="button" class="btn-action btn-sm" data-sim-branch="${esc(optA)}">Take ${esc(optA)} Branch</button>
          <button type="button" class="btn-secondary btn-sm" data-sim-branch="${esc(optB)}">Take ${esc(optB)} Branch</button>
        `;
      } else if (!sim.completed && !sim.blocked) {
        actions = `<button type="button" class="btn-action btn-sm" id="btn-sim-next">Step Next Wave →</button>`;
      }
      return `<div class="sim-banner ${cls}">
        <div class="sim-banner-text">
          <strong>Dry-Run Simulator · Wave ${sim.waveIdx}</strong> — ${esc(lastMsg)}
        </div>
        <div class="sim-actions">
          ${actions}
          <button type="button" class="btn-secondary btn-sm" id="btn-sim-stop">Stop</button>
        </div>
      </div>`;
    }

    /* ========= Studio Mutation Helpers ========= */
    function generateNodeId(s, kind) {
      const pfx = { trigger: 'TRIG', parallel: 'SPLIT', merge: 'JOIN', branch: 'COND', hitl: 'HITL', guardrail: 'GUARD', subskill: 'SUB', tool: 'TOOL', stop: 'END', step: 'S' }[kind] || 'S';
      const used = new Set(s.workflow.nodes.map(n => n.id));
      let i = 1;
      while (used.has(pfx + i)) i++;
      return pfx + i;
    }

    function addNodeToSkill(s, kind) {
      pushUndoSnapshot(s);
      const id = generateNodeId(s, kind);
      const defaults = {
        step: { phase: '1. Execution', label: 'New LLM reasoning step' },
        tool: { phase: '1. Execution', label: 'Call MCP tool or local script' },
        parallel: { phase: '1. Parallel Fan-Out', label: 'Split into concurrent parallel branches' },
        merge: { phase: '2. Fan-In Merge', label: 'Consolidate parallel branch outputs', join_policy: 'all' },
        branch: { phase: '2. Decision', label: 'IF threshold exceeded ?' },
        subskill: { phase: '1. Delegation', label: 'Delegate to @sub-skill' },
        hitl: { phase: '3. Governance', label: 'Pause for explicit Human Approval' },
        guardrail: { phase: '3. Governance', label: 'Never expose internal tokens or secrets' },
        stop: { phase: '3. Deliverable', label: 'Finalize output and archive' },
      }[kind] || { phase: '1. Execution', label: 'New step' };

      const node = Object.assign({ id, kind, detail: defaults.label, tools: [], subskills: [] }, defaults);
      s.workflow.nodes.push(node);

      const anchor = STATE.selectedNodeId && s.workflow.nodes.some(n => n.id === STATE.selectedNodeId)
        ? STATE.selectedNodeId
        : (s.workflow.nodes.length >= 2 ? s.workflow.nodes[s.workflow.nodes.length - 2].id : 'TRIG');
      if (anchor && anchor !== id) {
        s.workflow.edges.push({ from: anchor, to: id, label: '' });
      }
      STATE.selectedNodeId = id;
      recomputeSkillDerived(s);
      showToast('ok', `Added ${NODE_TYPES[kind].label} [${id}]`);
      renderAll();
    }

    function addEdgeWithCycleGuard(s, fromId, toId, label = '') {
      if (!fromId || !toId) {
        showToast('err', 'Select both source and target nodes.');
        return false;
      }
      const candidateEdges = s.workflow.edges.concat([{ from: fromId, to: toId, label: label.trim() }]);
      const check = validateDagAcyclicJS(s.workflow.nodes, candidateEdges);
      if (!check.is_acyclic) {
        const cyc = check.cycles.length ? check.cycles[0].join(' → ') : `${fromId} → ${toId}`;
        showToast('err', `Cycle Guard Blocked Edge! Cycle detected: ${cyc}`);
        const alertEl = document.getElementById('cycle-guard-alert');
        if (alertEl) {
          alertEl.style.display = 'block';
          alertEl.textContent = `Blocked cyclic back-edge (${fromId} → ${toId}): forms loop ${cyc}. Strict Acyclic DAG enforced.`;
        }
        return false;
      }
      pushUndoSnapshot(s);
      s.workflow.edges = candidateEdges;
      recomputeSkillDerived(s);
      showToast('ok', `Connected ${fromId} → ${toId}${label ? ` [${label}]` : ''}`);
      renderAll();
      return true;
    }

    function removeEdgeFromSkill(s, idx) {
      pushUndoSnapshot(s);
      s.workflow.edges.splice(idx, 1);
      recomputeSkillDerived(s);
      renderAll();
    }

    function removeNodeFromSkill(s, nodeId) {
      if (nodeId === 'TRIG') {
        showToast('warn', 'The root Trigger node cannot be removed.');
        return;
      }
      pushUndoSnapshot(s);
      s.workflow.nodes = s.workflow.nodes.filter(n => n.id !== nodeId);
      s.workflow.edges = s.workflow.edges.filter(e => e.from !== nodeId && e.to !== nodeId);
      if (STATE.selectedNodeId === nodeId) STATE.selectedNodeId = 'TRIG';
      recomputeSkillDerived(s);
      showToast('info', `Removed node [${nodeId}]`);
      renderAll();
    }

    function duplicateActiveSkill(s) {
      let baseSlug = `${s.name || s.id}-copy`;
      let idx = 2;
      while (CATALOG.some(c => c.id === baseSlug)) { baseSlug = `${s.name || s.id}-copy-${idx++}`; }
      const clone = JSON.parse(JSON.stringify(s));
      clone.id = baseSlug;
      clone.name = baseSlug;
      clone.urn = `urn:skill:studio:draft:${baseSlug}`;
      clone.source_type = 'local';
      clone.source_label = 'Studio Draft';
      const trig = clone.workflow.nodes.find(n => n.kind === 'trigger');
      if (trig) trig.label = '/' + baseSlug;
      recomputeSkillDerived(clone);
      CATALOG.unshift(clone);
      STATE.activeId = clone.id;
      STATE.dirtyIds.add(clone.id);
      showToast('ok', `Duplicated as /${baseSlug}`);
      renderAll();
    }

    function downloadSkillMarkdown(s) {
      recomputeSkillDerived(s);
      triggerDownloadBlob(new Blob([s.full_skill_md || ''], { type: 'text/markdown;charset=utf-8' }), `${s.name || s.id}-SKILL.md`);
      showToast('ok', `Downloaded ${s.name || s.id}-SKILL.md`);
    }

    function downloadSkillZip(s) {
      recomputeSkillDerived(s);
      if (!s.workflow.dag.is_acyclic) {
        showToast('err', 'Cannot export .zip while DAG contains a cycle.');
        return;
      }
      const slug = s.name || s.id;
      const entries = [{ name: `${slug}/SKILL.md`, content: s.full_skill_md || '' }];
      (s.extra_files || []).forEach(ef => {
        if (ef.path && ef.content != null) entries.push({ name: `${slug}/${ef.path}`, content: ef.content });
      });
      triggerDownloadBlob(buildZipBlob(entries), `${slug}.zip`);
      showToast('ok', `Exported Agent Registry bundle ${slug}.zip (${entries.length} file(s))`);
    }

    async function saveActiveSkill(s) {
      if (!CAPS.writable) {
        downloadSkillZip(s);
        return;
      }
      recomputeSkillDerived(s);
      const existsOnDisk = s.scan_state === 'PAIRED_ZIP' || s.scan_state === 'LOCAL_DIR';
      const url = existsOnDisk ? `/api/skill/${encodeURIComponent(s.id)}` : '/api/skills';
      const method = existsOnDisk ? 'PUT' : 'POST';
      try {
        const res = await fetch(url, {
          method,
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: s.name,
            description: s.description,
            license: s.license,
            metadata: s.metadata,
            trigger_type: s.trigger_type,
            trigger_schedule: s.trigger_schedule,
            trigger_event: s.trigger_event,
            input_variables: s.input_variables,
            allowed_tools: s.allowed_tools,
            nodes: s.workflow.nodes,
            edges: s.workflow.edges,
            extra_files: s.extra_files || [],
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        const idx = CATALOG.findIndex(c => c.id === s.id);
        if (idx >= 0 && data.skill) {
          CATALOG[idx] = data.skill;
          STATE.activeId = data.skill.id;
          STATE.dirtyIds.delete(s.id);
          STATE.dirtyIds.delete(data.skill.id);
        }
        showToast('ok', `Saved /${data.skill.name} and rebuilt dist/${data.skill.name}.zip`);
        renderAll();
      } catch (err) {
        showToast('err', `Save failed: ${err.message}`);
      }
    }

    /* ========= Multi-Source Workspace Merging ========= */
    function mergeSkillsIntoWorkspace(newSkills, mode = 'merge') {
      if (!Array.isArray(newSkills) || !newSkills.length) return;
      if (mode === 'replace') {
        CATALOG = newSkills.slice();
      } else {
        newSkills.forEach(sk => {
          const existingIdx = CATALOG.findIndex(c => c.id === sk.id);
          if (existingIdx >= 0) CATALOG[existingIdx] = sk;
          else CATALOG.unshift(sk);
        });
      }
      STATE.activeId = newSkills[0].id;
      STATE.selectedNodeId = null;
      STATE.sim = null;
      renderAll();
    }

    async function handleDroppedOrSelectedFiles(fileList) {
      const files = Array.from(fileList || []);
      if (!files.length) return;

      // Check if folder upload (multiple files with webkitRelativePath)
      const hasRelPaths = files.some(f => f.webkitRelativePath && f.webkitRelativePath.includes('/'));
      if (hasRelPaths && !files.every(f => f.name.toLowerCase().endsWith('.zip'))) {
        const textFiles = [];
        for (const f of files) {
          if (f.size > 500000) continue;
          try {
            const content = await f.text();
            textFiles.push({ path: f.webkitRelativePath || f.name, content });
          } catch (_) {}
        }
        try {
          const res = await fetch('/api/import/upload', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filename: 'local-folder', files: textFiles }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
          mergeSkillsIntoWorkspace(data.skills, 'merge');
          showToast('ok', `Imported ${data.count} skill(s) from local folder`);
          document.getElementById('dlg-sources')?.close();
        } catch (err) {
          showToast('err', `Folder import failed: ${err.message}`);
        }
        return;
      }

      // Single or multiple .zip / .md files
      let importedTotal = 0;
      for (const f of files) {
        const lower = f.name.toLowerCase();
        try {
          if (lower.endsWith('.zip')) {
            const buf = await f.arrayBuffer();
            const u8 = new Uint8Array(buf);
            let bin = '';
            for (let i = 0; i < u8.length; i += 0x8000) {
              bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
            }
            const b64 = btoa(bin);
            const res = await fetch('/api/import/upload', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ filename: f.name, zip_base64: b64 }),
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
            mergeSkillsIntoWorkspace(data.skills, 'merge');
            importedTotal += data.count;
          } else {
            const txt = await f.text();
            await compileAndApplyRawMarkdown(txt, null, f.name);
            importedTotal += 1;
          }
        } catch (err) {
          showToast('err', `Failed to import ${f.name}: ${err.message}`);
        }
      }
      if (importedTotal > 0) {
        showToast('ok', `Imported ${importedTotal} skill(s) into workspace`);
        document.getElementById('dlg-sources')?.close();
      }
    }

    async function compileAndApplyRawMarkdown(rawText, targetSkill = null, filenameHint = 'SKILL.md') {
      const cleaned = String(rawText || '').trim();
      if (!cleaned) {
        showToast('err', 'SKILL.md content is empty.');
        return;
      }
      try {
        const res = await fetch('/api/compile-markdown', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            raw_markdown: cleaned,
            slug: targetSkill ? targetSkill.id : undefined,
            source_type: targetSkill ? (targetSkill.source_type || 'local') : 'upload',
            source_label: targetSkill ? (targetSkill.source_label || 'Local Workspace') : `Upload · ${filenameHint}`,
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        const compiled = data.skill;
        if (targetSkill) {
          pushUndoSnapshot(targetSkill);
          Object.assign(targetSkill, compiled);
          showToast('ok', `Recompiled /${compiled.name} into Acyclic DAG`);
          renderAll();
        } else {
          mergeSkillsIntoWorkspace([compiled], 'merge');
          showToast('ok', `Imported & compiled /${compiled.name}`);
        }
      } catch (err) {
        showToast('err', `Markdown compilation failed: ${err.message}`);
      }
    }

    /* ========= Topbar, Sidebar & Main Renderers ========= */
    function updateTopbarSummary() {
      const badgeEl = document.getElementById('connected-summary-text');
      if (badgeEl) {
        const counts = {};
        CATALOG.forEach(s => { const k = s.source_type || 'local'; counts[k] = (counts[k] || 0) + 1; });
        const parts = Object.entries(counts).map(([k, v]) => {
          const name = k === 'agent_registry' ? 'Agent Registry' : k === 'skills_store' ? 'Skills Store' : k === 'upload' ? 'Uploaded' : k === 'github' ? 'GitHub' : 'Local';
          return `${name} (${v})`;
        });
        badgeEl.textContent = parts.length ? parts.join(' · ') : 'No sources connected';
      }
      const iapEl = document.getElementById('iap-user-pill');
      if (iapEl) {
        if (CAPS.iap_user) {
          iapEl.className = 'iap-pill';
          iapEl.textContent = `IAP · ${CAPS.iap_user}`;
          iapEl.title = `Authenticated via Google Cloud IAP as ${CAPS.iap_user}`;
        } else {
          iapEl.className = 'iap-pill local';
          iapEl.textContent = CAPS.writable ? 'Local Writable' : 'Cloud Read-Only';
        }
      }
    }

    function renderSourceFilterChips() {
      const box = document.getElementById('source-chips');
      if (!box) return;
      const types = [
        { key: 'all', label: 'All' },
        { key: 'agent_registry', label: 'Agent Registry' },
        { key: 'skills_store', label: 'Skills Store' },
        { key: 'local', label: 'Local' },
        { key: 'upload', label: 'Uploaded' },
        { key: 'github', label: 'GitHub' },
      ];
      const markup = types.map(t => {
        const cnt = t.key === 'all' ? CATALOG.length : CATALOG.filter(s => (s.source_type || 'local') === t.key).length;
        if (t.key !== 'all' && cnt === 0 && STATE.sourceFilter !== t.key) return '';
        return `<button type="button" class="source-chip ${STATE.sourceFilter === t.key ? 'active' : ''}" data-src-filter="${t.key}">${t.label} (${cnt})</button>`;
      }).join('');
      safeSetHTML(box, markup);
      box.querySelectorAll('[data-src-filter]').forEach(btn => {
        btn.addEventListener('click', () => {
          STATE.sourceFilter = btn.dataset.srcFilter;
          renderSidebar();
        });
      });
    }

    function renderSidebar() {
      renderSourceFilterChips();
      const list = document.getElementById('skill-list');
      if (!list) return;
      const q = (STATE.searchQuery || '').trim().toLowerCase();
      const filtered = CATALOG.filter(s => {
        if (STATE.sourceFilter !== 'all' && (s.source_type || 'local') !== STATE.sourceFilter) return false;
        if (!q) return true;
        return (s.id || '').toLowerCase().includes(q)
          || (s.name || '').toLowerCase().includes(q)
          || (s.description || '').toLowerCase().includes(q)
          || (s.source_label || '').toLowerCase().includes(q)
          || (s.workflow.tools || []).some(t => t.toLowerCase().includes(q));
      });

      if (!filtered.length) {
        safeSetHTML(list, `<div class="empty-state" style="padding:28px 12px;">
          <p style="font-size:13px;margin:0 0 10px;">No skills match this filter.</p>
          <button type="button" class="btn-secondary btn-sm" id="btn-sidebar-connect">Connect Source</button>
        </div>`);
        document.getElementById('btn-sidebar-connect')?.addEventListener('click', () => openSourcesDialog('agent_registry'));
        return;
      }

      const html = filtered.map(s => {
        const st = overallStatus(s.compliance);
        const dag = s.workflow.dag || {};
        const isAcyclic = dag.is_acyclic !== false;
        const dirty = STATE.dirtyIds.has(s.id);
        return `<div class="skill-card ${s.id === STATE.activeId ? 'active' : ''}" data-skill-id="${esc(s.id)}">
          <div class="skill-card-title">
            <span>/${esc(s.name || s.id)}</span>
            ${dirty ? '<span class="dirty-dot">Unsaved</span>' : ''}
          </div>
          <div class="skill-card-desc">${esc(s.description || 'No description provided.')}</div>
          <div class="skill-card-meta">
            ${sourceMetaBadge(s)}
            <span class="badge ${st.toLowerCase()}" style="font-size:9.5px;padding:1px 6px;">${st}</span>
            <span class="badge ${isAcyclic ? 'info' : 'fail'}" style="font-size:9.5px;padding:1px 6px;">${isAcyclic ? `DAG · ${dag.max_depth || 1}W · ×${dag.max_parallelism || 1}` : 'CYCLE!'}</span>
          </div>
        </div>`;
      }).join('');
      safeSetHTML(list, html);
      list.querySelectorAll('.skill-card').forEach(card => {
        card.addEventListener('click', () => {
          STATE.activeId = card.dataset.skillId;
          STATE.selectedNodeId = null;
          STATE.sim = null;
          renderAll();
        });
      });
    }

    function renderInspectorHtml(node) {
      if (!node) {
        return `<div class="inspector-card">
          <h3>Node Inspector</h3>
          <p style="font-size:12.5px;color:var(--text-dim);margin:0;line-height:1.5;">
            Click any node in the Acyclic DAG canvas to inspect its phase, instructions, bound tools, sub-skill delegations, and output variables.
          </p>
        </div>`;
      }
      const meta = NODE_TYPES[node.kind] || NODE_TYPES.step;
      const toolsHtml = (node.tools || []).length
        ? node.tools.map(t => `<span class="badge pass" style="font-family:monospace;">${esc(t)}</span>`).join(' ')
        : '<span style="color:var(--text-dim);font-size:12px;">None</span>';
      const subsHtml = (node.subskills || []).length
        ? node.subskills.map(sb => `<span class="badge purple">@${esc(sb)}</span>`).join(' ')
        : '<span style="color:var(--text-dim);font-size:12px;">None</span>';

      return `<div class="inspector-card">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
          <span class="badge info" style="border-color:${meta.accent};color:${meta.accent};background:${meta.tint};">${esc(meta.badge)}</span>
          <code style="font-size:12px;color:var(--text-dim);">${esc(node.id)}</code>
        </div>
        <h3 style="margin-bottom:6px;">${esc(node.label)}</h3>
        <div style="font-size:11.5px;color:var(--text-dim);margin-bottom:10px;">Phase: <strong>${esc(node.phase || 'Workflow')}</strong></div>
        <div style="font-size:12.5px;line-height:1.5;color:var(--text-muted);background:var(--bg-app);padding:10px;border-radius:8px;border:1px solid var(--border);margin-bottom:12px;white-space:pre-wrap;">${esc(node.detail || node.label)}</div>
        ${node.output_var ? `<div style="margin-bottom:8px;font-size:12px;">Output Variable: <code>${esc(node.output_var)}</code></div>` : ''}
        ${node.join_policy ? `<div style="margin-bottom:8px;font-size:12px;">Fan-In Join Policy: <span class="badge indigo">${esc(node.join_policy.toUpperCase())}</span></div>` : ''}
        <div style="margin-bottom:8px;"><div style="font-size:11px;font-weight:700;color:var(--text-dim);margin-bottom:4px;">BOUND TOOLS / SCRIPTS</div>${toolsHtml}</div>
        <div><div style="font-size:11px;font-weight:700;color:var(--text-dim);margin-bottom:4px;">DELEGATED SUB-SKILLS</div>${subsHtml}</div>
      </div>`;
    }

    function renderStudioLeftPane(s) {
      const nodeOpts = s.workflow.nodes.map(n => `<option value="${esc(n.id)}">${esc(n.id)} · ${esc((n.label || '').slice(0, 22))}</option>`).join('');
      return `<div class="studio-pane">
        <h3>Add DAG Block</h3>
        <div class="palette-grid">
          <button type="button" class="palette-btn" data-add-kind="parallel">⚡ Parallel Fan-Out</button>
          <button type="button" class="palette-btn" data-add-kind="merge">🔗 Fan-In Merge (ALL/ANY)</button>
          <button type="button" class="palette-btn" data-add-kind="tool">🔧 MCP Tool / Script</button>
          <button type="button" class="palette-btn" data-add-kind="subskill">🧩 Sub-Skill (@skill)</button>
          <button type="button" class="palette-btn" data-add-kind="branch">🔀 IF / ELSE Router</button>
          <button type="button" class="palette-btn" data-add-kind="hitl">👤 Human Validation Gate</button>
          <button type="button" class="palette-btn" data-add-kind="guardrail">🛡️ Guardrail Rule</button>
          <button type="button" class="palette-btn" data-add-kind="step">🤖 LLM Step</button>
          <button type="button" class="palette-btn" data-add-kind="stop">🛑 Stop / Deliverable</button>
        </div>

        <hr style="border:none;border-top:1px solid var(--border);margin:14px 0;">
        <h3>Wire Edge (Cycle-Guarded)</h3>
        <div id="cycle-guard-alert" style="display:none;background:var(--tint-red-bg);border:1px solid var(--tint-red-bd);color:var(--gcp-red);border-radius:8px;padding:8px 10px;font-size:11.5px;font-weight:600;margin-bottom:9px;line-height:1.4;"></div>
        <div class="field">
          <label for="edge-from">From Node</label>
          <select id="edge-from">${nodeOpts}</select>
        </div>
        <div class="field">
          <label for="edge-to">To Node</label>
          <select id="edge-to">${nodeOpts}</select>
        </div>
        <div class="field">
          <label for="edge-label">Branch Label (optional)</label>
          <input type="text" id="edge-label" placeholder="YES, ELSE, or blank">
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <button type="button" class="btn-action btn-sm" id="btn-wire-edge" style="flex:1;">+ Connect Edge</button>
          <button type="button" class="btn-danger btn-sm" id="btn-test-cycle" title="Attempt a back-edge to demonstrate Kahn's Acyclic Cycle Guard">Test Cycle Guard</button>
        </div>
      </div>`;
    }

    function renderStudioRightInspector(s) {
      const node = s.workflow.nodes.find(n => n.id === STATE.selectedNodeId) || s.workflow.nodes[0];
      if (!node) return '<div class="studio-pane"><h3>Inspector</h3><p>No nodes.</p></div>';
      const kindOpts = Object.keys(NODE_TYPES).filter(k => k !== 'trigger' || node.kind === 'trigger')
        .map(k => `<option value="${k}" ${node.kind === k ? 'selected' : ''}>${NODE_TYPES[k].label}</option>`).join('');
      const relatedEdges = s.workflow.edges
        .map((e, i) => ({ e, i }))
        .filter(({ e }) => e.from === node.id || e.to === node.id);

      return `<div class="studio-pane">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
          <h3 style="margin:0;">Edit Node [${esc(node.id)}]</h3>
          ${node.kind !== 'trigger' ? `<button type="button" class="btn-danger btn-sm" id="btn-del-node">Delete</button>` : ''}
        </div>
        <div class="field">
          <label for="ed-node-kind">Block Type</label>
          <select id="ed-node-kind" ${node.kind === 'trigger' ? 'disabled' : ''}>${kindOpts}</select>
        </div>
        <div class="field">
          <label for="ed-node-phase">Workflow Phase</label>
          <input type="text" id="ed-node-phase" value="${esc(node.phase || '')}">
        </div>
        <div class="field">
          <label for="ed-node-label">Display Label</label>
          <input type="text" id="ed-node-label" value="${esc(node.label || '')}">
        </div>
        <div class="field">
          <label for="ed-node-detail">Execution Instructions</label>
          <textarea id="ed-node-detail">${esc(node.detail || '')}</textarea>
        </div>
        <div class="form-grid-2">
          <div class="field">
            <label for="ed-node-out">Output Variable</label>
            <input type="text" id="ed-node-out" value="${esc(node.output_var || '')}" placeholder="e.g. ledger_df">
          </div>
          ${node.kind === 'merge' ? `<div class="field">
            <label for="ed-node-join">Join Policy</label>
            <select id="ed-node-join">
              <option value="all" ${node.join_policy !== 'any' ? 'selected' : ''}>ALL (Wait all)</option>
              <option value="any" ${node.join_policy === 'any' ? 'selected' : ''}>ANY (First ready)</option>
            </select>
          </div>` : `<div class="field">
            <label for="ed-node-tools">Tools (comma sep)</label>
            <input type="text" id="ed-node-tools" value="${esc((node.tools || []).join(', '))}" placeholder="bigquery_...">
          </div>`}
        </div>
        <button type="button" class="btn-action btn-sm" id="btn-apply-node" style="width:100%;">Apply Node Changes</button>

        <hr style="border:none;border-top:1px solid var(--border);margin:14px 0;">
        <h3>Connected Edges (${relatedEdges.length})</h3>
        ${relatedEdges.length ? relatedEdges.map(({ e, i }) => `<div class="edge-item">
          <span>${esc(e.from)} → ${esc(e.to)}${e.label ? ` [${esc(e.label)}]` : ''}</span>
          <button type="button" class="btn-ghost btn-sm" data-del-edge="${i}" aria-label="Remove edge" style="padding:2px 6px;">✕</button>
        </div>`).join('') : '<p style="font-size:12px;color:var(--text-dim);">No edges connected.</p>'}

        <hr style="border:none;border-top:1px solid var(--border);margin:14px 0;">
        <h3>Skill Metadata</h3>
        <div class="field">
          <label for="ed-skill-name">Slug (kebab-case)</label>
          <input type="text" id="ed-skill-name" value="${esc(s.name || s.id)}">
        </div>
        <div class="field">
          <label for="ed-skill-desc">Description</label>
          <textarea id="ed-skill-desc" style="min-height:60px;">${esc(s.description || '')}</textarea>
        </div>
        <button type="button" class="btn-secondary btn-sm" id="btn-apply-meta" style="width:100%;">Update Metadata</button>
      </div>`;
    }

    function renderMain() {
      const main = document.getElementById('main-view');
      if (!main) return;
      document.body.classList.toggle('studio-active', STATE.activeTab === 'studio');

      const s = getActiveSkill();
      if (!s) {
        safeSetHTML(main, `<div class="panel empty-state">
          <h2>Welcome to Google Cloud Skill Viewer &amp; Acyclic DAG Studio</h2>
          <p style="max-width:560px;margin:0 auto 18px;line-height:1.55;">
            Connect live skills from Google Cloud Agent Registry, Gemini Enterprise Skills Store, local folders, `.zip` bundles, or GitHub URLs — or author a brand-new Acyclic DAG workflow.
          </p>
          <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
            <button type="button" class="btn-action" id="btn-empty-connect">Connect Skill Sources</button>
            <button type="button" class="btn-secondary" id="btn-empty-new">+ Create Acyclic DAG</button>
          </div>
        </div>`);
        document.getElementById('btn-empty-connect')?.addEventListener('click', () => openSourcesDialog('agent_registry'));
        document.getElementById('btn-empty-new')?.addEventListener('click', () => openNewSkillDialog());
        return;
      }

      const dag = s.workflow.dag || validateDagAcyclicJS(s.workflow.nodes, s.workflow.edges);
      const st = overallStatus(s.compliance);
      const selNode = s.workflow.nodes.find(n => n.id === STATE.selectedNodeId) || null;

      let tabBody = '';
      if (STATE.activeTab === 'flow') {
        tabBody = `
          ${renderSimBannerHtml(s)}
          <div class="canvas-toolbar">
            <div class="legend-row">
              <span class="legend-item"><span class="legend-swatch" style="background:#1A73E8"></span>Trigger</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#0284C7"></span>Parallel Fan-Out</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#4F46E5"></span>Fan-In Merge</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#137333"></span>Tool / Script</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#7C3AED"></span>Sub-Skill</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#D97706"></span>IF Condition</span>
              <span class="legend-item"><span class="legend-swatch" style="background:#E37400"></span>Human Gate</span>
            </div>
            <div style="display:flex;gap:6px;align-items:center;">
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-out">−</button>
              <span style="font-size:12px;font-weight:600;min-width:42px;text-align:center;">${Math.round(STATE.zoom * 100)}%</span>
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-in">+</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-reset">Fit</button>
              <button type="button" class="btn-action btn-sm" id="btn-start-sim">▶ Simulate Dry-Run</button>
            </div>
          </div>
          <div class="svg-stage-wrap">
            <div class="svg-canvas-box">${renderFlowchartSVG(s.workflow, { skillId: s.id })}</div>
            ${renderInspectorHtml(selNode)}
          </div>`;
      } else if (STATE.activeTab === 'studio') {
        tabBody = `
          ${renderSimBannerHtml(s)}
          <div class="canvas-toolbar">
            <div style="display:flex;gap:7px;align-items:center;flex-wrap:wrap;">
              <span class="badge ${dag.is_acyclic ? 'pass' : 'fail'}">${dag.is_acyclic ? `Acyclic DAG Verified · ${dag.max_depth} Waves · ×${dag.max_parallelism} Parallel` : 'CYCLE DETECTED — Fix Required'}</span>
              <button type="button" class="btn-secondary btn-sm" id="btn-undo" ${(STATE.undoStacks[s.id] || []).length ? '' : 'disabled'}>↩ Undo</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-redo" ${(STATE.redoStacks[s.id] || []).length ? '' : 'disabled'}>↪ Redo</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-auto-layout">✨ Auto-Layout DAG</button>
              <button type="button" class="btn-action btn-sm" id="btn-start-sim">▶ Dry-Run</button>
            </div>
            <div style="display:flex;gap:6px;">
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-out">−</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-reset">${Math.round(STATE.zoom * 100)}%</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-zoom-in">+</button>
            </div>
          </div>
          <div class="studio-layout">
            ${renderStudioLeftPane(s)}
            <div class="svg-canvas-box" style="max-height:74vh;">${renderFlowchartSVG(s.workflow, { skillId: s.id })}</div>
            ${renderStudioRightInspector(s)}
          </div>`;
      } else if (STATE.activeTab === 'audit') {
        const wavesHtml = (dag.waves || []).map((wIds, i) => `
          <div class="wave-card">
            <div class="wave-card-title">Wave ${i} ${wIds.length >= 2 ? `· ×${wIds.length} Parallel` : ''}</div>
            <div style="display:flex;flex-wrap:wrap;gap:5px;">
              ${wIds.map(id => `<span class="badge neutral" style="font-family:monospace;">${esc(id)}</span>`).join('')}
            </div>
          </div>`).join('');
        tabBody = `
          <h3 style="margin:0 0 10px;font-size:14px;">Agent Registry &amp; Acyclic DAG Compliance Audit</h3>
          <div class="compliance-list" style="margin-bottom:20px;">
            ${(s.compliance || []).map(c => `<div class="compliance-row">
              <span class="badge ${c.status.toLowerCase()}">${esc(c.status)}</span>
              <span>${esc(c.rule)}</span>
            </div>`).join('')}
          </div>
          <h3 style="margin:0 0 10px;font-size:14px;">Topological Execution Waves (${(dag.waves || []).length})</h3>
          <div class="wave-grid" style="margin-bottom:20px;">${wavesHtml}</div>
          <div class="form-grid-2">
            <div>
              <h3 style="margin:0 0 8px;font-size:14px;">Bound MCP Tools &amp; Scripts (${s.workflow.tools.length})</h3>
              <div style="display:flex;flex-wrap:wrap;gap:6px;">
                ${s.workflow.tools.length ? s.workflow.tools.map(t => `<span class="badge pass" style="font-family:monospace;">${esc(t)}</span>`).join('') : '<span style="color:var(--text-dim);font-size:12.5px;">No external tools declared.</span>'}
              </div>
            </div>
            <div>
              <h3 style="margin:0 0 8px;font-size:14px;">Bundle Files (${(s.files || []).length})</h3>
              <div style="display:flex;flex-direction:column;gap:5px;">
                ${(s.files || []).map(f => `<div class="edge-item"><span>${esc(f.path)}</span><span style="color:var(--text-dim);">${f.size_bytes} B</span></div>`).join('')}
              </div>
            </div>
          </div>`;
      } else if (STATE.activeTab === 'deps') {
        tabBody = `
          <p style="margin:0 0 12px;font-size:13px;color:var(--text-muted);">
            Inter-skill delegation graph across all currently connected sources (Local, Agent Registry, Skills Store, Uploaded, GitHub). Click any skill card to inspect its DAG.
          </p>
          <div class="svg-canvas-box">${renderDependencySVG()}</div>`;
      } else if (STATE.activeTab === 'code') {
        tabBody = `
          <div class="form-grid-2">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <h3 style="margin:0;font-size:14px;">Mermaid Diagram Source</h3>
                <button type="button" class="btn-secondary btn-sm" id="btn-copy-mermaid">Copy Mermaid</button>
              </div>
              <div class="code-box">${esc(s.workflow.mermaid || '')}</div>
            </div>
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <h3 style="margin:0;font-size:14px;">SKILL.md (Pro-Code Bidirectional)</h3>
                <div style="display:flex;gap:6px;">
                  <button type="button" class="btn-secondary btn-sm" id="btn-copy-md">Copy SKILL.md</button>
                  <button type="button" class="btn-action btn-sm" id="btn-recompile-md">Compile → DAG</button>
                </div>
              </div>
              <textarea id="pro-code-md" class="code-box" style="width:100%;height:460px;resize:vertical;">${esc(s.full_skill_md || '')}</textarea>
            </div>
          </div>`;
      }

      const markup = `
        <div class="panel">
          <div class="header-top">
            <div>
              <h2 class="skill-heading">
                <code>/${esc(s.name || s.id)}</code>
                ${sourceMetaBadge(s)}
                <span class="badge ${st.toLowerCase()}">${st}</span>
                <span class="badge ${dag.is_acyclic ? 'pass' : 'fail'}">${dag.is_acyclic ? 'Acyclic DAG ✓' : 'Cycle Detected ✗'}</span>
              </h2>
              <p class="skill-desc">${esc(s.description || 'No description provided.')}</p>
              <div class="header-meta-row">
                <span class="urn-chip" title="${esc(s.urn || '')}">${esc(s.urn || '')}</span>
                <span class="badge neutral">Trigger: ${esc(s.trigger_type || 'manual')}${s.trigger_schedule ? ` (${esc(s.trigger_schedule)})` : ''}</span>
                <span class="badge neutral">Scan: ${esc(s.scan_state || 'OK')}</span>
              </div>
            </div>
            <div class="header-actions">
              <div class="seg-switch" role="tablist" aria-label="Workspace mode">
                <button type="button" class="${STATE.activeTab !== 'studio' ? 'active' : ''}" id="btn-mode-view">Explorer</button>
                <button type="button" class="${STATE.activeTab === 'studio' ? 'active' : ''}" id="btn-mode-studio">DAG Studio</button>
              </div>
              <button type="button" class="btn-secondary btn-sm" id="btn-dl-md">SKILL.md</button>
              <button type="button" class="btn-action btn-sm" id="btn-dl-zip">Export .zip</button>
              <button type="button" class="btn-secondary btn-sm" id="btn-dup-skill">Duplicate</button>
              ${CAPS.writable ? `<button type="button" class="btn-action btn-sm" id="btn-save-skill">Save</button>` : ''}
              ${CAPS.writable ? `<button type="button" class="btn-danger btn-sm" id="btn-del-skill">Delete</button>` : ''}
            </div>
          </div>
        </div>

        <div class="dag-kpi-row">
          <div class="dag-kpi"><div class="dag-kpi-label">DAG Status</div><div class="dag-kpi-val ${dag.is_acyclic ? 'ok' : 'bad'}">${dag.is_acyclic ? 'Acyclic ✓' : 'Cyclic ✗'}</div></div>
          <div class="dag-kpi"><div class="dag-kpi-label">Topological Waves</div><div class="dag-kpi-val">${dag.max_depth || 0} waves</div></div>
          <div class="dag-kpi"><div class="dag-kpi-label">Max Parallelism</div><div class="dag-kpi-val">×${dag.max_parallelism || 0}</div></div>
          <div class="dag-kpi"><div class="dag-kpi-label">Fan-In Merges</div><div class="dag-kpi-val">${(dag.fan_in_nodes || []).length}</div></div>
          <div class="dag-kpi"><div class="dag-kpi-label">Human Gates</div><div class="dag-kpi-val">${s.workflow.stats.hitl_gates || 0}</div></div>
          <div class="dag-kpi"><div class="dag-kpi-label">Tools &amp; Sub-Skills</div><div class="dag-kpi-val">${s.workflow.tools.length} · ${s.workflow.subskills.length}</div></div>
        </div>

        <div class="panel">
          <div class="tabs" role="tablist">
            <button type="button" class="tab-btn ${STATE.activeTab === 'flow' ? 'active' : ''}" data-tab="flow">Acyclic DAG Flow</button>
            <button type="button" class="tab-btn ${STATE.activeTab === 'studio' ? 'active' : ''}" data-tab="studio">Visual DAG Studio</button>
            <button type="button" class="tab-btn ${STATE.activeTab === 'audit' ? 'active' : ''}" data-tab="audit">Tools &amp; Compliance</button>
            <button type="button" class="tab-btn ${STATE.activeTab === 'deps' ? 'active' : ''}" data-tab="deps">Dependency Graph</button>
            <button type="button" class="tab-btn ${STATE.activeTab === 'code' ? 'active' : ''}" data-tab="code">Mermaid &amp; SKILL.md</button>
          </div>
          ${tabBody}
        </div>`;

      safeSetHTML(main, markup);
      wireMainEvents(main, s);
    }

    function wireMainEvents(main, s) {
      main.querySelectorAll('[data-tab]').forEach(btn => {
        btn.addEventListener('click', () => {
          STATE.activeTab = btn.dataset.tab;
          renderMain();
        });
      });
      document.getElementById('btn-mode-view')?.addEventListener('click', () => { STATE.activeTab = 'flow'; renderMain(); });
      document.getElementById('btn-mode-studio')?.addEventListener('click', () => { STATE.activeTab = 'studio'; renderMain(); });
      document.getElementById('btn-dl-md')?.addEventListener('click', () => downloadSkillMarkdown(s));
      document.getElementById('btn-dl-zip')?.addEventListener('click', () => downloadSkillZip(s));
      document.getElementById('btn-dup-skill')?.addEventListener('click', () => duplicateActiveSkill(s));
      document.getElementById('btn-save-skill')?.addEventListener('click', () => saveActiveSkill(s));
      document.getElementById('btn-del-skill')?.addEventListener('click', () => openDeleteDialog(s));

      // Zoom & Simulator
      document.getElementById('btn-zoom-in')?.addEventListener('click', () => { STATE.zoom = Math.min(1.6, +(STATE.zoom + 0.15).toFixed(2)); renderMain(); });
      document.getElementById('btn-zoom-out')?.addEventListener('click', () => { STATE.zoom = Math.max(0.55, +(STATE.zoom - 0.15).toFixed(2)); renderMain(); });
      document.getElementById('btn-zoom-reset')?.addEventListener('click', () => { STATE.zoom = 1; renderMain(); });
      document.getElementById('btn-start-sim')?.addEventListener('click', () => startSimulation(s));
      document.getElementById('btn-sim-stop')?.addEventListener('click', () => stopSimulation());
      document.getElementById('btn-sim-next')?.addEventListener('click', () => advanceSimulation(s));
      document.getElementById('btn-sim-approve')?.addEventListener('click', () => advanceSimulation(s, 'approve'));
      document.getElementById('btn-sim-reject')?.addEventListener('click', () => advanceSimulation(s, 'reject'));
      main.querySelectorAll('[data-sim-branch]').forEach(b => {
        b.addEventListener('click', () => advanceSimulation(s, b.dataset.simBranch));
      });

      // SVG Node selection
      main.querySelectorAll('.flow-node').forEach(g => {
        g.addEventListener('click', () => {
          main.querySelectorAll('.flow-node.selected').forEach(x => x.classList.remove('selected'));
          g.classList.add('selected');
          STATE.selectedNodeId = g.dataset.nodeId;
          renderMain();
        });
      });

      // Dependency Graph navigation
      main.querySelectorAll('.dep-node').forEach(g => {
        g.addEventListener('click', () => {
          const targetId = g.dataset.depId;
          if (CATALOG.some(c => c.id === targetId)) {
            STATE.activeId = targetId;
            STATE.activeTab = 'flow';
            STATE.selectedNodeId = null;
            renderAll();
          }
        });
      });

      // Studio Palette & Edge Wiring
      main.querySelectorAll('[data-add-kind]').forEach(btn => {
        btn.addEventListener('click', () => addNodeToSkill(s, btn.dataset.addKind));
      });
      document.getElementById('btn-undo')?.addEventListener('click', () => undoSkill(s));
      document.getElementById('btn-redo')?.addEventListener('click', () => redoSkill(s));
      document.getElementById('btn-auto-layout')?.addEventListener('click', () => {
        delete STATE.customPos[s.id];
        showToast('info', 'Recomputed topological wave layout');
        renderMain();
      });
      document.getElementById('btn-wire-edge')?.addEventListener('click', () => {
        const fromId = document.getElementById('edge-from')?.value;
        const toId = document.getElementById('edge-to')?.value;
        const lbl = document.getElementById('edge-label')?.value || '';
        addEdgeWithCycleGuard(s, fromId, toId, lbl);
      });
      document.getElementById('btn-test-cycle')?.addEventListener('click', () => {
        const dag = s.workflow.dag || validateDagAcyclicJS(s.workflow.nodes, s.workflow.edges);
        const last = dag.sinks && dag.sinks.length ? dag.sinks[0] : (s.workflow.nodes[s.workflow.nodes.length - 1]?.id);
        const firstNonTrig = (dag.topo_order || []).find(id => id !== 'TRIG') || 'TRIG';
        if (last && firstNonTrig) {
          addEdgeWithCycleGuard(s, last, firstNonTrig, 'CYCLE_TEST');
        }
      });

      // Node & Metadata Editor
      document.getElementById('btn-apply-node')?.addEventListener('click', () => {
        const node = s.workflow.nodes.find(n => n.id === STATE.selectedNodeId) || s.workflow.nodes[0];
        if (!node) return;
        pushUndoSnapshot(s);
        const kindSel = document.getElementById('ed-node-kind');
        if (kindSel && node.kind !== 'trigger') node.kind = kindSel.value;
        node.phase = document.getElementById('ed-node-phase')?.value.trim() || node.phase;
        node.label = document.getElementById('ed-node-label')?.value.trim() || node.label;
        node.detail = document.getElementById('ed-node-detail')?.value.trim() || node.label;
        node.output_var = document.getElementById('ed-node-out')?.value.trim() || '';
        const joinSel = document.getElementById('ed-node-join');
        if (joinSel) node.join_policy = joinSel.value;
        const toolsInp = document.getElementById('ed-node-tools');
        if (toolsInp) node.tools = toolsInp.value.split(',').map(x => x.trim()).filter(Boolean);
        recomputeSkillDerived(s);
        showToast('ok', `Updated node [${node.id}]`);
        renderAll();
      });
      document.getElementById('btn-del-node')?.addEventListener('click', () => {
        const node = s.workflow.nodes.find(n => n.id === STATE.selectedNodeId);
        if (node) removeNodeFromSkill(s, node.id);
      });
      main.querySelectorAll('[data-del-edge]').forEach(btn => {
        btn.addEventListener('click', () => removeEdgeFromSkill(s, Number(btn.dataset.delEdge)));
      });
      document.getElementById('btn-apply-meta')?.addEventListener('click', () => {
        const newName = (document.getElementById('ed-skill-name')?.value || '').trim().toLowerCase();
        const newDesc = (document.getElementById('ed-skill-desc')?.value || '').trim();
        if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(newName)) {
          showToast('err', 'Skill slug must be kebab-case (a-z, 0-9, hyphens).');
          return;
        }
        pushUndoSnapshot(s);
        s.name = newName;
        s.description = newDesc;
        const trig = s.workflow.nodes.find(n => n.kind === 'trigger');
        if (trig) trig.label = '/' + newName;
        recomputeSkillDerived(s);
        showToast('ok', `Updated metadata for /${newName}`);
        renderAll();
      });

      // Code & Honest Clipboard Feedback
      document.getElementById('btn-copy-mermaid')?.addEventListener('click', () => {
        const btn = document.getElementById('btn-copy-mermaid');
        navigator.clipboard.writeText(s.workflow.mermaid).then(
          () => { if (btn) btn.textContent = 'Copied!'; showToast('ok', 'Mermaid diagram copied to clipboard'); setTimeout(() => { if (btn) btn.textContent = 'Copy Mermaid'; }, 1800); },
          () => { showToast('err', 'Clipboard copy denied by browser'); }
        );
      });
      document.getElementById('btn-copy-md')?.addEventListener('click', () => {
        const raw = document.getElementById('pro-code-md')?.value || s.full_skill_md || '';
        navigator.clipboard.writeText(raw).then(
          () => showToast('ok', 'SKILL.md copied to clipboard'),
          () => showToast('err', 'Clipboard copy denied by browser')
        );
      });
      document.getElementById('btn-recompile-md')?.addEventListener('click', () => {
        const raw = document.getElementById('pro-code-md')?.value || '';
        compileAndApplyRawMarkdown(raw, s);
      });
    }

    /* ========= Dialogs (New DAG, Connect Sources Hub, Delete) ========= */
    function renderTemplateCards() {
      const box = document.getElementById('template-grid');
      if (!box) return;
      safeSetHTML(box, TEMPLATES.map(t => `
        <div class="template-card ${STATE.newTemplateKey === t.key ? 'selected' : ''}" data-tpl="${t.key}">
          <strong>${esc(t.title)}</strong>
          <p>${esc(t.desc)}</p>
        </div>`).join(''));
      box.querySelectorAll('[data-tpl]').forEach(el => {
        el.addEventListener('click', () => {
          STATE.newTemplateKey = el.dataset.tpl;
          renderTemplateCards();
        });
      });
    }

    function openNewSkillDialog() {
      renderTemplateCards();
      const dlg = document.getElementById('dlg-new-skill');
      document.getElementById('form-new-skill')?.reset();
      dlg?.showModal();
    }

    function selectConnTab(tabKey) {
      STATE.activeConnTab = tabKey;
      document.querySelectorAll('.conn-tab').forEach(b => b.classList.toggle('active', b.dataset.connTab === tabKey));
      document.querySelectorAll('.conn-panel').forEach(p => p.classList.toggle('active', p.dataset.connPanel === tabKey));
    }

    function openSourcesDialog(initialTab = 'agent_registry') {
      const defs = CAPS.defaults || {};
      const arProj = document.getElementById('conn-ar-project');
      const arLoc = document.getElementById('conn-ar-location');
      const stProj = document.getElementById('conn-store-project');
      const stEng = document.getElementById('conn-store-engine');
      const locDir = document.getElementById('conn-local-dir');
      if (arProj && !arProj.value) arProj.value = defs.project || 'sobi-1';
      if (arLoc && !arLoc.value) arLoc.value = defs.location || 'global';
      if (stProj && !stProj.value) stProj.value = defs.project || 'sobi-1';
      if (stEng && !stEng.value) stEng.value = defs.engine_id || 'global-gemini-enterprise';
      if (locDir && !locDir.value) locDir.value = defs.skills_dir || '';
      selectConnTab(initialTab);
      document.getElementById('dlg-sources')?.showModal();
    }

    function openDeleteDialog(s) {
      STATE.pendingDeleteId = s.id;
      const txt = document.getElementById('delete-confirm-text');
      if (txt) txt.textContent = `Permanently delete skill /${s.name || s.id} and its paired .zip archive from local disk?`;
      document.getElementById('dlg-delete-skill')?.showModal();
    }

    function wireDialogsAndGlobalDnD() {
      // Safari closedBy="any" fallback (`modern-web-guidance`)
      const supportsClosedBy = 'closedBy' in HTMLDialogElement.prototype;
      document.querySelectorAll('dialog').forEach(dlg => {
        if (!supportsClosedBy && dlg.getAttribute('closedby') === 'any') {
          dlg.addEventListener('click', (ev) => { if (ev.target === dlg) dlg.close(); });
        }
      });
      document.querySelectorAll('[data-close-dialog]').forEach(btn => {
        btn.addEventListener('click', () => document.getElementById(btn.dataset.closeDialog)?.close());
      });

      // Deferred validation fallback class for older browsers
      document.querySelectorAll('input[required], textarea[required]').forEach(el => {
        el.addEventListener('blur', () => {
          el.classList.toggle('user-invalid-fallback', !el.checkValidity());
        });
      });

      // Topbar buttons
      document.getElementById('btn-connect-sources')?.addEventListener('click', () => openSourcesDialog('agent_registry'));
      document.getElementById('btn-source-status')?.addEventListener('click', () => openSourcesDialog('agent_registry'));
      document.getElementById('btn-quick-upload')?.addEventListener('click', () => openSourcesDialog('upload'));
      document.getElementById('btn-new-skill')?.addEventListener('click', () => openNewSkillDialog());

      // Sidebar search
      document.getElementById('search-input')?.addEventListener('input', (ev) => {
        STATE.searchQuery = ev.target.value;
        renderSidebar();
      });

      // Connector Hub tabs & Skills Store cards
      document.querySelectorAll('.conn-tab').forEach(btn => {
        btn.addEventListener('click', () => selectConnTab(btn.dataset.connTab));
      });
      document.querySelectorAll('[data-store-cat]').forEach(card => {
        card.addEventListener('click', () => {
          STATE.storeCatalogKey = card.dataset.storeCat;
          document.querySelectorAll('[data-store-cat]').forEach(c => c.classList.toggle('selected', c.dataset.storeCat === STATE.storeCatalogKey));
          const engWrap = document.getElementById('conn-store-engine-wrap');
          if (engWrap) engWrap.style.display = STATE.storeCatalogKey === 'gemini_engine' ? 'block' : 'none';
        });
      });

      // Connect: Agent Registry
      document.getElementById('form-conn-ar')?.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const btn = document.getElementById('btn-submit-ar');
        const statusEl = document.getElementById('conn-status-msg');
        if (btn) btn.disabled = true;
        if (statusEl) statusEl.textContent = 'Connecting to Google Cloud Agent Registry…';
        try {
          const payload = {
            source: 'agent_registry',
            project: document.getElementById('conn-ar-project').value.trim(),
            location: document.getElementById('conn-ar-location').value.trim() || 'global',
            scope: document.getElementById('conn-ar-scope').value,
            query: document.getElementById('conn-ar-query').value.trim(),
            limit: Number(document.getElementById('conn-ar-limit').value || 16),
          };
          const mode = document.getElementById('conn-ar-mode').value;
          const res = await fetch('/api/sources/connect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
          mergeSkillsIntoWorkspace(data.skills, mode);
          const cc = data.catalog_counts || {};
          showToast('ok', `Connected to Agent Registry: loaded ${data.skills.length} skill(s) (Project catalog: ${cc.private || 0} private · ${cc.gemini_enterprise || 0} GE Store · ${cc.google_cloud || 0} GCP)`);
          document.getElementById('dlg-sources')?.close();
        } catch (err) {
          showToast('err', `Agent Registry connection failed: ${err.message}`);
          if (statusEl) statusEl.textContent = err.message;
        } finally {
          if (btn) btn.disabled = false;
        }
      });

      // Connect: Skills Store
      document.getElementById('form-conn-store')?.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const btn = document.getElementById('btn-submit-store');
        const statusEl = document.getElementById('conn-status-msg');
        if (btn) btn.disabled = true;
        if (statusEl) statusEl.textContent = 'Fetching curated catalog from Skills Store…';
        try {
          const payload = {
            source: 'skills_store',
            catalog: STATE.storeCatalogKey,
            project: document.getElementById('conn-store-project').value.trim(),
            location: 'global',
            engine_id: document.getElementById('conn-store-engine').value.trim() || 'global-gemini-enterprise',
            query: document.getElementById('conn-store-query').value.trim(),
            limit: Number(document.getElementById('conn-store-limit').value || 16),
          };
          const mode = document.getElementById('conn-store-mode').value;
          const res = await fetch('/api/sources/connect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
          mergeSkillsIntoWorkspace(data.skills, mode);
          showToast('ok', `Connected to ${data.source_label}: loaded ${data.skills.length} of ${data.matched_total} matching skill(s)`);
          document.getElementById('dlg-sources')?.close();
        } catch (err) {
          showToast('err', `Skills Store connection failed: ${err.message}`);
          if (statusEl) statusEl.textContent = err.message;
        } finally {
          if (btn) btn.disabled = false;
        }
      });

      // Connect: Local Server Path + Browser Folder Picker
      document.getElementById('form-conn-local')?.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        try {
          const dir = document.getElementById('conn-local-dir').value.trim();
          const mode = document.getElementById('conn-local-mode').value;
          const res = await fetch('/api/sources/connect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ source: 'local', skills_dir: dir, limit: 100 }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
          mergeSkillsIntoWorkspace(data.skills, mode);
          showToast('ok', `Loaded ${data.skills.length} skill(s) from ${data.source_label}`);
          document.getElementById('dlg-sources')?.close();
        } catch (err) {
          showToast('err', `Local folder load failed: ${err.message}`);
        }
      });
      document.getElementById('browser-folder-input')?.addEventListener('change', (ev) => {
        handleDroppedOrSelectedFiles(ev.target.files);
      });

      // Upload Dropzone + Raw SKILL.md paste
      const dz = document.getElementById('upload-dropzone');
      const fileInp = document.getElementById('upload-file-input');
      dz?.addEventListener('click', () => fileInp?.click());
      dz?.addEventListener('dragover', (e) => { e.preventDefault(); dz.classList.add('dragover'); });
      dz?.addEventListener('dragleave', () => dz.classList.remove('dragover'));
      dz?.addEventListener('drop', (e) => {
        e.preventDefault();
        dz.classList.remove('dragover');
        handleDroppedOrSelectedFiles(e.dataTransfer.files);
      });
      fileInp?.addEventListener('change', (e) => handleDroppedOrSelectedFiles(e.target.files));
      document.getElementById('form-upload-md')?.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const raw = document.getElementById('upload-raw-md').value;
        await compileAndApplyRawMarkdown(raw, null, 'pasted-SKILL.md');
        document.getElementById('dlg-sources')?.close();
      });

      // Connect: GitHub / HTTPS URL
      document.getElementById('form-conn-url')?.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const btn = document.getElementById('btn-submit-url');
        if (btn) btn.disabled = true;
        try {
          const url = document.getElementById('conn-url-input').value.trim();
          const res = await fetch('/api/import/url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
          mergeSkillsIntoWorkspace(data.skills, 'merge');
          showToast('ok', `Imported ${data.count} skill(s) from URL`);
          document.getElementById('dlg-sources')?.close();
        } catch (err) {
          showToast('err', `URL import failed: ${err.message}`);
        } finally {
          if (btn) btn.disabled = false;
        }
      });

      // Create New Skill Form
      document.getElementById('form-new-skill')?.addEventListener('submit', (ev) => {
        ev.preventDefault();
        const slug = document.getElementById('new-skill-slug').value.trim().toLowerCase();
        const desc = document.getElementById('new-skill-desc').value.trim();
        const tpl = TEMPLATES.find(t => t.key === STATE.newTemplateKey) || TEMPLATES[0];
        const built = tpl.build(slug, desc);
        const newSkill = {
          id: slug,
          urn: `urn:skill:studio:draft:${slug}`,
          name: slug,
          description: desc,
          license: 'Apache-2.0',
          state: 'STATE_ACTIVE',
          scan_state: 'STUDIO_DRAFT',
          source_type: 'local',
          source_label: 'Studio Draft',
          metadata: { owner: 'enterprise-workflow', version: '1.0.0', workflow_mode: 'dag' },
          allowed_tools: [],
          trigger_type: built.trigger_type || 'manual',
          trigger_schedule: built.trigger_schedule || '',
          trigger_event: '',
          input_variables: built.input_variables || [],
          files: [{ path: 'SKILL.md', size_bytes: 0 }],
          extra_files: [],
          workflow: { nodes: built.nodes, edges: built.edges, tools: [], subskills: [], stats: {} },
          compliance: [],
          raw_markdown: '',
          full_skill_md: '',
        };
        recomputeSkillDerived(newSkill);
        CATALOG.unshift(newSkill);
        STATE.activeId = slug;
        STATE.activeTab = 'studio';
        STATE.selectedNodeId = built.nodes[1]?.id || 'TRIG';
        STATE.dirtyIds.add(slug);
        document.getElementById('dlg-new-skill')?.close();
        showToast('ok', `Created Acyclic DAG /${slug} in Studio`);
        renderAll();
      });

      // Delete Dialog
      document.getElementById('dlg-delete-skill')?.addEventListener('close', async (ev) => {
        if (ev.target.returnValue !== 'confirm' || !STATE.pendingDeleteId) return;
        const slug = STATE.pendingDeleteId;
        STATE.pendingDeleteId = null;
        try {
          const res = await fetch(`/api/skill/${encodeURIComponent(slug)}`, { method: 'DELETE' });
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          CATALOG = CATALOG.filter(c => c.id !== slug);
          STATE.activeId = CATALOG.length ? CATALOG[0].id : null;
          showToast('info', `Deleted /${slug}`);
          renderAll();
        } catch (err) {
          showToast('err', `Delete failed: ${err.message}`);
        }
      });

      // Global Drag & Drop Overlay
      const overlay = document.getElementById('global-drop-overlay');
      let dragDepth = 0;
      window.addEventListener('dragenter', (e) => {
        if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) {
          dragDepth++;
          overlay?.classList.add('visible');
        }
      });
      window.addEventListener('dragleave', () => {
        dragDepth = Math.max(0, dragDepth - 1);
        if (dragDepth === 0) overlay?.classList.remove('visible');
      });
      window.addEventListener('dragover', (e) => e.preventDefault());
      window.addEventListener('drop', (e) => {
        e.preventDefault();
        dragDepth = 0;
        overlay?.classList.remove('visible');
        if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
          handleDroppedOrSelectedFiles(e.dataTransfer.files);
        }
      });

      // Keyboard Undo/Redo
      window.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z' && STATE.activeTab === 'studio') {
          const tag = (document.activeElement?.tagName || '').toLowerCase();
          if (tag === 'input' || tag === 'textarea') return;
          const s = getActiveSkill();
          if (!s) return;
          e.preventDefault();
          if (e.shiftKey) redoSkill(s);
          else undoSkill(s);
        }
      });
    }

    function renderAll() {
      updateTopbarSummary();
      renderSidebar();
      renderMain();
    }

    initThemeToggle();
    wireDialogsAndGlobalDnD();
    renderAll();
  })();
"""
