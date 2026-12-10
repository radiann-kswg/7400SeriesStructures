import { addTimingVectors } from './timing-vectors.mjs';
import { addRareVectors } from './rare-vectors.mjs';
import { addLegacyVectors } from './legacy-vectors.mjs';
import { addBusVectors } from './bus-vectors.mjs';
import { addCounterVectors } from './counter-vectors.mjs';
import { addStorageVectors } from './storage-vectors.mjs';
import { addRoutingVectors } from './routing-vectors.mjs';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { Circuit, Logic, models } from '../js/index.mjs';
import { addCombinationalVectors } from './comb-vectors.mjs';

const vectors = JSON.parse(readFileSync(process.argv[2], 'utf8').replace(/^\uFEFF/, ''));
const { X, Z } = Logic;
const bit = (word, index) => (word >> index) & 1;
const pins = (names, word, open = false) => Object.fromEntries(names.map((name, i) =>
  [name, bit(word, i) && open ? Z : bit(word, i)]));
const word = (prefix, length, offset = 0) => Array.from({ length }, (_, i) => prefix + (i + offset));

function part(id, connect, timingTicks) {
  const model = models.find(model => model.id === id);
  const mapped = new Map(model.ports.filter(port => port.direction !== 'nc').map(port => [port.name, port.pin]));
  const translate = values => Object.fromEntries(Object.entries(values).map(([name, value]) => {
    assert(mapped.has(name), id + ': ' + name);
    return [mapped.get(name), value];
  }));
  const steps = [];
  vectors.push({ id, connect, timingTicks, steps });
  return (drive, expect = {}) => steps.push({ drive: translate(drive), expect: translate(expect) });
}

for (const [id, lanes, inputs, evaluate] of [
  ['00', 4, 'AB', x => Number(x !== 3)],
  ['04', 6, 'A', x => 1 ^ x],
  ['08', 4, 'AB', x => Number(x === 3)],
  ['10', 3, 'ABC', x => Number(x !== 7)],
  ['14', 6, 'A', x => 1 ^ x],
  ['21', 2, 'ABCD', x => Number(x === 15)],
  ['1000', 4, 'AB', x => Number(x !== 3)],
  ['1002', 4, 'AB', x => Number(x === 0)],
  ['1032', 4, 'AB', x => Number(x !== 0)],
  ['1804', 6, 'AB', x => Number(x !== 3)],
]) {
  const step = part('74x' + id);
  for (let lane = 1; lane <= lanes; lane++)
    for (let value = 0; value < 1 << inputs.length; value++)
      step(pins([...inputs].map(letter => lane + letter), value), { [lane + 'Y']: evaluate(value) });
}

{
  const step = part('74x23');
  for (let lane = 1; lane <= 2; lane++)
    for (let value = 0; value < 32; value++)
      step(pins([...'ABCDG'].map(letter => lane + letter), value),
        { [lane + 'Y']: Number(!(value & 16) || !(value & 15)) });
}

{
  const step = part('74x74');
  for (const lane of [1, 2]) {
    const d = lane + 'D', clock = lane + 'CLK', clear = lane + 'CLR', pre = lane + 'PRE';
    const q = lane + 'Q', qn = '~{' + q + '}';
    step({ [d]: 0, [clock]: 0, [clear]: 0, [pre]: 1 }, { [q]: 0, [qn]: 1 });
    step({ [clear]: 1, [d]: 1 }, { [q]: 0 });
    step({ [clock]: 1 }, { [q]: 1, [qn]: 0 });
    step({ [d]: 0 }, { [q]: 1 });
    step({ [clock]: 0 }, { [q]: 1 });
    step({ [clock]: 1 }, { [q]: 0 });
    step({ [pre]: 0, [clear]: 0 }, { [q]: 1, [qn]: 1 });
    step({ [pre]: 1, [clear]: 1 }, { [q]: X, [qn]: X });
  }
}

{
  const step = part('74x82');
  for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) for (let c = 0; c < 2; c++)
    step({ ...pins(['A1', 'A2'], a), ...pins(['B1', 'B2'], b), C0: c },
      pins(['SUM1', 'SUM2', 'C2'], a + b + c));
}

for (const id of ['89', '189']) {
  const step = part('74x' + id);
  const select = id === '89' ? 'ME' : 'S', rw = id === '89' ? 'WE' : 'RW';
  const keys = word('Q', 4, 1);
  for (let address = 0; address < 16; address++) {
    step({ [select]: 1, [rw]: 1, ...pins(word('A', 4), address), ...pins(word('D', 4, 1), (address + 3) & 15) });
    step({ [select]: 0, [rw]: 0 }, id === '89' ? pins(keys, ~(address + 3), true) : pins(keys, 15, true));
    step({ [rw]: 1 });
  }
  for (let address = 15; address >= 0; address--)
    step(pins(word('A', 4), address), pins(keys, ~(address + 3), id === '89'));
  step({ [select]: 1, [rw]: 0, ...pins(word('D', 4, 1), 15) }, pins(keys, id === '89' ? 0 : 15, true));
}

{
  const step = part('74x93');
  vectors.at(-1).connect = { '1': 'qa-to-ckb', '12': 'qa-to-ckb' };
  const q = ['QA', 'QB', 'QC', 'QD'];
  step({ 'R0(1)': 1, 'R0(2)': 1, CKA: 0 }, pins(q, 0));
  step({ 'R0(1)': 0 });
  for (let n = 1; n <= 17; n++) {
    step({ CKA: 1 }, pins(q, n - 1));
    step({ CKA: 0 }, pins(q, n));
  }
}

for (const [id, groups, width] of [['125', 4, 1], ['244', 2, 4]]) {
  const step = part('74x' + id);
  for (let group = 1; group <= groups; group++)
    for (let index = 1; index <= width; index++) {
      const suffix = width === 1 ? '' : index;
      const en = group + 'OE', a = group + 'A' + suffix, y = group + 'Y' + suffix;
      step({ [en]: 1, [a]: 0 }, { [y]: Z });
      step({ [en]: 0 }, { [y]: 0 });
      step({ [a]: 1 }, { [y]: 1 });
      step({ [en]: 1 }, { [y]: Z });
    }
}

{
  const step = part('74x182');
  for (let g = 0; g < 16; g++) for (let p = 0; p < 16; p++) for (let cn = 0; cn < 2; cn++) {
    let c = cn, group = 0;
    const expected = { P: Number(p !== 0) };
    for (let i = 0; i < 4; i++) {
      const generate = 1 ^ bit(g, i), propagate = 1 ^ bit(p, i);
      c = generate | (propagate & c);
      group = generate | (propagate & group);
      if (i < 3) expected['CN+' + 'XYZ'[i]] = c;
    }
    step({ ...pins(word('G', 4), g), ...pins(word('P', 4), p), CN: cn }, { ...expected, G: 1 ^ group });
  }
}

{
  const step = part('74x227');
  const q = word('Q', 4), d = word('D', 4);
  step({ CLR: 0, OE: 1, IRE: 1, ORE: 1, LDCK: 0, UNCK: 1, ...pins(d, 0) }, { IR: 1, OR: 0 });
  step({ CLR: 1 }, { IR: 1, OR: 0 });
  for (let index = 0; index < 17; index++) {
    step({ LDCK: 1, ...pins(d, 15 - index) }, { IR: 0 });
    step({ LDCK: 0 }, { IR: index < 15 ? 1 : 0, OR: 1, ...pins(q, 15, true) });
  }
  step({ IRE: 0, ORE: 0 }, { IR: 0, OR: 0 });
  step({ IRE: 1, ORE: 1, OE: 0 }, { OR: 1, ...pins(q, 15, true) });
  step({ OE: 1 }, pins(q, 15, true));
  for (let index = 0; index < 16; index++) {
    const current = 15 - index;
    step({ UNCK: 0 }, { OR: 0, ...pins(q, current, true) });
    step({ UNCK: 1 }, index === 15 ? { IR: 1, OR: 0 } : { IR: 1, OR: 1, ...pins(q, current - 1, true) });
  }
}

{
  const step = part('74x265');
  for (let lane = 1; lane <= 4; lane++) for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
    const dual = lane === 2 || lane === 3;
    const output = a & (dual ? b : 1);
    step({ [lane + 'A']: a, ...(dual ? { [lane + 'B']: b } : {}) }, { [lane + 'W']: output, [lane + 'Y']: 1 ^ output });
  }
}

for (const id of ['273', '374', '377', '574']) {
  const step = part('74x' + id);
  let previous = 0;
  const data = Array.from({ length: 8 }, (_, i) => (i + 1) + 'D');
  const out = data.map((_, i) => (i + 1) + 'Q');
  const ctrl = id === '273' ? { CLR: 1 } : id === '377' ? { CLKEN: 0 } : { OE: 0 };
  if (id === '273') step({ CLR: 0, CLK: 0 }, pins(out, 0));
  step({ ...ctrl, ...pins(data, 0), CLK: 0 });
  step({ CLK: 1 }, pins(out, 0));
  for (const code of [0x35, 0xa2, 0xff, 0x00]) {
    step({ ...pins(data, code), CLK: 0 }, pins(out, previous));
    step({ CLK: 1 }, pins(out, code));
    previous = code;
  }
  if (id === '377') {
    step({ CLKEN: 1, CLK: 0, ...pins(data, 255) }, pins(out, 0));
    step({ CLK: 1 }, pins(out, 0));
  }
  if (id === '374' || id === '574') {
    step({ OE: 1, CLK: 0, ...pins(data, 255) }, pins(out, 255, true));
    step({ CLK: 1 }, pins(out, 255, true));
    step({ OE: 0 }, pins(out, 255));
  }
}

{
  const step = part('74x280');
  step(pins([...'ABCDEFGHI'], 0), { EVEN: 1, ODD: 0 });
  for (let i = 0; i < 9; i++)
    step(pins([...'ABCDEFGHI'], 1 << i), { EVEN: 0, ODD: 1 });
  step(pins([...'ABCDEFGHI'], 255), { EVEN: 1, ODD: 0 });
}

for (const id of ['284', '285']) {
  const step = part('74x' + id);
  const out = word('Y', 4, id === '284' ? 4 : 0);
  const a = [...'ABCD'].map(letter => '1' + letter), b = [...'ABCD'].map(letter => '2' + letter);
  step({ GA: 1, GB: 0 }, pins(out, 15, true));
  for (let x = 0; x < 16; x++) for (let y = 0; y < 16; y++)
    step({ GA: 0, ...pins(a, x), ...pins(b, y) }, pins(out, (x * y) >> (id === '284' ? 4 : 0), true));
}

{
  const step = part('74x295');
  const out = ['QA', 'QB', 'QC', 'QD'];
  step({ ...pins([...'ABCD'], 6), 'LD/SH': 1, CLK: 1, OC: 1, SER: 1 });
  step({ CLK: 0 }, pins(out, 6));
  step({ CLK: 1, 'LD/SH': 0 }, pins(out, 6));
  step({ CLK: 0 }, pins(out, 13));
  step({ OC: 0 }, pins(out, 15, true));
}

{
  const step = part('74x381');
  const a = word('A', 4), b = word('B', 4), select = word('S', 3), out = word('F', 4);
  for (let mode = 0; mode < 8; mode++)
    for (let x = 0; x < 16; x++) for (let y = 0; y < 16; y++) for (let cn = 0; cn < 2; cn++) {
      const math = [null, y + (15 - x), x + (15 - y), x + y][mode];
      const f = [0, math + cn, math + cn, math + cn, x ^ y, x | y, x & y, 15][mode];
      const g = math == null ? X : Number(math < 16);
      const p = math == null ? X : Number(math !== 15);
      step({ ...pins(a, x), ...pins(b, y), ...pins(select, mode), CN: cn }, { ...pins(out, f), G: g, P: p });
    }
}

{
  const step = part('74x385');
  for (let lane = 1; lane <= 4; lane++) for (let sub = 0; sub <= 1; sub++) {
    const a = 9 + lane, b = 7;
    step({ CLR: 0, CLK: 0, [lane + 'S/A']: sub }, { [lane + 'SUM']: 0 });
    step({ CLR: 1 });
    for (let index = 0; index < 4; index++) {
      step({ CLK: 0, [lane + 'A']: bit(a, index), [lane + 'B']: bit(b, index) });
      step({ CLK: 1 }, { [lane + 'SUM']: bit(a + (sub ? -b : b), index) });
    }
  }
}

{
  const step = part('74x595');
  const q = [...'ABCDEFGH'].map(letter => 'Q' + letter);
  step({ SRCLR: 0, OE: 0, SRCLK: 0, RCLK: 0, SER: 1 }, { "QH'": 0 });
  step({ RCLK: 1 }, pins(q, 0));
  step({ SRCLR: 1, RCLK: 0 });
  step({ SRCLK: 1, RCLK: 1 }, pins(q, 0));
  step({ RCLK: 0 });
  step({ RCLK: 1 }, pins(q, 1));
  step({ OE: 1 }, pins(q, 255, true));
  step({ SRCLR: 0, OE: 0 }, { ...pins(q, 1), "QH'": 0 });
}

vectors.push(
  { id: 'pattern/sr_latch_nand', steps: [
    { drive: { '~{S}': 1, '~{R}': 0 }, expect: { Q: 0, '~{Q}': 1 } },
    { drive: { '~{R}': 1 }, expect: { Q: 0 } },
    { drive: { '~{S}': 0 }, expect: { Q: 1 } },
    { drive: { '~{S}': 1 }, expect: { Q: 1 } },
  ] },
  { id: 'pattern/d_latch', steps: [
    { drive: { D: 1, EN: 1 }, expect: { Q: 1 } },
    { drive: { EN: 0 }, expect: { Q: 1 } },
    { drive: { D: 0 }, expect: { Q: 1 } },
    { drive: { EN: 1 }, expect: { Q: 0 } },
  ] },
  { id: 'pattern/d_flipflop_edge', steps: [
    { drive: { D: 0, CLK: 0 }, expect: {} },
    { drive: { CLK: 1 }, expect: { Q: 0 } },
    { drive: { D: 1 }, expect: { Q: 0 } },
    { drive: { CLK: 0 }, expect: { Q: 0 } },
    { drive: { CLK: 1 }, expect: { Q: 1 } },
  ] },
);

addCombinationalVectors(part, pins);
addRoutingVectors(part, pins);
addStorageVectors(part, pins);
addCounterVectors(part, pins);
addBusVectors(part, pins);
addLegacyVectors(part, pins);
addRareVectors(part, pins);
addTimingVectors(part);

const pinout244 = vectors.find(vector => vector.id === '74x244');
pinout244.steps.push(
  { drive: { 19: 0, 11: 1, 13: 0, 15: 0, 17: 0 }, expect: { 3: 0, 5: 0, 7: 0, 9: 1 } },
  { drive: { 11: 0, 17: 1 }, expect: { 3: 1, 5: 0, 7: 0, 9: 0 } },
);

for (const { id, connect, timingTicks, steps } of vectors) {
  const circuit = new Circuit(), device = circuit.add('D', id, connect, timingTicks);
  for (const [index, { drive, expect }] of steps.entries()) {
    for (const [pin, value] of Object.entries(drive)) circuit.drive(device.net(pin), value);
    circuit.step();
    for (const [pin, value] of Object.entries(expect))
      assert.equal(device.read(pin), value, `${id} step ${index + 1} pin ${pin}`);
  }
}
assert.equal(new Set(vectors.map(scenario => scenario.id)).size, models.length);

const circuit = new Circuit();
const first = circuit.add('A', '74x125', { 3: 'bus' });
const second = circuit.add('B', '74x125', { 3: 'bus' });
const follower = circuit.add('C', '74x04', { 1: 'bus' });
circuit.pull('bus', Logic.High);
circuit.drive(first.net(1), 1);
circuit.drive(second.net(1), 1);
circuit.step();
assert.equal(follower.read(2), Logic.Low);
circuit.drive(first.net(2), 0);
circuit.drive(first.net(1), 0);
circuit.step();
assert.equal(follower.read(2), Logic.High);
circuit.drive(second.net(2), 1);
circuit.drive(second.net(1), 0);
circuit.step();
assert.equal(circuit.read('bus'), Logic.X);
assert.equal(follower.read(2), Logic.X);

if (process.argv[3]) writeFileSync(process.argv[3], JSON.stringify(vectors));
console.log(`${models.length} models, ${vectors.reduce((n, scenario) => n + scenario.steps.length, 0)} steps`);
