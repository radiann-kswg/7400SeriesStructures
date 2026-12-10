const Z = 3;
const names = (prefix, count, start = 0) => Array.from({ length: count }, (_, index) => prefix + (start + index));

export function addRoutingVectors(part, pins) {
  for (const id of ['42', '145']) {
    const step = part('74x' + id);
    for (let data = 0; data < 16; data++) {
      step(pins([...'ABCD'], data), pins(names('Y', 10), ~(1 << data), id === '145'));
    }
  }

  for (const id of ['137', '154', '237', '238']) {
    const step = part('74x' + id);
    const width = id === '154' ? 4 : 3;
    const latched = id === '137' || id === '237';
    const controls = id === '154' ? { E1: 0, E2: 0 }
      : latched ? { OE0: 1, OE1: 0 } : { G0: 0, G1: 0, G2: 1 };
    const invert = id === '137' || id === '154' ? -1 : 0;
    const address = names('A', width);
    const output = names('Y', 1 << width);
    for (let data = 0; data < output.length; data++) {
      step({ ...pins(address, data), ...controls, ...(latched ? { LE: 0 } : {}) }, pins(output, (1 << data) ^ invert));
      if (latched) {
        step({ LE: 1 }, pins(output, (1 << data) ^ invert));
        step(pins(address, data ^ 7), pins(output, (1 << data) ^ invert));
      }
    }
    for (const [pin, value] of Object.entries(controls)) {
      step({ ...controls, [pin]: value ^ 1 }, pins(output, invert));
    }
  }

  for (const id of ['147', '148']) {
    const step = part('74x' + id);
    const first = id === '147' ? 1 : 0;
    const count = id === '147' ? 9 : 8;
    const input = names('I', count, first);
    const output = id === '147' ? names('Y', 4) : names('A', 3);
    for (let active = 0; active < 1 << count; active++) {
      const highest = active ? 31 - Math.clz32(active) + first : 0;
      step({ ...pins(input, ~active), ...(id === '148' ? { EI: 0 } : {}) },
        { ...pins(output, ~highest), ...(id === '148' ? { GS: active ? 0 : 1, EO: active ? 1 : 0 } : {}) });
    }
    if (id === '148') step({ EI: 1 }, { ...pins(output, 7), GS: 1, EO: 1 });
  }

  for (const id of ['158', '258']) {
    const step = part('74x' + id);
    for (const choice of [0, 1]) {
      for (const value of [0, 1]) {
        for (let lane = 1; lane <= 4; lane++) {
          step({ [lane + 'A']: value, [lane + 'B']: value ^ 1, '~{G}': 0, '~{A}/B': choice },
            { [lane + 'Y']: value ^ choice ^ 1 });
          step({ '~{G}': 1 }, { [lane + 'Y']: id === '158' ? 1 : Z });
        }
      }
    }
  }

  for (const id of ['251', '253']) {
    const step = part('74x' + id);
    for (const bank of (id === '251' ? [''] : ['1', '2'])) {
      const input = id === '251' ? names('D', 8) : names(bank + 'I', 4);
      const address = id === '251' ? [...'ABC'] : ['S0', 'S1'];
      for (let select = 0; select < input.length; select++) {
        for (const datum of [0, 1]) {
          const code = datum ? 1 << select : ~(1 << select);
          step({ ...pins(input, code), ...pins(address, select), [bank + 'OE']: 0 },
            bank ? { [bank + 'Y']: datum } : { Y: datum, W: datum ^ 1 });
        }
      }
      step({ [bank + 'OE']: 1 }, bank ? { [bank + 'Y']: Z } : { Y: Z, W: Z });
    }
  }

  const adder = part('74x283');
  for (let a = 0; a < 16; a++) {
    for (let b = 0; b < 16; b++) {
      for (const carry of [0, 1]) {
        const sum = a + b + carry;
        adder({ ...pins(names('A', 4), a), ...pins(names('B', 4), b), CIN: carry },
          { ...pins(names('S', 4), sum), COUT: sum >> 4 });
      }
    }
  }

  for (const id of ['365', '366', '367', '368', '760']) {
    const step = part('74x' + id);
    const banks = id === '760' ? [4, 4] : ['367', '368'].includes(id) ? [4, 2] : [6];
    const inverted = id === '366' || id === '368';
    for (const [bank, lanes] of banks.entries()) {
      const prefix = banks.length === 1 ? '' : String(bank + 1);
      const controls = prefix ? { ['~{' + prefix + 'OE}']: 0 } : { '~{OE1}': 0, '~{OE2}': 0 };
      for (const [lane, input] of names(prefix + 'A', lanes, 1).entries()) {
        const y = prefix + 'Y' + (lane + 1);
        const output = id === '366' ? '~{' + y + '}' : y;
        for (const data of [0, 1]) {
          step({ ...controls, [input]: data }, { [output]: id === '760' && data ? Z : data ^ Number(inverted) });
          for (const gate of Object.keys(controls))
            step({ ...controls, [gate]: 1, [input]: data }, { [output]: Z });
        }
      }
    }
  }

  for (const id of ['521', '682', '688']) {
    const step = part('74x' + id);
    const gate = id === '521' ? 'G' : 'OE';
    for (const a of [0, 85, 170, 255]) {
      for (let b = 0; b < 256; b++) {
        step({ ...pins(names('P', 8), a), ...pins(names('Q', 8), b), ...(id === '682' ? {} : { [gate]: 0 }) },
          { EQ_N: Number(a !== b), ...(id === '682' ? { GT_N: Number(a <= b) } : {}) });
      }
    }
    if (id !== '682') step({ ...pins(names('P', 8), 255), [gate]: 1 }, { EQ_N: 1 });
  }
}
