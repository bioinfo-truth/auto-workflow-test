const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, 'snail.html'), 'utf8');
const source = html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const pose = vm.runInNewContext(source + '\npose');

function close(actual, expected, tolerance = 1e-10) {
  assert.ok(Math.abs(actual - expected) < tolerance, actual + ' vs ' + expected);
}

test('zero reaches the berry and half a turn retracts the full stroke', () => {
  assert.equal(pose(0).slider, 156);
  assert.equal(pose(180).slider, 84);
  assert.equal(pose(0).displacement, 72);
  assert.equal(pose(180).displacement, 0);
  close(pose(90).slider, Math.sqrt(120 ** 2 - 36 ** 2));
});

test('both pin distances stay rigid and slider travel is symmetric', () => {
  for (let i = 0; i < 3600; i++) {
    const a = i / 10;
    const p = pose(a);
    assert.ok(p.displacement >= 0 && p.displacement <= 72);
    close(Math.hypot(p.x, p.y), 36);
    close(Math.hypot(p.slider - p.x, p.y), 120);
    close(p.slider, pose(-a).slider);
    close(p.y, -pose(-a).y);
  }
});

test('scrubbing backwards reproduces the approach, bite and recovery', () => {
  const angles = [270, 330, 355, 360, 375, 495, 540];
  const poses = angles.map(pose);
  assert.ok(poses[1].jaw > 0);
  assert.ok(poses[2].bite > 0 && poses[2].bite < 7);
  assert.equal(poses[3].jaw, 0);
  assert.equal(poses[3].tip, 15);
  assert.equal(poses[3].bite, 7);
  assert.equal(poses[4].bite, 7);
  assert.ok(poses[5].bite > 0 && poses[5].bite < 7);
  assert.equal(poses[6].bite, 0);
  assert.deepEqual(angles.reverse().map(pose), poses.reverse());
});

test('all rendered quantities meet at the seam', () => {
  assert.deepEqual(pose(0), pose(360));
  for (const angle of [-1e-6, 1e-6]) {
    for (const key of ['x', 'y', 'slider', 'displacement', 'tip', 'jaw', 'bite']) {
      close(pose(angle)[key], pose(0)[key], 1e-6);
    }
  }
});
