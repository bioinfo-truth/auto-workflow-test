const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const contract = require('./window_contract.json');

const html = readFileSync(join(__dirname, 'window_demo.html'), 'utf8');

function openDemo() {
  const nodes = Object.fromEntries([...html.matchAll(/ id="(.*?)"/g)].map(([, id]) => [id, {}]));
  nodes.sample.value = html.match(/<option value="(.*?)"/)[1];
  nodes.sample.addEventListener = (event, fn) => { nodes.sample[event] = fn; };
  const context = { document: { getElementById: id => nodes[id] } };
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
  return { nodes, renderWindow: context.renderWindow };
}

function checkDisplay(nodes, { total, within, limit }) {
  assert.equal(nodes.result.textContent, total ? within + ' 条' : '暂无交付记录');
  assert.equal(nodes.total.textContent, total + ' 条');
  assert.equal(nodes.limit.textContent, limit + ' 秒');
  assert.equal(nodes.ratio.hidden, total === 0);
  if (total) {
    assert.equal(nodes.ratio.value, within);
    assert.equal(nodes.ratio.max, total);
  }
}

test('离线首屏与契约一致，0 秒及两条恰好 5 秒的记录均达标', () => {
  const seconds = [0, 5, 5, 9];
  const limit = 5;
  assert.deepEqual(contract.example, {
    total: seconds.length, within: seconds.filter(s => s <= limit).length, limit
  });
  for (const key of ['total', 'within', 'limit']) {
    assert.equal(contract.fields[key], 'integer');
    assert.ok(html.includes('>' + contract.labels[key] + '<'));
  }
  checkDisplay(openDemo().nodes, contract.example);
});

test('切换空列表、全部超时和常规示例时更新数字和进度', () => {
  const { nodes } = openDemo();
  for (const [value, summary] of [
    ['empty', { total: 0, within: 0, limit: 5 }],
    ['late', { total: 1, within: 0, limit: 5 }],
    ['typical', contract.example]
  ]) {
    nodes.sample.value = value;
    nodes.sample.change();
    checkDisplay(nodes, summary);
  }
});

test('零时限下显示零秒达标记录', () => {
  const { nodes, renderWindow } = openDemo();
  const summary = Object.freeze({ total: 2, within: 1, limit: 0 });
  renderWindow(summary);
  checkDisplay(nodes, summary);
});
