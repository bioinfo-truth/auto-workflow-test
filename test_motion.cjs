const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const html = fs.readFileSync(__dirname + '/motion.html', 'utf8');
const source = html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const {width, height, mask, frame, signal} = vm.runInNewContext(source + '\nmotion');

test('seeded binary frames allow repeatable random access', () => {
  const first = frame(0);
  assert.equal(first.length, width * height);
  assert.ok(first.every(bit => bit === 0 || bit === 1));
  assert.notDeepEqual(first, frame(1));
  assert.notDeepEqual(first, frame(0, 42));
  assert.deepEqual(first, frame(0));
  assert.deepEqual(frame(100, 42), frame(100, 42));
});

test('mask covers a substantial minority of the field', () => {
  assert.equal(mask.length, width * height);
  assert.ok(mask.every(bit => bit === 0 || bit === 1));
  const coverage = mask.reduce((a, b) => a + b) / mask.length;
  assert.ok(coverage > 0.15 && coverage < 0.5);
});

test('brightness matches while change rates separate over 64 frames', () => {
  const groups = [{white: 0, flips: 0, size: 0}, {white: 0, flips: 0, size: 0}];
  let previous;
  for (let t = 0; t < 64; t++) {
    const current = frame(t);
    for (let i = 0; i < mask.length; i++) {
      const group = groups[mask[i]];
      if (!t) group.size++;
      group.white += current[i];
      if (t) group.flips += current[i] ^ previous[i];
    }
    previous = current;
  }
  const white = groups.map(g => g.white / (64 * g.size));
  const change = groups.map(g => g.flips / (63 * g.size));
  console.log({white, change, foreground: groups[1].size});
  assert.ok(white.every(x => Math.abs(x - 0.5) < 0.03));
  assert.ok(Math.abs(white[0] - white[1]) < 0.03);
  assert.ok(change[0] - change[1] >= 0.25);
});

test('diagnostic counts actual transitions in the last ten steps', () => {
  const frames = Array.from({length: 11}, (_, i) => frame(7 + i));
  const counts = signal(17);
  for (let i = 0; i < mask.length; i++) {
    let expected = 0;
    for (let t = 1; t <= 10; t++) expected += Number(frames[t][i] !== frames[t-1][i]);
    assert.equal(counts[i], expected);
  }
});
