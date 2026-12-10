import { definitions } from './catalog.generated.mjs';

export const Logic = Object.freeze({ Low: 0, High: 1, X: 2, Z: 3 });
const { Low, High, X, Z } = Logic;
const constants = new Map([['#0', Low], ['#1', High], ['#X', X], ['#Z', Z]]);
const pinFields = row => {
  const [pin, name, direction] = row.split('|');
  return Object.freeze({ pin, name, direction });
};
const catalog = new Map(definitions.map(([id, reference, ports, gates, initial]) =>
  [id, { model: Object.freeze({ id, reference, ports: Object.freeze(ports.map(pinFields)) }), gates, initial }]));
export const models = Object.freeze([...catalog.values()].map(entry => entry.model));

const binary = value => value === Low || value === High ? value : X;
const invert = value => value === Low ? High : value === High ? Low : X;

function fold(inputs, controlling) {
  if (inputs.includes(controlling)) return controlling;
  return inputs.every(value => value === 1 - controlling) ? 1 - controlling : X;
}

function resolve(previous, drive) {
  if (drive === Z || drive === previous) return previous;
  return previous === Z ? drive : X;
}

function combinational(op, inputs) {
  const [a, b, c] = inputs;
  switch (op) {
    case 'BUF': return binary(a);
    case 'DEFAULT': return binary(a === Z ? b : a);
    case 'NOT': return invert(a);
    case 'AND': return fold(inputs, Low);
    case 'NAND': return invert(fold(inputs, Low));
    case 'OR': return fold(inputs, High);
    case 'NOR': return invert(fold(inputs, High));
    case 'XOR': return inputs.every(value => value < X) ? inputs.reduce((sum, value) => sum ^ value, 0) : X;
    case 'MUX': return a === Low ? binary(b) : a === High ? binary(c) : b === c ? binary(b) : X;
    case 'TRI': return b === Low ? Z : b === High ? binary(a) : X;
    case 'OC': return a === High ? Z : binary(a);
    default: throw new Error('Unsupported operation ' + op);
  }
}

const timedOperations = ['OSC', 'PULSE', 'PULSE_ONCE', 'PULSE_NO_CLEAR'];

function nextTimed(op, [enable, clear], previous, ticks, advance) {
  let remaining = Math.max(0, previous.remaining - Number(advance));
  if (op === 'OSC') {
    let q = previous.q;
    if (enable !== High) {
      q = invert(enable);
      remaining = 0;
    } else if (!remaining) {
      q = previous.clock === High ? invert(q) : Low;
      remaining = ticks;
    }
    return { q, qn: invert(q), clock: enable, remaining };
  }

  let armed = previous.armed;
  if (clear !== High) {
    armed = clear === Low && (armed || enable === Low);
    const q = clear === Low ? Low : X;
    return { q, qn: invert(q), clock: enable, clear, remaining: 0, armed };
  }
  const clearReleased = previous.clear === Low;
  const trigger = previous.clock === Low || (clearReleased && op !== 'PULSE_NO_CLEAR' &&
    (op !== 'PULSE_ONCE' || armed));
  if (enable === High && trigger && (op !== 'PULSE_ONCE' || !remaining)) remaining = ticks;
  const q = remaining > 0 ? High : Low;
  return { q, qn: invert(q), clock: enable, clear, remaining, armed: false };
}

function nextMemory(op, [d, trigger, pre, clr], previous) {
  const { q, qn, clock } = previous;
  const edge = op === 'FALL' ? clock === High && trigger === Low : clock === Low && trigger === High;
  if (op === 'LATCH') {
    const value = trigger === High ? binary(d) : trigger === Low || q === binary(d) ? q : X;
    return { q: value, qn: invert(value), clock: trigger };
  }
  if (pre === Low && clr === Low) return { q: High, qn: High, clock: trigger };
  let value = q;
  if (pre === Low && clr === High) value = High;
  else if (pre === High && clr === Low) value = Low;
  else if (pre !== High || clr !== High) value = X;
  else if (edge) value = binary(d);
  else if (q === High && qn === High) value = X;
  return { q: value, qn: invert(value), clock: trigger };
}

export class Circuit {
  #instances = new Set();
  #nodes = [];
  #drives = new Map();
  #pulls = new Map();
  #nets = new Set(constants.keys());
  #values = new Map(constants);

  add(instance, modelId, connections = {}, timingTicks = null) {
    if (typeof instance !== 'string' || !instance || instance.startsWith('#') || instance.includes('/@') ||
        this.#instances.has(instance))
      throw new RangeError('Invalid or duplicate instance name: ' + instance);
    const entry = catalog.get(modelId);
    if (!entry) throw new RangeError('Unknown model: ' + modelId);
    const ports = new Map(entry.model.ports.map(port => [port.pin, port]));
    if (timingTicks !== null) {
      const channels = entry.gates.filter(row => timedOperations.includes(row.split('|', 1)[0])).length;
      if (!Array.isArray(timingTicks) || timingTicks.length !== channels ||
          Array.from(timingTicks).some(tick => !Number.isInteger(tick) || tick < 1 || tick > 0x7fffffff))
        throw new RangeError('Provide a positive tick count for each timing channel');
    }
    const assigned = new Map();
    for (const [pin, net] of Object.entries(connections)) {
      const port = ports.get(pin);
      if (!port || ['power', 'ground', 'nc', 'expander', 'analog'].includes(port.direction))
        throw new RangeError('Pin cannot be connected: ' + pin);
      if (typeof net !== 'string' || !net || net.startsWith('#') || net.includes('/@'))
        throw new RangeError('Invalid net name: ' + net);
      assigned.set(pin, net);
    }
    const terminal = key => {
      const port = ports.get(String(key));
      if (!port) throw new RangeError('Unknown pin: ' + key);
      if (port.direction === 'power') return '#1';
      if (port.direction === 'ground') return '#0';
      if (port.direction === 'analog') return '#Z';
      return assigned.get(port.pin) ?? instance + '.' + port.pin;
    };
    const wire = key => {
      if (constants.has(key)) return key;
      const net = ports.has(key) ? terminal(key) : instance + '/@' + key;
      this.#nets.add(net);
      return net;
    };
    for (const pin of ports.keys()) wire(pin);
    let channel = 0;
    for (const row of entry.gates) {
      const [op, output, input] = row.split('|');
      const ticks = timedOperations.includes(op) ? (timingTicks?.[channel++] ?? 1) : 0;
      const sequential = ticks > 0 || ['RISE', 'FALL', 'LATCH'].includes(op);
      const memory = sequential ? { q: entry.initial, qn: invert(entry.initial), clock: X, clear: X, remaining: 0, armed: false } : null;
      this.#nodes.push({ op, output: output.split(' ').map(wire), input: input.split(' ').map(wire), memory, ticks });
    }
    this.#instances.add(instance);
    return Object.freeze({ model: entry.model, net: terminal, read: pin => this.read(terminal(pin)) });
  }

  drive(net, value) {
    this.#assertNet(net);
    if (![Low, High, X, Z].includes(value)) throw new RangeError('Invalid logic value');
    if (value === Z) this.#drives.delete(net);
    else this.#drives.set(net, value);
  }

  pull(net, value) {
    this.#assertNet(net);
    if (![Low, High, Z].includes(value)) throw new RangeError('Pull value must be Low, High or Z');
    if (value === Z) this.#pulls.delete(net);
    else this.#pulls.set(net, value);
  }

  #assertNet(net) {
    if (!this.#nets.has(net) || constants.has(net)) throw new RangeError('Net cannot be driven: ' + net);
  }

  read(net) {
    if (!this.#nets.has(net)) throw new RangeError('Unknown net: ' + net);
    return this.#values.get(net) ?? Z;
  }

  step() {
    let values = this.#values;
    const sequential = this.#nodes.filter(node => node.memory);
    let memory = new Map(sequential.map(node => [node, node.memory]));
    for (let round = 0; round < 512; round++) {
      values = this.#settle(values, memory);
      const next = new Map(sequential.map(node => {
        const input = node.input.map(net => values.get(net) ?? Z);
        const previous = memory.get(node);
        const state = node.ticks
          ? nextTimed(node.op, input, previous, node.ticks, round === 0)
          : nextMemory(node.op, input, previous);
        return [node, state];
      }));
      const changed = sequential.some(node => {
        const before = memory.get(node), after = next.get(node);
        return before.q !== after.q || before.qn !== after.qn;
      });
      memory = next;
      if (changed) continue;
      this.#values = values;
      for (const [node, state] of memory) node.memory = state;
      return;
    }
    throw new Error('Sequential circuit did not settle');
  }

  #settle(values, memory) {
    for (let pass = 0; pass < 512; pass++) {
      const next = new Map(this.#drives);
      const emit = (net, value) => next.set(net, resolve(next.get(net) ?? Z, value));
      for (const node of this.#nodes) {
        const state = memory.get(node);
        if (state) {
          emit(node.output[0], state.q);
          if (node.output.length === 2) emit(node.output[1], state.qn);
        } else {
          emit(node.output[0], combinational(node.op, node.input.map(net => values.get(net) ?? Z)));
        }
      }
      for (const [net, value] of this.#pulls)
        if ((next.get(net) ?? Z) === Z) next.set(net, value);
      for (const [net, value] of constants) next.set(net, value);
      if ([...this.#nets].every(net => (values.get(net) ?? Z) === (next.get(net) ?? Z))) return next;
      values = next;
    }
    throw new Error('Combinational circuit did not settle');
  }
}
