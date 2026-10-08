(function () {
  'use strict';

  function createModel(data) {
    const byId = new Map(data.nodes.map(node => [node.id, node]));
    const children = new Map(data.nodes.map(node => [node.id, []]));
    data.nodes.forEach(node => { if (node.parent) children.get(node.parent).push(node); });
    const root = data.nodes.find(node => node.parent === null);
    function ancestors(id) {
      const result = [];
      let current = byId.get(id);
      while (current && current.parent) {
        current = byId.get(current.parent);
        result.unshift(current);
      }
      return result;
    }
    function search(query, filter, pins) {
      const needle = query.trim().toLocaleLowerCase();
      const matches = new Set();
      for (const node of data.nodes) {
        const haystack = [node.title, node.rule, node.entryCondition || '', node.revisitWhen || '', node.observed, node.limits,
          node.next, node.description, ...(node.tags || []),
          ...(node.evidence || []).flatMap(item => [item.label, item.path])]
          .join(' ').toLocaleLowerCase();
        const statusMatch = filter === 'all' ||
          (filter === 'unresolved' && !['observed', 'excluded'].includes(node.status)) ||
          (filter === 'stopped' && ['excluded', 'inconclusive', 'deferred'].includes(node.status)) ||
          (['excluded', 'inconclusive', 'calibration'].includes(filter) && node.status === filter) ||
          (filter === 'focus' && node.focus === true) ||
          (filter === 'bookmarked' && pins.has(node.id));
        if (statusMatch && (!needle || haystack.includes(needle))) matches.add(node.id);
      }
      const visible = new Set(matches);
      for (const id of matches) ancestors(id).forEach(node => visible.add(node.id));
      return { matches, visible };
    }
    function path(id) {
      return [...ancestors(id), byId.get(id)].filter(node => node && node.kind !== 'root');
    }
    function step(id) {
      return new Set([...ancestors(id), byId.get(id), ...(children.get(id) || [])]
        .filter(Boolean).map(node => node.id));
    }
    function childGroups(id) {
      const definitions = {
        routes: { label: 'Decision properties', kinds: ['route'] },
        requirements: { label: 'Properties and validation gates', kinds: ['property', 'gate'] },
        methods: { label: 'Methods and hypotheses', kinds: ['method'] },
        tests: { label: 'Bounded tests', kinds: ['test'] },
        other: { label: 'Other branches', kinds: [] }
      };
      const knownKinds = new Set(Object.values(definitions).flatMap(definition => definition.kinds));
      return Object.entries(definitions).map(([key, definition]) => ({
        key, label: definition.label,
        nodes: (children.get(id) || []).filter(node => key === 'other'
          ? !knownKinds.has(node.kind) : definition.kinds.includes(node.kind))
      })).filter(group => group.nodes.length);
    }
    function subtreeSummary(id) {
      const descendants = [];
      function collect(parentId) {
        for (const child of children.get(parentId) || []) {
          descendants.push(child);
          collect(child.id);
        }
      }
      collect(id);
      return {
        count: descendants.length,
        statuses: Object.fromEntries(Object.keys(data.statuses).map(status =>
          [status, descendants.filter(node => node.status === status).length])),
        shortlist: descendants.filter(node => node.focus === true)
      };
    }
    function coverage() {
      return data.nodes.filter(node => node.kind === 'route').map(route => {
        const members = data.nodes.filter(node => ancestors(node.id).some(parent => parent.id === route.id));
        return { route, count: members.length,
          statuses: Object.fromEntries(Object.keys(data.statuses).map(status =>
            [status, members.filter(node => node.status === status).length])),
          excluded: members.filter(node => node.status === 'excluded').length,
          inconclusive: members.filter(node => node.status === 'inconclusive').length,
          shortlist: members.filter(node => node.focus === true) };
      });
    }
    return { byId, children, root, ancestors, search, path, step, childGroups, subtreeSummary, coverage };
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = { createModel };
  if (typeof document === 'undefined') return;

  const data = JSON.parse(document.getElementById('research-data').textContent);
  const model = createModel(data);
  const $ = id => document.getElementById(id);
  const kinds = { root: 'Research objective', route: 'Decision property',
    property: 'Required property', method: 'Method / hypothesis', test: 'Bounded test', gate: 'Validation gate' };
  const followWhen = node => node.entryCondition.replace(/^Follow when\s+/i, '');
  const symbols = { root: '◉', route: '◇', property: '◇', method: '○', test: '□', gate: '◇' };
  const storageKey = 'noita-eye-research-pins-v1';
  let pins;
  try { pins = new Set(JSON.parse(localStorage.getItem(storageKey) || '[]').filter(id => model.byId.has(id))); }
  catch (_) { pins = new Set(); }
  let selected = model.byId.has(location.hash.slice(1)) ? location.hash.slice(1) : model.root.id;
  let guided = true;
  const expanded = new Set([model.root.id, ...model.ancestors(selected).map(node => node.id)]);
  const filteredCollapsed = new Set();

  function element(tag, className, text) {
    const result = document.createElement(tag);
    if (className) result.className = className;
    if (text !== undefined) result.textContent = text;
    return result;
  }
  function statusBadge(status) {
    return element('span', 'status ' + status, data.statuses[status].label);
  }
  function renderTree() {
    const scroll = $('tree').scrollTop;
    const filtered = $('search').value.trim() !== '' || $('status-filter').value !== 'all';
    const result = model.search($('search').value, $('status-filter').value, pins);
    const visible = guided && !filtered ? model.step(selected) : result.visible;
    $('guided-view').setAttribute('aria-pressed', String(guided));
    $('full-view').setAttribute('aria-pressed', String(!guided));
    function branch(node) {
      if (!visible.has(node.id)) return null;
      const li = element('li');
      const row = element('div', 'node-row');
      const kids = model.children.get(node.id).filter(child => visible.has(child.id));
      const isOpen = filtered ? !filteredCollapsed.has(node.id) : guided || expanded.has(node.id);
      if (kids.length && (!guided || filtered)) {
        const toggle = element('button', 'expander', isOpen ? '−' : '+');
        toggle.type = 'button';
        toggle.setAttribute('aria-expanded', String(isOpen));
        toggle.setAttribute('aria-controls', 'child-list-' + node.id);
        toggle.setAttribute('aria-label', (isOpen ? 'Collapse ' : 'Expand ') + node.title);
        toggle.dataset.toggle = node.id;
        toggle.addEventListener('click', () => {
          if (filtered) {
            if (filteredCollapsed.has(node.id)) filteredCollapsed.delete(node.id);
            else filteredCollapsed.add(node.id);
          } else if (expanded.has(node.id)) expanded.delete(node.id);
          else expanded.add(node.id);
          renderTree();
          $('tree').querySelector('[data-toggle="' + node.id + '"]')?.focus({ preventScroll: true });
        });
        row.append(toggle);
      } else row.append(element('span', 'expander-space'));
      const button = element('button', 'node-button' + (node.id === selected ? ' selected' : '') + (pins.has(node.id) ? ' node-pinned' : ''));
      button.type = 'button';
      button.dataset.node = node.id;
      button.setAttribute('aria-controls', 'details');
      button.setAttribute('aria-pressed', String(node.id === selected));
      button.append(element('div', 'node-type', (node.branch || kinds[node.kind]) + (node.focus ? ' · SHORTLIST' : '')));
      const top = element('div', 'node-top');
      const title = element('span', 'node-title');
      const symbol = element('span', 'node-symbol', symbols[node.kind]);
      symbol.setAttribute('aria-hidden', 'true');
      title.append(symbol, document.createTextNode(node.title));
      top.append(title, statusBadge(node.status));
      button.append(top, element('span', 'node-rule', node.rule));
      if ($('status-filter').value === 'stopped' && node.revisitWhen) {
        button.append(element('span', 'node-revisit', 'Revisit only when: ' + node.revisitWhen));
      }
      button.addEventListener('click', () => select(node.id, true));
      row.append(button); li.append(row);
      if (kids.length) {
        const ul = element('ul', 'children');
        ul.id = 'child-list-' + node.id;
        ul.hidden = !isOpen;
        if (isOpen) kids.forEach(child => { const item = branch(child); if (item) ul.append(item); });
        li.append(ul);
      }
      return li;
    }
    const list = element('ul');
    const root = branch(model.root);
    if (root) list.append(root);
    $('tree').replaceChildren(list);
    $('tree').scrollTop = scroll;
    $('empty-state').hidden = result.matches.size !== 0;
    $('selection-filter-notice').hidden = !filtered || result.visible.has(selected);
    $('filter-count').textContent = filtered ? result.matches.size + ' matching nodes across the full tree · parent paths retained' : guided
      ? model.children.get(selected).length + ' next choices · your path stays visible · conditions still need evidence'
      : 'All branches available. The details panel stacks the rules along your branch.';
  }
  function renderDetails() {
    const node = model.byId.get(selected);
    const crumbs = document.createDocumentFragment();
    model.ancestors(selected).forEach(parent => {
      const button = element('button', '', parent.title);
      button.type = 'button'; button.addEventListener('click', () => select(parent.id, true));
      crumbs.append(button, element('span', '', '›'));
    });
    crumbs.append(document.createTextNode(node.title));
    $('breadcrumb').replaceChildren(crumbs);
    $('detail-kind').textContent = kinds[node.kind];
    $('detail-status').className = 'status ' + node.status;
    $('detail-status').textContent = data.statuses[node.status].label;
    $('detail-action').textContent = data.statuses[node.status].action;
    $('alternative-actions').hidden = node.parent === null;
    $('compare-parent').textContent = node.parent === model.root.id ? 'Compare other properties' : 'Compare variants in parent branch';
    $('compare-routes').hidden = node.parent === model.root.id;
    $('outcome-guide').hidden = node.kind === 'root' || node.kind === 'route';
    $('entry-panel').hidden = node.kind === 'root';
    $('detail-entry').textContent = node.entryCondition ? followWhen(node) : '';
    $('selection-announcement').textContent = 'Selected: ' + node.title + '. ' + data.statuses[node.status].label + '. Details and evidence updated.';
    for (const [target, field] of [['detail-title', 'title'], ['detail-description', 'description'],
      ['detail-rule', 'rule'], ['detail-observed', 'observed'], ['detail-limits', 'limits'], ['detail-next', 'next']]) {
      $(target).textContent = node[field] || '';
    }
    const path = document.createDocumentFragment();
    model.path(selected).forEach(step => {
      const li = element('li');
      const button = element('button', 'path-link', step.title);
      button.type = 'button';
      button.addEventListener('click', () => navigate(step.id));
      li.append(element('span', 'path-kind', kinds[step.kind]), button,
        statusBadge(step.status), element('p', '', step.rule),
        element('p', 'follow-when', 'Follow when: ' + followWhen(step)));
      path.append(li);
    });
    $('rule-path').replaceChildren(path);
    $('rule-path-panel').hidden = node.kind === 'root';
    $('revisit-panel').hidden = !node.revisitWhen;
    $('detail-revisit').textContent = node.revisitWhen || '';
    const revisit = document.createDocumentFragment();
    (node.revisitVia || []).forEach(id => {
      const li = element('li');
      const button = element('button', 'path-link', model.byId.get(id).title);
      button.type = 'button'; button.dataset.revisit = id;
      button.addEventListener('click', () => navigate(id));
      li.append(button); revisit.append(li);
    });
    $('revisit-links').replaceChildren(revisit);
    const options = document.createDocumentFragment();
    model.childGroups(selected).forEach(group => {
      const groupItem = element('li', 'child-kind-group');
      groupItem.dataset.group = group.key;
      groupItem.append(element('h4', 'child-kind-heading', group.label + ' (' + group.nodes.length + ')'));
      const groupList = element('ul', 'child-kind-list');
      group.nodes.forEach(child => {
        const li = element('li');
        const button = element('button', 'child-option');
        button.type = 'button';
        button.dataset.child = child.id;
        button.append(element('span', 'kind-label', kinds[child.kind]),
          element('span', '', child.title), statusBadge(child.status),
          element('span', 'child-rule', child.rule),
          element('span', 'follow-when', 'Follow when: ' + followWhen(child)));
        button.addEventListener('click', () => navigate(child.id));
        li.append(button); groupList.append(li);
      });
      groupItem.append(groupList); options.append(groupItem);
    });
    $('child-options').replaceChildren(options);
    $('child-options-panel').hidden = model.children.get(selected).length === 0;
    const subtree = model.subtreeSummary(selected);
    $('subtree-progress').hidden = subtree.count === 0;
    $('subtree-entry-count').textContent = subtree.count + ' descendant ledger entries';
    const subtreeStatuses = document.createDocumentFragment();
    Object.entries(subtree.statuses).filter(([, count]) => count > 0).forEach(([status, count]) => {
      const term = element('dt'); term.append(statusBadge(status));
      subtreeStatuses.append(term, element('dd', '', String(count)));
    });
    $('subtree-status-counts').replaceChildren(subtreeStatuses);
    $('subtree-shortlist-panel').hidden = subtree.shortlist.length === 0;
    const shortlist = document.createDocumentFragment();
    subtree.shortlist.forEach(item => {
      const li = element('li');
      const button = element('button', 'path-link subtree-shortlist-link', item.title);
      button.type = 'button'; button.dataset.shortlist = item.id;
      button.addEventListener('click', () => navigate(item.id));
      li.append(element('span', 'kind-label', kinds[item.kind]), button, statusBadge(item.status));
      shortlist.append(li);
    });
    $('subtree-shortlist').replaceChildren(shortlist);
    const related = document.createDocumentFragment();
    (node.related || []).forEach(link => {
      const li = element('li');
      const button = element('button', 'path-link', link.label);
      button.type = 'button'; button.dataset.related = link.id;
      button.addEventListener('click', () => navigate(link.id));
      li.append(button); related.append(li);
    });
    $('related-branches').replaceChildren(related);
    $('related-panel').hidden = !node.related?.length;
    const evidence = document.createDocumentFragment();
    (node.evidence || []).forEach(item => {
      const li = element('li'); const link = element('a', '', item.label);
      link.href = item.path; link.target = '_blank'; link.rel = 'noopener';
      li.append(link); evidence.append(li);
    });
    $('detail-evidence').replaceChildren(evidence);
    $('no-evidence').hidden = Boolean(node.evidence?.length);
    $('pin').setAttribute('aria-pressed', String(pins.has(node.id)));
    $('pin').textContent = pins.has(node.id) ? 'Unpin next test' : 'Pin next test';
    $('action-message').textContent = '';
  }
  function select(id, restoreFocus = false) {
    if (!model.byId.has(id)) return;
    selected = id;
    model.ancestors(id).forEach(node => expanded.add(node.id));
    try { history.replaceState(null, '', '#' + id); } catch (_) { /* file URLs may restrict history */ }
    renderTree(); renderDetails();
    if (restoreFocus) $('tree').querySelector('[data-node="' + id + '"]')?.focus({ preventScroll: true });
  }
  function navigate(id) {
    $('search').value = ''; $('status-filter').value = 'all';
    filteredCollapsed.clear();
    select(id, true);
    $('tree').querySelector('[data-node="' + id + '"]')?.scrollIntoView?.({ block: 'nearest' });
  }
  $('search').addEventListener('input', () => { filteredCollapsed.clear(); renderTree(); });
  $('status-filter').addEventListener('change', () => { filteredCollapsed.clear(); renderTree(); });
  $('review-stopped').addEventListener('click', () => {
    $('search').value = ''; $('status-filter').value = 'stopped';
    filteredCollapsed.clear(); renderTree();
    $('status-filter').focus();
    $('tree').scrollIntoView?.({ block: 'start' });
  });
  $('reveal-selected').addEventListener('click', () => navigate(selected));
  $('compare-parent').addEventListener('click', () => {
    const parent = model.byId.get(selected).parent;
    if (parent) navigate(parent);
  });
  $('compare-routes').addEventListener('click', () => navigate(model.root.id));
  $('guided-view').addEventListener('click', () => { guided = true; navigate(selected); });
  $('full-view').addEventListener('click', () => {
    guided = false; expanded.add(selected); navigate(selected);
  });
  $('expand-all').addEventListener('click', () => {
    guided = false;
    filteredCollapsed.clear();
    model.children.forEach((kids, id) => { if (kids.length) expanded.add(id); });
    renderTree();
  });
  $('collapse-all').addEventListener('click', () => {
    guided = false;
    $('search').value = ''; $('status-filter').value = 'all'; filteredCollapsed.clear();
    expanded.clear(); expanded.add(model.root.id); renderTree();
  });
  $('pin').addEventListener('click', () => {
    if (pins.has(selected)) pins.delete(selected); else pins.add(selected);
    let saved = true;
    try { localStorage.setItem(storageKey, JSON.stringify([...pins])); } catch (_) { saved = false; }
    renderTree(); renderDetails();
    $('action-message').textContent = saved ? 'Pin updated.' : 'Pin kept for this visit; browser storage unavailable.';
  });
  $('copy-link').addEventListener('click', async () => {
    const url = new URL(location.href); url.hash = selected;
    try { await navigator.clipboard.writeText(url.href); $('action-message').textContent = 'Branch link copied.'; }
    catch (_) { $('action-message').textContent = 'Branch address: #' + selected; }
  });
  addEventListener('hashchange', () => { if (model.byId.has(location.hash.slice(1))) select(location.hash.slice(1)); });
  $('updated').textContent = 'Updated ' + data.updated;
  $('latest-progress').textContent = data.history[0].date + ' — ' + data.history[0].summary;
  $('root-rule').textContent = model.root.rule;
  $('family-count').textContent = data.nodes.filter(node => node.kind === 'route').length;
  $('test-count').textContent = data.nodes.filter(node => ['method', 'test'].includes(node.kind)).length;
  $('excluded-count').textContent = data.nodes.filter(node => node.status === 'excluded').length;
  $('build-label').textContent = 'Ledger v' + data.version + ' · works offline';
  data.nodes.filter(node => node.kind === 'route').forEach((route, index) => {
    const card = element('button', 'route-start-card');
    card.type = 'button'; card.dataset.route = route.id;
    card.append(element('span', 'route-number', String(index + 1).padStart(2, '0')),
      element('strong', '', route.title),
      element('span', 'route-next', 'Start here when: ' + followWhen(route).replace(/^Start here when\s+/i, '')));
    card.addEventListener('click', () => navigate(route.id));
    $('route-start-options').append(card);
  });
  model.coverage().forEach(item => {
    const card = element('button', 'coverage-card');
    card.type = 'button'; card.dataset.route = item.route.id;
    card.append(element('strong', '', item.route.title),
      element('span', '', item.count + ' ledger entries · ' + Object.entries(item.statuses)
        .filter(([, count]) => count > 0)
        .map(([status, count]) => count + ' ' + data.statuses[status].label.toLowerCase()).join(' · ')),
      element('span', 'coverage-next', item.shortlist.length
        ? 'Shortlisted: ' + item.shortlist.map(node => node.title + ' (' + kinds[node.kind].toLowerCase() + ')').join('; ')
        : 'Next question: ' + item.route.next));
    card.addEventListener('click', () => navigate(item.route.id));
    $('route-coverage').append(card);
  });
  Object.entries(data.statuses).forEach(([status, definition]) => {
    const dt = element('dt'); dt.append(statusBadge(status));
    $('legend').append(dt, element('dd', '', definition.meaning));
  });
  data.completionGates.forEach(gate => $('completion-gates').append(element('li', '', gate)));
  data.history.forEach(item => $('history').append(element('li', '', item.date + ' — ' + item.summary)));
  select(selected);
})();
