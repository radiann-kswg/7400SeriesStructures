const Z = 3;
const names = (prefix, count) => Array.from({ length: count }, (_, bit) => prefix + bit);

export function addLegacyVectors(part, pins) {
  for (const [id, width, inputs, solve] of [
    ['15', 3, 'ABC', n => n === 7 ? Z : 0],
    ['34', 6, 'A', n => n],
    ['36', 4, 'AB', n => Number(n === 0)],
    ['40', 2, 'ABCD', n => Number(n !== 15)],
    ['386', 4, 'AB', n => Number(n === 1 || n === 2)],
  ]) {
    const step = part('74x' + id);
    for (let lane = 1; lane <= width; lane++) {
      for (let n = 0; n < 1 << inputs.length; n++)
        step(pins([...inputs].map(pin => lane + pin), n), { [lane + 'Y']: solve(n) });
    }
  }

  for (const id of ['50', '51', '53', '54', '64']) {
    const step = part('74x' + id);
    const groups = {
      50: [['1', ['AB', 'CD']], ['2', ['AB', 'CD']]],
      51: [['1', ['ABC', 'DEF']], ['2', ['AB', 'CD']]],
      53: [['', ['AB', 'CD', 'EF', 'GH']]],
      54: [['', ['AB', 'CDE', 'FGH', 'IJ']]],
      64: [['', ['ABCD', 'EF', 'GHI', 'JK']]],
    };
    for (const [prefix, terms] of groups[id]) {
      const output = prefix + 'Y';
      const inputs = terms.flatMap(term => [...term].map(letter => prefix + letter));
      step(pins(inputs, 0), { [output]: 1 });
      let shift = 0;
      for (const term of terms) {
        const selected = ((1 << term.length) - 1) << shift;
        step(pins(inputs, selected), { [output]: 0 });
        step(pins(inputs, selected ^ (1 << shift)), { [output]: 1 });
        shift += term.length;
      }
      step(pins(inputs, 0), { [output]: 1 });
    }
    if (id === '50' || id === '53') {
      const output = id === '50' ? '1Y' : 'Y';
      step({ X: 1, XN: 0 }, { [output]: 0 });
      step({ X: 0, XN: 1 }, { [output]: 1 });
      step({ X: Z, XN: Z }, { [output]: 1 });
    }
  }

  const expander = part('74x60');
  for (const lane of [1, 2]) {
    for (let n = 0; n < 16; n++)
      expander(pins([...'ABCD'].map(pin => lane + pin), n), { [lane + 'X']: Number(n === 15), [lane + 'XN']: Number(n !== 15) });
  }
  const expanded = part('74x23');
  expanded({ ...pins(['1A', '1B', '1C', '1D'], 0), '1G': 0, '1X': 1, '1XN': 0 }, { '1Y': 0 });
  expanded({ '1X': 0, '1XN': 1 }, { '1Y': 1 });

  const compare = part('74x85');
  for (let a = 0; a < 16; a++) {
    for (let b = 0; b < 16; b++) {
      for (let flags = 0; flags < 8; flags++) {
        const eq = (flags >> 1) & 1;
        const gt = Number(a > b || (a === b && !eq && !(flags & 1)));
        const lt = Number(a < b || (a === b && !eq && !(flags & 4)));
        compare({ ...pins(names('A', 4), a), ...pins(names('B', 4), b), ...pins(['LT_IN', 'EQ_IN', 'GT_IN'], flags) },
          { GT: gt, LT: lt, EQ: a === b ? eq : 0 });
      }
    }
  }

  const cathode = part('74x141');
  for (let n = 0; n < 16; n++)
    cathode(pins([...'ABCD'], n), pins(names('Y', 10), ~(1 << n), true));

  for (const id of ['47', '247', '249']) {
    const step = part('74x' + id);
    const segments = [...'abcdefg'];
    const font = [0x3f, 6, 0x5b, 0x4f, 0x66, 0x6d, 0x7c, 7, 0x7f, 0x67, 0x58, 0x4c, 0x62, 0x69, 0x78, 0];
    if (id !== '47') {
      font[6] = 0x7d;
      font[9] = 0x6f;
    }
    const out = pattern => pins(segments, id === '249' ? pattern : ~pattern, true);
    for (let n = 0; n < 16; n++)
      step({ ...pins([...'ABCD'], n), LT: 1, RBI: 1, BI_RBO: Z }, { ...out(font[n]), BI_RBO: Z });
    step({ LT: 0 }, out(127));
    step({ BI_RBO: 0 }, out(0));
    step({ BI_RBO: Z, LT: 1, RBI: 0, ...pins([...'ABCD'], 0) }, { ...out(0), BI_RBO: 0 });
    step({ A: 1 }, { ...out(6), BI_RBO: Z });
  }

  const mux = part('74x725');
  for (let lane = 0; lane < 4; lane++) {
    for (let select = 0; select < 4; select++) {
      const input = [...'abcd'].map(letter => 'D' + lane + letter);
      mux({ ...pins(input, 1 << select), ...pins(['S0', 'S1'], select) }, { ['Q' + lane]: 1 });
      mux(pins(input, ~(1 << select)), { ['Q' + lane]: 0 });
    }
  }
}
