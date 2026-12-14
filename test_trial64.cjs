const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(__dirname + '/trial64.html', 'utf8');
const source = html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const analyze = vm.runInNewContext(source + '\nanalyze');
const example = d => analyze([[0,4,4],[2,3,8],[9,2,12],[1,d,6]]);

test('two hours saves seven but makes 乙 late, idle gap protects 丙', () => {
  const {base, focus, locked} = example(2);
  assert.equal(locked, 1);
  assert.deepEqual([base[3].end, focus.urgent.end, base[1].end, focus.slots[1].end], [13,6,7,9]);
  assert.deepEqual([...focus.harmed], [1]);
  assert.equal(focus.slots[1].late, 1);
  assert.deepEqual(focus.slots[2], base[2]);
});
test('one hour meets both deadlines, three misses even at earliest start', () => {
  const one = example(1).focus;
  assert.equal(one.slots[1].end, 8);
  assert.ok(one.slots.every(s => !s.late));
  assert.ok(example(3).plans.every(p => p.urgent.end >= 7 && p.urgent.late));
});
test('arrival at finish/start can displace only the next job', () => {
  const jobs = [[0,2,2],[0,3,7]];
  assert.equal(analyze([...jobs,[2,1,3]]).locked, 1);
  assert.equal(analyze([...jobs,[0,1,1]]).locked, 0);
  assert.equal(analyze([...jobs,[3,1,4]]).plans.length, 1);
});
test('existing lateness can worsen, tail preferred when sufficient', () => {
  const {base, plans, focus} = analyze([[0,4,2],[0,1,5]]);
  assert.equal(base[0].late, 2);
  assert.equal(plans[0].slots[0].late, 3);
  assert.deepEqual([...plans[0].harmed], [0]);
  assert.equal(focus.pos, 1);
});
test('invalid entries and batch bounds', () => {
  const job = [0,1,1];
  for (const bad of [[-1,1,0],[0,0,0],[0,1,1000],[0,1.5,1],[NaN,1,1],[0,1]]) {
    assert.equal(analyze([job,bad]), null);
    assert.equal(analyze([bad,job]), null);
  }
  assert.equal(analyze([job]), null);
  assert.equal(analyze(Array(32).fill(job)), null);
  assert.equal(analyze(Array(31).fill([999,999,999])).base[30].end, 31968);
});
test('independent hourly simulation across 4096 batches', () => {
  for (let code=0; code<4096; code++) {
    const rows = Array.from({length:4}, (_,i) => [
      (code >> (3*i)) & 3, 1 + ((code >> (3*i+2)) & 1), 2*i+2
    ]);
    function simulate(order) {
      let hour = 0;
      const times = [];
      for (const i of order) {
        while (hour < rows[i][0]) hour++;
        const start = hour;
        for (let left=rows[i][1]; left; left--) hour++;
        times[i] = [start,hour,hour>rows[i][2]?hour-rows[i][2]:0];
      }
      return times;
    }
    const base = simulate([0,1,2,3]);
    const {plans} = analyze(rows);
    const legal = [0,1,2,3].filter(i => base[i][0] >= rows[3][0]);
    assert.deepEqual(Array.from(plans,p=>p.pos), legal);
    for (const {pos,slots,harmed} of plans) {
      const order = [0,1,2];
      order.splice(pos,0,3);
      const expected = simulate(order);
      assert.deepEqual(Array.from(slots,s=>[s.start,s.end,s.late]), expected);
      assert.deepEqual([...harmed], [0,1,2].filter(i=>expected[i][2]>base[i][2]));
    }
  }
});
