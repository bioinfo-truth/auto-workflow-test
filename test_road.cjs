const {test} = require('node:test')
const assert = require('node:assert/strict')
const {readFileSync} = require('node:fs')
const vm = require('node:vm')

// Load the exact model used by the file:// page, without a DOM or a second implementation.
const html = readFileSync(__dirname + '/road.html', 'utf8')
const source = html.match(/<script id="model">([\s\S]*?)<\/script>/)[1]
const road = vm.runInNewContext(source + '\nRoad')

test('projection halves displacement and height above the ground line at twice the depth', () => {
  const a = road.project(3, 10, 1000, 600)
  const b = road.project(3, 20, 1000, 600)
  assert.equal(a.x, 728)
  assert.equal(b.x, 614)
  assert.ok(Math.abs(a.y - 282 - 2*(b.y - 282)) < 1e-10)
})

test('clip before division, including a strip crossing the near plane', () => {
  for (const z of [-1, 0, road.near - 1e-8]) assert.equal(road.project(0,z,800,600), null)
  const {rows} = road.scene(10.25)
  assert.equal(rows.at(-1).z, road.near)
  assert.equal(rows[0].z, road.far)
  assert.equal(rows.at(-1).scale, 1280*.76/road.near)
})

test('world markings travel with the road across strip boundaries', () => {
  const strip = d => road.scene(d).rows.find(p => p.z === 24-d)
  assert.ok(strip(1).dash && strip(2).dash)
  assert.ok(strip(2).scale > strip(1).scale)
  assert.equal(road.scene(0).rows.find(p => p.z===28).dash, false)
})

test('equal travel at different speeds, variable steps and stop', () => {
  const slow = road.advance(2390,36,4)
  const fast = road.advance(2390,72,2)
  assert.equal(slow,30)
  assert.equal(road.advance(30,0,10),30)
  assert.equal(road.advance(road.advance(2390,36,2),72,1),slow)
  assert.deepEqual(road.scene(slow),road.scene(fast))
})

test('lap repeats hills, road and scenery including negative and fractional distances', () => {
  for (const d of [-.125,0,137.123456,18.75,2399.875]) {
    assert.deepEqual(road.scene(d),road.scene(d+road.lap))
  }
  const before = road.scene(road.lap-1e-6)
  const after = road.scene(1e-6)
  assert.ok(Math.abs(before.rows.at(-1).x-after.rows.at(-1).x)<.001)
  assert.ok(Math.abs(before.trees.at(-1).x-after.trees.at(-1).x)<.001)
})

test('finite projections, ordered lanes and far-to-near depth over a lap', () => {
  for (let i=-1;i<=1201;i++) {
    const [w,h] = i%2 ? [390,844] : [1280,800]
    const model = road.scene(i*2+.125,w,h)
    for (const list of [model.rows,model.trees,model.posts,model.brush]) {
      let previous = road.far
      for (const p of list) {
        assert.ok(p.z<=previous && p.z>=road.near)
        previous = p.z
        assert.ok([p.x,p.y,p.scale].every(Number.isFinite))
        if (p.lanes) {
          const [a,b,c,d] = p.lanes
          assert.ok(p.lanes.every(Number.isFinite) && a<b && b<c && c<d)
        }
      }
    }
  }
})
