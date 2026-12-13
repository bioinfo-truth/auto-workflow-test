const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = require('node:fs').readFileSync(__dirname + '/metro.html','utf8');
const context = {};
vm.runInNewContext(html.match(/<script id="model">([\s\S]*?)<\/script>/)[1],context);
const {train, transfer, query} = context.metro;
const offsets = {A1:0, A2:60, B1:121, B2:39};

test('each arrival begins dwell, including immediate terminal reversal', () => {
  for (const [id,offset] of Object.entries(offsets)) {
    for (let leg=0; leg<8; leg++) {
      const t = leg*16-offset;
      const arrival = train(id,t);
      assert.equal(arrival.phase,'dwell');
      assert.equal(arrival.direction,leg<4 ? 1 : -1);
      assert.equal(arrival.remaining,4);
      assert.equal(train(id,t+3.999).phase,'dwell');
      const departure = train(id,t+4);
      assert.equal(departure.phase,'travel');
      assert.equal(departure.remaining,12);
      assert.equal(train(id,t+15.999).phase,'travel');
      assert.equal(train(id,t+16).station,arrival.next);
    }
  }
});

test('linear motion, stationary dwell and continuity on both sides of every boundary', () => {
  for (const [id,offset] of Object.entries(offsets)) {
    for (let t=-offset; t<128-offset; t+=16) {
      const start = train(id,t), end = train(id,t+16);
      for (const axis of ['x','y']) {
        assert.equal(train(id,t+4)[axis],start[axis]);
        assert.equal(train(id,t+10)[axis],(start[axis]+end[axis])/2);
        for (const b of [t,t+4]) {
          assert.ok(Math.abs(train(id,b-1e-6)[axis]-train(id,b+1e-6)[axis])<0.00002);
        }
      }
    }
  }
});

test('entire map and itinerary repeat after 128 seconds', () => {
  for (let t=-128;t<=128;t+=0.25) assert.deepEqual(query(t),query(t+128));
});

test('first eligible Summit departure after walking, including equality and wrap', () => {
  for (const [arrival,expected,id] of [[40,43,'B1'],[40.001,125,'B2'],[122,125,'B2'],[122.001,171,'B1']]) {
    const result = transfer(arrival);
    assert.equal(result.ready,arrival+3);
    assert.equal(result.departure,expected);
    assert.equal(result.id,id);
    assert.equal(result.wait,expected-result.ready);
    const t = train(id,expected);
    assert.equal(t.station,'Union');
    assert.equal(t.destination,'Summit');
    assert.equal(t.remaining,12);
  }
});

test('panel uses the next A1 arrival in either direction', () => {
  for (const [time,arrival,wait] of [[0,32,8],[32,32,8],[32.01,96,26],[96,96,26],[97,160,8]]) {
    const c = query(time).connection;
    assert.equal(c.arrival,arrival);
    assert.equal(c.wait,wait);
  }
});
