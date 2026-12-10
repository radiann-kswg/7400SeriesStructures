const Q = [...'ABCD'].map(letter => 'Q' + letter);
const Q8 = [...'ABCDEFGH'].map(letter => 'Q' + letter);

export function addCounterVectors(part, pins) {
  for (const id of ['161', '162', '163']) {
    const step = part('74x' + id);
    const top = id === '162' ? 9 : 15;
    step({ ...pins([...'ABCD'], top - 1), LOAD: 0, CLR: 1, ENP: 0, ENT: 1, CLK: 0 });
    step({ CLK: 1 }, { ...pins(Q, top - 1), RCO: 0 });
    step({ LOAD: 1, ENP: 1, CLK: 0 }, pins(Q, top - 1));
    step({ CLK: 1 }, { ...pins(Q, top), RCO: 1 });
    step({ ENT: 0 }, { ...pins(Q, top), RCO: 0 });
    step({ CLK: 0, ENT: 1 }, { ...pins(Q, top), RCO: 1 });
    step({ CLK: 1 }, { ...pins(Q, 0), RCO: 0 });
    step({ CLK: 0, LOAD: 0, ...pins([...'ABCD'], 7) });
    step({ CLK: 1 }, pins(Q, 7));
    step({ CLR: 0, CLK: 0 }, pins(Q, id === '161' ? 0 : 7));
    step({ CLK: 1 }, pins(Q, 0));
  }

  for (const id of ['190', '191', '192', '193']) {
    const ownClocks = id === '192' || id === '193';
    const decimal = id === '190' || id === '192';
    const top = decimal ? 9 : 15;
    const step = part('74x' + id);
    const up = ownClocks ? 'UP' : 'CLK';
    const down = ownClocks ? 'DOWN' : 'CLK';
    step({ LOAD: 0, ...pins([...'ABCD'], top - 1),
      ...(ownClocks ? { UP: 1, DOWN: 1, CLR: 0 } : { CLK: 1, DOWN: 0, CTEN: 0 }) }, pins(Q, top - 1));
    step({ LOAD: 1, [up]: 0 }, pins(Q, top - 1));
    step({ [up]: 1 }, pins(Q, top));
    step({ [up]: 0 }, { ...pins(Q, top), ...(ownClocks ? { CO: 0 } : { RCO: 0, MAXMIN: 1 }) });
    step({ [up]: 1 }, pins(Q, 0));
    if (!ownClocks) step({ DOWN: 1 }, { MAXMIN: 1 });
    step({ [down]: 0 }, { ...pins(Q, 0), ...(ownClocks ? { BO: 0 } : { RCO: 0 }) });
    step({ [down]: 1 }, pins(Q, top));
    if (decimal) {
      step({ LOAD: 0, ...pins([...'ABCD'], 11) }, pins(Q, 11));
      step({ LOAD: 1, [down]: 0 });
      step({ [down]: 1 }, pins(Q, 10));
      if (!ownClocks) step({ DOWN: 0 });
      step({ [up]: 0 });
      step({ [up]: 1 }, pins(Q, 9));
    }
    if (ownClocks) step({ CLR: 1 }, pins(Q, 0));
  }

  for (const id of ['90', '293', '390', '393']) {
    const two = id === '390' || id === '393';
    const decimal = id === '90' || id === '390';
    const connections = { '90': { 1: 'qa', 12: 'qa' }, '293': { 9: 'qa', 11: 'qa' },
      '390': { 3: 'qa1', 4: 'qa1', 12: 'qa2', 13: 'qa2' }, '393': {} };
    const step = part('74x' + id, connections[id]);
    for (const prefix of (two ? ['1', '2'] : [''])) {
      const clock = prefix + (id === '393' ? 'CLK' : 'CKA');
      const q = Q.map(name => prefix + name);
      const cleared = two ? { [prefix + 'CLR']: 1 }
        : { R01: 1, R02: 1, ...(id === '90' ? { R91: 0, R92: 0 } : {}) };
      const active = two ? { [prefix + 'CLR']: 0 } : { R01: 0 };
      step({ ...cleared, [clock]: 1 }, pins(q, 0));
      step(active, pins(q, 0));
      for (let count = 1; count < 19; count++) {
        const modulus = decimal ? 10 : 16;
        step({ [clock]: 0 }, pins(q, count % modulus));
        step({ [clock]: 1 }, pins(q, count % modulus));
      }
      if (id === '90') step({ R91: 1, R92: 1, R01: 1, R02: 1 }, pins(q, 9));
    }
  }

  const serial164 = part('74x164');
  let expected = 0;
  serial164({ CLK: 0, CLR: 0 }, pins(Q8, expected));
  for (const [a, b] of [[1, 1], [1, 0], [0, 1], [1, 1], [0, 0], [1, 0], [1, 1], [1, 1]]) {
    serial164({ CLK: 0, CLR: 1, A: a, B: b }, pins(Q8, expected));
    expected = (expected << 1) | (a & b);
    serial164({ CLK: 1 }, pins(Q8, expected));
  }
  serial164({ CLR: 0 }, pins(Q8, 0));

  for (const id of ['165', '166', '597']) {
    const step = part('74x' + id);
    const storage = id === '597';
    const type165 = id === '165';
    const clock = storage ? 'SHCP' : 'CLK';
    const data = storage ? 'DS' : 'SER';
    const load = storage ? 'PL' : 'LOAD';
    const q = storage ? 'Q7' : 'QH';
    const parallel = storage ? [...'01234567'].map(i => 'D' + i) : [...'ABCDEFGH'];
    const code = 0x9a;
    const out = value => ({ [q]: value, ...(type165 ? { QHN: value ^ 1 } : {}) });
    const controls = storage ? { MR: 1, STCP: 0 } : type165 ? { INH: 0 } : { INH: 0, CLR: 1 };
    step({ ...pins(parallel, code), [load]: storage ? 1 : 0, [clock]: 0, ...controls }, type165 ? out(1) : {});
    if (storage) step({ STCP: 1 });
    if (storage) step({ PL: 0 }, out(1));
    if (id === '166') step({ CLK: 1 }, out(1));
    step({ [load]: 1, [clock]: 0 }, out(1));
    for (let count = 1; count <= 8; count++) {
      const incoming = Number(count === 1);
      step({ [clock]: 0, [data]: incoming });
      step({ [clock]: 1 }, out(count === 8 ? 1 : (code >> (7 - count)) & 1));
    }
    if (id === '166') step({ CLR: 0 }, out(0));
    if (storage) {
      step({ MR: 0 }, out(0));
      step({ PL: 0 }, out(2));
      step({ MR: 1, PL: 1 }, out(2));
    }
  }

  const universal = part('74x194');
  const q4 = [...'0123'].map(i => 'Q' + i);
  universal({ CP: 0, MR: 0 }, pins(q4, 0));
  universal({ CP: 1, MR: 1, S0: 1, S1: 1, ...pins([...'0123'].map(i => 'D' + i), 10) }, pins(q4, 10));
  universal({ CP: 0, S1: 0, DSR: 1 });
  universal({ CP: 1 }, pins(q4, 5));
  universal({ CP: 0, S1: 1, S0: 0, DSL: 1 });
  universal({ CP: 1 }, pins(q4, 10));
  universal({ CP: 0, S1: 0 });
  universal({ CP: 1 }, pins(q4, 10));

  for (const id of ['298', '399']) {
    const step = part('74x' + id);
    const edge = Number(id === '399');
    step({ CLK: edge ^ 1, WS: 0, ...pins([...'ABCD'].map(x => x + '1'), 12), ...pins([...'ABCD'].map(x => x + '2'), 3) });
    step({ CLK: edge }, pins(Q, 12));
    step({ WS: 1, CLK: edge ^ 1 }, pins(Q, 12));
    step({ CLK: edge }, pins(Q, 3));
  }

  const buffered = part('74x590');
  buffered({ CCLR: 0, CCKEN: 0, CCK: 0, RCK: 0, G: 0 }, { RCO: 1 });
  buffered({ RCK: 1 }, pins(Q8, 0));
  buffered({ CCLR: 1, CCK: 1 }, pins(Q8, 0));
  buffered({ CCK: 0, RCK: 0 });
  buffered({ CCK: 1, RCK: 1 }, pins(Q8, 1));
  buffered({ G: 1 }, pins(Q8, 255, true));

  const preload = part('74x592');
  preload({ CCLR: 0, CLOAD: 1, CCK: 0, CCKEN: 0, RCK: 0, ...pins([...'ABCDEFGH'], 254) }, { RCO: 1 });
  preload({ RCK: 1, CCLR: 1, CLOAD: 0 }, { RCO: 1 });
  preload({ CLOAD: 1, CCK: 1 }, { RCO: 0 });
  preload({ CCK: 0, CCKEN: 1 }, { RCO: 0 });
  preload({ CCK: 1 }, { RCO: 0 });
  preload({ CCLR: 0 }, { RCO: 1 });
}
