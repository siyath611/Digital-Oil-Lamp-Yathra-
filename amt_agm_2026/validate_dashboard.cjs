// Hardware-free regression tests for the standalone and ESP32 dashboard scripts.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');

const preview = fs.readFileSync(path.join(__dirname, 'AMT_WEB_DASHBOARD_PREVIEW.html'), 'utf8');
const firmware = fs.readFileSync(path.join(__dirname, 'esp.txt'), 'utf8');

function dashboardScript(source) {
  const matches = [...source.matchAll(/<script(?:\s[^>]*?)?>([\s\S]*?)<\/script>/gi)]
    .filter(match => /\bfunction\s+sendToggle\s*\(/.test(match[1]));
  assert.equal(matches.length, 1, 'Expected one sendToggle script');
  return matches[0][1];
}

function visibleControls() {
  const result = new Map();
  for (const [tag] of preview.matchAll(/<button\b[^>]*>/gi)) {
    const attrs = Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)]
      .map(([, name, value]) => [name, value]));
    if (!/^button\d+$/.test(attrs.id || '')) continue;
    const id = Number(attrs.id.slice('button'.length));
    assert.ok(!result.has(id), 'Duplicate control ' + id);
    assert.ok(attrs['data-label'], 'Missing label for ' + id);
    assert.equal(attrs['data-state'], 'OFF');
    result.set(id, attrs['data-label']);
  }
  assert.ok(result.size > 0, 'No preview controls found');
  return result;
}

function makeHarness(source, allowRequests) {
  const controls = visibleControls();
  const buttons = new Map();
  for (const [id, label] of controls) {
    const attributes = new Map([['data-state', 'OFF'], ['data-label', label]]);
    buttons.set('button' + id, {
      innerHTML: label + '<br><small>OFF</small>',
      getAttribute: key => attributes.get(key),
      setAttribute: (key, value) => attributes.set(key, value),
    });
  }

  const requests = [];
  class MockXHR {
    constructor() {
      assert.ok(allowRequests, 'Standalone preview must not create an HTTP request');
    }
    open(method, url, async) {
      this.request = { method, url, async };
    }
    send() {
      assert.ok(this.request, 'XHR must be opened before sending');
      requests.push(this);
    }
    fail() {
      assert.equal(typeof this.onerror, 'function', 'Missing network-error handler');
      this.onerror();
    }
  }
  const context = vm.createContext({
    document: { getElementById: id => buttons.get(id) || null },
    console: { log() {} },
    XMLHttpRequest: MockXHR,
    fetch() { throw new Error('Unexpected fetch call'); },
  });
  vm.runInContext(dashboardScript(source), context, { timeout: 1000 });
  assert.equal(typeof context.sendToggle, 'function');

  return {
    controls, requests,
    click: id => vm.runInContext('sendToggle(' + id + ')', context, { timeout: 1000 }),
    checkState(id, state) {
      const button = buttons.get('button' + id);
      assert.equal(button.getAttribute('data-state'), state);
      assert.equal(button.innerHTML, controls.get(id) + '<br><small>' + state + '</small>');
    },
  };
}

test('standalone preview toggles every visible control without network access', () => {
  const h = makeHarness(preview, false);
  for (const id of h.controls.keys()) {
    h.click(id);
    h.checkState(id, 'ON');
    h.click(id);
    h.checkState(id, 'OFF');
  }
  h.click(Math.max(...h.controls.keys()) + 100);
  assert.equal(h.requests.length, 0);
});

test('embedded UI sends matching requests for every visible control', () => {
  const h = makeHarness(firmware, true);
  for (const id of h.controls.keys()) {
    for (const [state, flag] of [['ON', 1], ['OFF', 0]]) {
      const before = h.requests.length;
      h.click(id);
      h.checkState(id, state);
      assert.equal(h.requests.length, before + 1);
      assert.deepEqual(h.requests.at(-1).request, {
        method: 'GET', url: '/toggle?state=' + flag + '&toggle=' + id, async: true,
      });
    }
  }
  const before = h.requests.length;
  h.click(Math.max(...h.controls.keys()) + 100);
  assert.equal(h.requests.length, before, 'Missing button must not send a request');
});

test('embedded UI restores the previous state on simulated network errors', () => {
  const h = makeHarness(firmware, true);
  const id = h.controls.keys().next().value;
  h.click(id);
  h.checkState(id, 'ON');
  h.requests.at(-1).fail();
  h.checkState(id, 'OFF');

  h.click(id);
  h.checkState(id, 'ON');
  h.click(id);
  h.checkState(id, 'OFF');
  h.requests.at(-1).fail();
  h.checkState(id, 'ON');
});
