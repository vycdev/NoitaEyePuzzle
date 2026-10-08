'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const data = require(path.join(root, 'data/research-map.json'));
const pageScript = fs.readFileSync(path.join(root, 'web/research-map.js'), 'utf8');
const pageTemplate = fs.readFileSync(path.join(root, 'web/research-map.template.html'), 'utf8');
const { createModel } = require(path.join(root, 'web/research-map.js'));

function makeModel() {
  return createModel(data);
}

test('ledger is one rooted tree with every node reachable and no orphan or cycle', () => {
  const model = makeModel();
  const roots = data.nodes.filter(node => node.parent === null);
  assert.equal(roots.length, 1, 'exactly one root is required');
  assert.equal(model.root.id, 'eye-messages');
  assert.equal(model.byId.size, data.nodes.length, 'node IDs must be unique');

  for (const node of data.nodes) {
    if (node.parent !== null) {
      assert.ok(model.byId.has(node.parent), `${node.id} has a missing parent ${node.parent}`);
      assert.ok(model.children.get(node.parent).some(child => child.id === node.id), `${node.id} is missing from its parent children`);
    }
  }

  const visiting = new Set();
  const visited = new Set();
  function walk(node) {
    assert.ok(!visiting.has(node.id), `cycle at ${node.id}`);
    if (visited.has(node.id)) return;
    visiting.add(node.id);
    for (const child of model.children.get(node.id)) walk(child);
    visiting.delete(node.id);
    visited.add(node.id);
  }
  walk(model.root);
  assert.equal(visited.size, data.nodes.length, 'every node must be reachable from root');
  assert.deepEqual(data.nodes.filter(node => node.kind === 'route').map(node => node.id), [
    'representation', 'stationary', 'coordinates', 'stateful', 'arithmetic', 'grammar', 'interpretation'
  ]);
  for (const route of data.nodes.filter(node => node.kind === 'route')) {
    assert.ok(visited.has(route.id), `route ${route.id} is reachable`);
    assert.equal(route.parent, model.root.id, `route ${route.id} is directly under the root`);
  }
});

test('search returns a matching leaf and its ancestors, without unrelated leaves', () => {
  const model = makeModel();
  const target = model.byId.get('newton-single');
  assert.ok(target);
  const result = model.search(target.title, 'all', new Set());
  const ancestorIds = model.ancestors(target.id).map(node => node.id);
  assert.ok(result.matches.has(target.id));
  for (const id of ancestorIds) assert.ok(result.visible.has(id), `ancestor ${id} remains visible`);

  const evidenceOnly = model.search('HOMOPHONIC_NEWTON_SCREEN.md', 'all', new Set());
  assert.ok(evidenceOnly.matches.has(target.id), 'evidence paths must be searchable');
  for (const id of ancestorIds) assert.ok(evidenceOnly.visible.has(id), `evidence search retains ancestor ${id}`);

  const entryNode = data.nodes.find(node => node.id === 'aki-25cell-machine');
  const entryOnly = model.search(entryNode.entryCondition, 'all', new Set());
  assert.ok(entryOnly.matches.has(entryNode.id), 'branch entry conditions must be searchable');

  const unrelatedLeaf = data.nodes.find(node => model.children.get(node.id).length === 0 &&
    node.id !== target.id && !ancestorIds.includes(node.id) && !result.matches.has(node.id));
  assert.ok(unrelatedLeaf, 'fixture must contain an unrelated leaf');
  assert.ok(!result.visible.has(unrelatedLeaf.id), 'unrelated leaves must not leak into filtered results');
});

test('scoped-exclusion filtering keeps open ancestors visible', () => {
  const model = makeModel();
  const result = model.search('', 'excluded', new Set());
  const excluded = model.byId.get('kalevala-single');
  assert.ok(result.matches.has(excluded.id));
  for (const parent of model.ancestors(excluded.id)) {
    assert.equal(parent.status, 'open', `${parent.id} is an unresolved ancestor`);
    assert.ok(result.visible.has(parent.id), `open ancestor ${parent.id} must remain visible`);
  }
  assert.ok(!result.matches.has('stationary'), 'ancestors are visible paths, not filter matches');
});

test('focus and pinned filters select only their own matches while retaining paths', () => {
  const model = makeModel();
  const focusIds = data.nodes.filter(node => node.focus === true).map(node => node.id).sort();
  const focused = model.search('', 'focus', new Set());
  assert.deepEqual([...focused.matches].sort(), focusIds);
  for (const id of focusIds) for (const parent of model.ancestors(id)) assert.ok(focused.visible.has(parent.id));

  const pinnedId = 'variable-units';
  const pinned = model.search('', 'bookmarked', new Set([pinnedId]));
  assert.deepEqual([...pinned.matches], [pinnedId]);
  for (const parent of model.ancestors(pinnedId)) assert.ok(pinned.visible.has(parent.id));
  assert.ok(!pinned.visible.has('newton-single'));
});

test('calibration and capped Eye evidence stay separate and the root remains unsolved', () => {
  const model = makeModel();
  const calibration = model.byId.get('variable-unit-calibration');
  assert.equal(calibration.status, 'calibration');
  assert.match(calibration.observed, /full-book Finnish plant was recovered/);
  assert.match(calibration.observed, /English remained UNKNOWN at 200,000 nodes/);
  const screen = model.byId.get('variable-unit-kalevala-screen');
  assert.equal(screen.status, 'inconclusive');
  assert.match(screen.observed, /All four frozen cases returned UNKNOWN_NODE_CAP/);
  assert.equal(screen.parent, calibration.parent);
  assert.equal(model.byId.get(screen.parent).status, 'open');
  assert.equal(model.root.status, 'open');
  assert.match(model.root.observed, /No verified Eye plaintext or complete decoder/);
  assert.ok(!data.nodes.some(node => node.status === 'solved'));
});

test('every branch has a concrete entry condition and stopped searches have a revisit gate', () => {
  const model = makeModel();
  for (const node of data.nodes) {
    if (node.parent !== null) {
      assert.ok(node.entryCondition?.trim(), `${node.id} needs a branch condition`);
      assert.ok(!node.entryCondition.includes('Investigate the additional rule below'), `${node.id} uses a generic fallback`);
    }
    if (['excluded', 'inconclusive', 'deferred'].includes(node.status)) {
      assert.ok(node.revisitWhen?.trim(), `${node.id} needs a reason to repeat work`);
      assert.ok(model.search(node.revisitWhen, 'all', new Set()).matches.has(node.id), 'revisit conditions must be searchable');
    }
    for (const id of node.revisitVia || []) {
      assert.ok(model.byId.has(id), `${node.id} has an unknown revisit target`);
      assert.notEqual(id, node.id);
      assert.ok(node.revisitWhen?.trim());
    }
  }
});

test('rule paths preserve scope and route coverage accounts for every descendant once', () => {
  const model = makeModel();
  assert.deepEqual(model.path('kalevala-single').map(node => node.id),
    ['stationary', 'single-character', 'kalevala-single']);
  assert.deepEqual(model.path('eye-messages'), []);
  const coverage = model.coverage();
  assert.equal(coverage.length, 7);
  assert.equal(coverage.reduce((sum, item) => sum + item.count, 0), data.nodes.length - 8);
  assert.equal(coverage.reduce((sum, item) => sum + item.excluded, 0),
    data.nodes.filter(node => node.status === 'excluded').length);
  for (const item of coverage) {
    assert.equal(Object.values(item.statuses).reduce((sum, count) => sum + count, 0), item.count);
    assert.equal(item.statuses.excluded, item.excluded);
    assert.equal(item.statuses.inconclusive, item.inconclusive);
  }
  for (const node of data.nodes) {
    for (const related of node.related || []) {
      assert.ok(model.byId.has(related.id), `${node.id} links to an unknown branch`);
      assert.notEqual(related.id, node.id);
    }
  }
  assert.equal(model.byId.get('hidden-additive-wheel').status, 'open');
  assert.equal(model.byId.get('hidden-wheel-local-controls').status, 'calibration');
  assert.equal(model.byId.get('variable-unit-overlap-bound').status, 'calibration');
});

test('guided steps retain ancestors and immediate choices without pulling in other branches', () => {
  const model = makeModel();
  assert.deepEqual([...model.step('eye-messages')], ['eye-messages',
    ...data.nodes.filter(node => node.kind === 'route').map(node => node.id)]);
  assert.deepEqual([...model.step('single-character')], ['eye-messages', 'stationary', 'single-character',
    ...model.children.get('single-character').map(node => node.id)]);
  assert.ok(!model.step('single-character').has('stateful'));
  assert.deepEqual([...model.step('kalevala-single')],
    ['eye-messages', 'stationary', 'single-character', 'kalevala-single']);
});

test('child groups preserve direct parent choices and subtree counts keep statuses separate', () => {
  const model = makeModel();
  const groupLabels = {
    routes: 'Decision properties',
    requirements: 'Properties and validation gates',
    methods: 'Methods and hypotheses',
    tests: 'Bounded tests',
    other: 'Other branches'
  };
  for (const parent of data.nodes) {
    const groups = model.childGroups(parent.id);
    const groupedChildren = groups.flatMap(group => group.nodes);
    assert.deepEqual(groupedChildren.map(node => node.id).sort(),
      model.children.get(parent.id).map(node => node.id).sort(), `${parent.id} keeps all direct children`);
    for (const group of groups) {
      assert.equal(group.label, groupLabels[group.key]);
      assert.ok(group.nodes.every(node => node.parent === parent.id), `${parent.id} grouping does not change parent links`);
    }
  }
  assert.deepEqual(model.childGroups('eye-messages').map(group => group.key), ['routes']);
  assert.deepEqual(model.childGroups('stationary').map(group => group.key), ['methods', 'tests']);
  assert.deepEqual(model.childGroups('representation').map(group => group.key), ['requirements', 'methods']);

  const selectedId = 'stationary';
  const descendants = data.nodes.filter(node => model.ancestors(node.id).some(parent => parent.id === selectedId));
  const summary = model.subtreeSummary(selectedId);
  assert.equal(summary.count, descendants.length);
  for (const status of Object.keys(data.statuses)) {
    assert.equal(summary.statuses[status], descendants.filter(node => node.status === status).length);
  }
  assert.equal(Object.values(summary.statuses).reduce((sum, count) => sum + count, 0), summary.count);
  assert.deepEqual(summary.shortlist.map(node => node.id).sort(),
    descendants.filter(node => node.focus === true).map(node => node.id).sort());
  assert.ok(summary.shortlist.every(node => node.focus === true));
  assert.ok(!summary.shortlist.some(node => node.id === selectedId), 'the selected node is not counted as its own descendant');
});

function findHtmlIds(html) {
  return [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
}

function referencedIds(script) {
  return [...script.matchAll(/\$\('([^']+)'\)/g)].map(match => match[1]);
}

test('page script references only IDs present in the HTML template', () => {
  const ids = findHtmlIds(pageTemplate);
  assert.equal(new Set(ids).size, ids.length, 'template IDs must be unique');
  const idSet = new Set(ids);
  const missing = [...new Set(referencedIds(pageScript))].filter(id => !idSet.has(id));
  assert.deepEqual(missing, []);
});

class FakeElement {
  constructor(tagName, ownerDocument) {
    this.tagName = tagName;
    this.ownerDocument = ownerDocument;
    this.children = [];
    this.listeners = Object.create(null);
    this.attributes = Object.create(null);
    this.dataset = Object.create(null);
    this.hidden = false;
    this.value = '';
    this.scrollTop = 0;
    this.className = '';
    this._text = '';
    this.parentNode = null;
    this.isFragment = tagName === '#fragment';
  }
  set textContent(value) {
    this._text = String(value);
    this.children = [];
  }
  get textContent() {
    return this._text + this.children.map(child => child.textContent).join('');
  }
  append(...items) {
    for (const item of items) {
      if (item == null) continue;
      if (item.isFragment) {
        const moved = [...item.children];
        item.children = [];
        this.append(...moved);
      } else {
        item.parentNode = this;
        this.children.push(item);
      }
    }
  }
  replaceChildren(...items) {
    this.children = [];
    this._text = '';
    this.append(...items);
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  addEventListener(type, callback) {
    (this.listeners[type] ||= []).push(callback);
  }
  dispatch(type) {
    for (const callback of this.listeners[type] || []) callback({ target: this, type });
  }
  focus() { this.ownerDocument.activeElement = this; }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  querySelectorAll(selector) {
    const attr = selector.match(/^\[data-(node|toggle|child|route|related|revisit|group|shortlist)="([^"]+)"\]$/);
    const id = selector.match(/^#([a-zA-Z][a-zA-Z0-9_-]*)$/);
    const found = [];
    const visit = node => {
      if (attr && node.dataset[attr[1]] === attr[2]) found.push(node);
      if (id && node.id === id[1]) found.push(node);
      for (const child of node.children) visit(child);
    };
    for (const child of this.children) visit(child);
    return found;
  }
}

function makeDocument() {
  const ids = new Map();
  return {
    ids,
    activeElement: null,
    createElement(tag) { return new FakeElement(tag, this); },
    createTextNode(text) { const node = new FakeElement('#text', this); node.textContent = text; return node; },
    createDocumentFragment() { return new FakeElement('#fragment', this); },
    getElementById(id) { return ids.get(id) || null; }
  };
}

test('actual page script renders, selects details, filters, and pins through DOM events', () => {
  const document = makeDocument();
  const pageData = JSON.parse(JSON.stringify(data));
  pageData.nodes.find(node => node.id === 'single-character').entryCondition = 'A fixed one-character mapping survives a whole-body consistency check.';
  pageData.nodes.find(node => node.id === 'kalevala-single').revisitVia = ['variable-units'];
  for (const id of findHtmlIds(pageTemplate)) document.ids.set(id, new FakeElement('div', document));
  document.getElementById('research-data').textContent = JSON.stringify(pageData);
  document.getElementById('status-filter').value = 'all';
  const stored = new Map();
  const localStorage = {
    getItem(key) { return stored.has(key) ? stored.get(key) : null; },
    setItem(key, value) { stored.set(key, String(value)); }
  };
  const location = { hash: '', href: 'file:///research-map.html' };
  const history = { replaceState(_state, _title, url) { location.hash = url.slice(url.indexOf('#')); } };
  const globalListeners = Object.create(null);
  const module = { exports: {} };
  const context = {
    document, localStorage, location, history, module, console, URL,
    navigator: { clipboard: { writeText: async () => {} } },
    addEventListener(type, callback) { (globalListeners[type] ||= []).push(callback); }
  };
  vm.runInNewContext(pageScript, context, { filename: 'research-map.js' });

  assert.equal(document.getElementById('detail-title').textContent, modelRootTitle());
  assert.equal(document.getElementById('family-count').textContent, '7');
  assert.ok(document.getElementById('latest-progress').textContent.includes(data.history[0].summary));
  const tree = document.getElementById('tree');
  const childOptions = document.getElementById('child-options');
  const rootSummary = makeModel().subtreeSummary('eye-messages');
  assert.equal(document.getElementById('subtree-progress').hidden, false);
  assert.equal(document.getElementById('subtree-entry-count').textContent,
    rootSummary.count + ' descendant ledger entries');
  assert.ok(pageTemplate.includes('do not determine its status'));
  assert.ok(pageTemplate.includes('show a percentage solved'));
  const rootStatuses = document.getElementById('subtree-status-counts');
  const rootNonzeroStatuses = Object.entries(rootSummary.statuses).filter(([, count]) => count > 0);
  assert.equal(rootStatuses.children.length, rootNonzeroStatuses.length * 2);
  rootNonzeroStatuses.forEach(([status, count], index) => {
    assert.equal(rootStatuses.children[index * 2].textContent, data.statuses[status].label);
    assert.equal(rootStatuses.children[index * 2 + 1].textContent, String(count));
  });
  assert.ok(childOptions.querySelector('[data-group="routes"]'));
  assert.ok(childOptions.textContent.includes('Decision properties (' + data.nodes.filter(node => node.kind === 'route').length + ')'));
  const focusDescendants = data.nodes.filter(node => makeModel().ancestors(node.id).some(parent => parent.id === 'eye-messages') && node.focus === true);
  const shortlistPanel = document.getElementById('subtree-shortlist-panel');
  assert.equal(shortlistPanel.hidden, focusDescendants.length === 0);
  assert.ok(pageTemplate.includes('These are proposed checks, not running jobs.'));
  const shortlistList = document.getElementById('subtree-shortlist');
  assert.equal(shortlistList.children.length, focusDescendants.length);
  const shortlistLinks = focusDescendants.map(node => shortlistList.querySelector('[data-shortlist="' + node.id + '"]'));
  assert.ok(shortlistLinks.every(Boolean));
  shortlistLinks[0].dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent,
    data.nodes.find(node => node.id === shortlistLinks[0].dataset.shortlist).title);
  tree.querySelector('[data-node="eye-messages"]').dispatch('click');
  const starts = document.getElementById('route-start-options');
  assert.equal(starts.children.length, 7);
  assert.ok(starts.querySelector('[data-route="stationary"]').textContent.includes(
    data.nodes.find(node => node.id === 'stationary').entryCondition));
  document.getElementById('search').value = 'old query';
  document.getElementById('review-stopped').dispatch('click');
  assert.equal(document.getElementById('search').value, '');
  assert.equal(document.getElementById('status-filter').value, 'stopped');
  assert.equal(document.activeElement, document.getElementById('status-filter'));
  for (const status of ['excluded', 'inconclusive', 'deferred']) {
    const stopped = data.nodes.find(node => node.status === status);
    const button = tree.querySelector('[data-node="' + stopped.id + '"]');
    assert.ok(button, `${status} tests appear before repeating work`);
    assert.ok(button.textContent.includes('Revisit only when: ' + stopped.revisitWhen));
  }
  const stoppedResult = makeModel().search('', 'stopped', new Set());
  assert.deepEqual([...stoppedResult.matches].sort(), data.nodes
    .filter(node => ['excluded', 'inconclusive', 'deferred'].includes(node.status)).map(node => node.id).sort());
  starts.querySelector('[data-route="stationary"]').dispatch('click');
  assert.equal(document.getElementById('status-filter').value, 'all', 'choosing a route leaves the stopped-test review');
  document.getElementById('compare-routes').dispatch('click');
  const stationary = tree.querySelector('[data-node="stationary"]');
  assert.ok(stationary, 'root route should render');
  stationary.dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent, 'Does each symbol have a fixed meaning?');
  assert.equal(document.getElementById('guided-view').getAttribute('aria-pressed'), 'true');
  assert.ok(tree.querySelector('[data-node="single-character"]'), 'selecting a property exposes the next choices');
  assert.equal(tree.querySelector('[data-node="stateful"]'), null, 'guided mode hides sibling routes');
  assert.equal(document.getElementById('detail-entry').textContent, data.nodes.find(node => node.id === 'stationary').entryCondition);
  assert.equal(document.getElementById('entry-panel').hidden, false);
  document.getElementById('full-view').dispatch('click');
  assert.ok(tree.querySelector('[data-node="stateful"]'), 'full tree restores alternative routes');
  assert.ok(tree.querySelector('[data-node="single-character"]'), 'full tree keeps the selected branch expanded');
  assert.equal(document.getElementById('full-view').getAttribute('aria-pressed'), 'true');
  document.getElementById('guided-view').dispatch('click');
  tree.querySelector('[data-node="eye-messages"]').dispatch('click');
  assert.ok(tree.querySelector('[data-node="stateful"]'), 'going back to the root restores all route choices');
  assert.equal(document.getElementById('entry-panel').hidden, true);
  assert.equal(document.getElementById('detail-entry').textContent, '');
  tree.querySelector('[data-node="stationary"]').dispatch('click');
  assert.equal(document.getElementById('detail-action').textContent, data.statuses.open.action);
  assert.ok(document.getElementById('child-options').textContent.includes(data.nodes.find(node => node.id === 'single-character').rule));
  assert.ok(document.getElementById('child-options').textContent.includes('Follow when: A fixed one-character mapping survives a whole-body consistency check.'));
  assert.ok(childOptions.querySelector('[data-group="methods"]'));
  assert.ok(childOptions.querySelector('[data-group="tests"]'));
  assert.ok(childOptions.textContent.includes('Methods and hypotheses'));
  assert.ok(childOptions.textContent.includes('Bounded tests'));
  assert.ok(childOptions.querySelector('[data-child="single-character"]'), 'grouping preserves child navigation');
  const stationarySummary = makeModel().subtreeSummary('stationary');
  assert.equal(document.getElementById('subtree-entry-count').textContent,
    stationarySummary.count + ' descendant ledger entries');
  assert.equal(document.getElementById('subtree-status-counts').children.length,
    Object.values(stationarySummary.statuses).filter(count => count > 0).length * 2);

  const search = document.getElementById('search');
  search.value = 'full-book Finnish plant';
  search.dispatch('input');
  assert.equal(document.getElementById('selection-filter-notice').hidden, true, 'selected ancestor is still in this result path');
  let variable = tree.querySelector('[data-node="variable-units"]');
  assert.ok(variable, 'search should expose the calibration node with its path');
  assert.ok(document.getElementById('filter-count').textContent.includes('across the full tree'));
  variable.dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent, 'Mixed one-, two-, and three-character units');

  const pin = document.getElementById('pin');
  pin.dispatch('click');
  assert.equal(pin.getAttribute('aria-pressed'), 'true');
  assert.equal(document.getElementById('action-message').textContent, 'Pin updated.');
  assert.ok([...stored.values()].some(value => value.includes('variable-units')));

  document.getElementById('search').value = '';
  document.getElementById('status-filter').value = 'bookmarked';
  document.getElementById('status-filter').dispatch('change');
  assert.ok(tree.querySelector('[data-node="variable-units"]'));
  assert.equal(tree.querySelector('[data-node="newton-single"]'), null);

  document.getElementById('status-filter').value = 'excluded';
  document.getElementById('status-filter').dispatch('change');
  assert.ok(tree.querySelector('[data-node="kalevala-single"]'));
  assert.ok(tree.querySelector('[data-node="stationary"]'), 'open parent route remains in scoped-exclusion view');
  assert.ok(tree.querySelector('[data-node="single-character"]'), 'open method ancestor remains in scoped-exclusion view');

  search.value = data.nodes.find(node => node.id === 'kalevala-single').title;
  search.dispatch('input');
  const filteredToggle = tree.querySelector('[data-toggle="stationary"]');
  assert.ok(filteredToggle, 'filtered matching path can be collapsed');
  assert.equal(filteredToggle.getAttribute('aria-expanded'), 'true');
  const controlledListId = filteredToggle.getAttribute('aria-controls');
  assert.equal(controlledListId, 'child-list-stationary');
  assert.ok(tree.querySelector('#' + controlledListId), 'expander controls a stable child-list element');
  filteredToggle.dispatch('click');
  assert.equal(search.value, data.nodes.find(node => node.id === 'kalevala-single').title,
    'collapsing a filtered branch preserves the search');
  assert.equal(document.getElementById('status-filter').value, 'excluded',
    'collapsing a filtered branch preserves the status filter');
  assert.equal(tree.querySelector('[data-toggle="stationary"]').getAttribute('aria-expanded'), 'false');
  assert.equal(tree.querySelector('#' + controlledListId).hidden, true);
  assert.equal(tree.querySelector('[data-node="single-character"]'), null,
    'collapsed matching descendants are hidden');
  document.getElementById('expand-all').dispatch('click');
  assert.equal(search.value, data.nodes.find(node => node.id === 'kalevala-single').title,
    'Expand all preserves the search');
  assert.equal(document.getElementById('status-filter').value, 'excluded',
    'Expand all preserves the status filter');
  assert.equal(tree.querySelector('[data-toggle="stationary"]').getAttribute('aria-expanded'), 'true');
  assert.equal(tree.querySelector('#' + controlledListId).hidden, false);
  assert.ok(tree.querySelector('[data-node="kalevala-single"]'),
    'Expand all reopens matching descendants hidden by filtered collapse');
  tree.querySelector('[data-toggle="stationary"]').dispatch('click');
  assert.equal(tree.querySelector('[data-toggle="stationary"]').getAttribute('aria-expanded'), 'false');
  tree.querySelector('[data-toggle="stationary"]').dispatch('click');
  assert.equal(search.value, data.nodes.find(node => node.id === 'kalevala-single').title);
  assert.equal(document.getElementById('status-filter').value, 'excluded');
  assert.equal(tree.querySelector('[data-toggle="stationary"]').getAttribute('aria-expanded'), 'true');
  assert.equal(tree.querySelector('#' + controlledListId).hidden, false);
  assert.ok(tree.querySelector('[data-node="kalevala-single"]'), 'reopening restores the matching branch');

  tree.querySelector('[data-node="kalevala-single"]').dispatch('click');
  const rulePath = document.getElementById('rule-path');
  assert.equal(rulePath.children.length, 3);
  assert.equal(document.getElementById('root-rule').textContent, data.nodes.find(node => node.parent === null).rule);
  for (const id of ['stationary', 'single-character', 'kalevala-single']) {
    assert.ok(rulePath.textContent.includes(data.nodes.find(node => node.id === id).rule));
  }
  assert.ok(rulePath.textContent.includes('Follow when: A fixed one-character mapping survives a whole-body consistency check.'));
  assert.ok(rulePath.textContent.includes('Follow when: ' + data.nodes.find(node => node.id === 'kalevala-single').entryCondition));
  assert.ok(!rulePath.textContent.includes('undefined'));
  assert.equal(document.getElementById('revisit-panel').hidden, false);
  assert.equal(document.getElementById('detail-revisit').textContent, data.nodes.find(node => node.id === 'kalevala-single').revisitWhen);
  assert.equal(document.getElementById('child-options-panel').hidden, true);
  document.getElementById('revisit-links').querySelector('[data-revisit="variable-units"]').dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent, 'Mixed one-, two-, and three-character units');
  assert.equal(document.getElementById('revisit-panel').hidden, true, 'open branches have no stale stop condition');
  assert.equal(document.getElementById('detail-revisit').textContent, '');
  assert.equal(document.getElementById('revisit-links').children.length, 0);

  const coverage = document.getElementById('route-coverage');
  assert.equal(coverage.children.length, 7);
  coverage.querySelector('[data-route="arithmetic"]').dispatch('click');
  assert.equal(document.getElementById('status-filter').value, 'all');
  document.getElementById('child-options').querySelector('[data-child="hidden-additive-wheel"]').dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent, 'An unknown cyclic order with fixed allowed steps');
  document.getElementById('related-branches').querySelector('[data-related="higher-state"]').dispatch('click');
  assert.equal(document.getElementById('detail-title').textContent, 'Other nonlinear or hidden-state updates');
  assert.ok(tree.querySelector('[data-node="higher-state"]'), 'cross-branch navigation reveals its target');
  assert.equal(document.activeElement.dataset.node, 'higher-state', 'navigation restores keyboard focus');
  search.value = 'HOMOPHONIC_NEWTON_SCREEN.md';
  search.dispatch('input');
  assert.equal(document.getElementById('selection-filter-notice').hidden, false, 'hidden selection has an explicit notice');
  document.getElementById('reveal-selected').dispatch('click');
  assert.equal(search.value, '');
  assert.equal(document.getElementById('selection-filter-notice').hidden, true);
  assert.ok(tree.querySelector('[data-node="higher-state"]'));
  search.value = 'HOMOPHONIC_NEWTON_SCREEN.md';
  document.getElementById('status-filter').value = 'excluded';
  search.dispatch('input');
  document.getElementById('full-view').dispatch('click');
  assert.equal(search.value, '', 'Full tree clears search to restore the overview');
  assert.equal(document.getElementById('status-filter').value, 'all');
  assert.ok(tree.querySelector('[data-node="higher-state"]'), 'Full tree reveals the selected branch after filtering');
});

function modelRootTitle() { return data.nodes.find(node => node.parent === null).title; }
