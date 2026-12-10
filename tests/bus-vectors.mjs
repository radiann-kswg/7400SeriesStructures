const Z = 3;
const names = (prefix, count, start = 0) => Array.from({ length: count }, (_, index) => prefix + (start + index));

export function addBusVectors(part, pins) {
  for (const id of ['170', '670']) {
    const step = part('74x' + id);
    const data = names('D', 4), output = names('Q', 4);
    for (let i = 0; i < 4; i++) {
      step({ WE: 0, RE: 1, ...pins(['WA0', 'WA1'], i), ...pins(data, i * 3) }, pins(output, 15, true));
      step({ WE: 1 });
    }
    for (let i = 0; i < 4; i++)
      step({ RE: 0, ...pins(['RA0', 'RA1'], i) }, pins(output, i * 3, id === '170'));
    step({ WE: 0, ...pins(['WA0', 'WA1'], 0), ...pins(data, 5) }, pins(output, 9, id === '170'));
    step({ ...pins(['RA0', 'RA1'], 0) }, pins(output, 5, id === '170'));
  }

  for (const id of ['242', '243', '245', '620', '623', '640', '645', '646', '648']) {
    const step = part('74x' + id);
    const width = ['242', '243'].includes(id) ? 4 : 8;
    const mask = (1 << width) - 1;
    const inversion = ['242', '620', '640', '648'].includes(id) ? mask : 0;
    const a = names('A', width, 1), b = names('B', width, 1);
    const reg = ['646', '648'].includes(id);
    const independent = ['242', '243', '620', '623'].includes(id);
    const forward = ['242', '243'].includes(id) ? 0 : 1;
    const off = independent ? { AB: forward ^ 1, BA: forward }
      : { OE: 1, DIR: 0, ...(reg ? { CLKAB: 0, CLKBA: 0, SAB: 0, SBA: 0 } : {}) };
    const ab = independent ? { AB: forward, BA: forward } : { OE: 0, DIR: 1 };
    const ba = independent ? { AB: forward ^ 1, BA: forward ^ 1 } : { OE: 0, DIR: 0 };
    step(off, { ...pins(a, mask, true), ...pins(b, mask, true) });
    step({ ...ab, ...pins(a, 0x81) }, pins(b, 0x81 ^ inversion));
    if (independent) {
      step({ AB: forward, BA: forward ^ 1, ...pins(a, mask, true) },
        id === '242' ? { ...pins(a, mask, true), ...pins(b, mask, true) }
          : { ...pins(a, 0x81), ...pins(b, 0x81 ^ inversion) });
    }
    step({ ...ba, ...pins(a, mask, true), ...pins(b, 0x36) }, pins(a, 0x36 ^ inversion));
    step({ ...off, ...pins(b, mask, true) }, { ...pins(a, mask, true), ...pins(b, mask, true) });
    if (reg) {
      step({ ...pins(a, 0xa5), ...pins(b, 0x69), CLKAB: 1, CLKBA: 1 });
      step({ ...ab, ...pins(a, mask, true), ...pins(b, mask, true), SAB: 1 }, pins(b, 0xa5 ^ inversion));
      step({ ...ba, SBA: 1 }, pins(a, 0x69 ^ inversion));
    }
  }

  const heldBus = part('74x543');
  for (const [tx, rx] of ['AB', 'BA']) {
    const path = tx + rx, opposite = rx + tx;
    const send = names(tx, 8), receive = names(rx, 8);
    heldBus({ ['E' + opposite]: 1, ['OE' + path]: 1, ['E' + path]: 0, ['LE' + path]: 0,
      ...pins(send, 0x72), ...pins(receive, 255, true) }, pins(receive, 255, true));
    heldBus({ ['OE' + path]: 0 }, pins(receive, 0x72));
    heldBus({ ['LE' + path]: 1 }, pins(receive, 0x72));
    heldBus({ ...pins(send, 0x9f) }, pins(receive, 0x72));
    heldBus({ ['LE' + path]: 0 }, pins(receive, 0x9f));
  }

  const shift = part('74x299');
  const bus = [...'ABCDEFGH'];
  shift({ CLK: 0, CLR: 1, S0: 1, S1: 1, G1: 0, G2: 0, ...pins(bus, 0x65) });
  shift({ CLK: 1 }, { QA: 1, QH: 0 });
  shift({ CLK: 0, S0: 0, S1: 0, ...pins(bus, 255, true) }, pins(bus, 0x65));
  shift({ CLK: 1, S0: 1, SR: 1 }, pins(bus, 0xcb));
  shift({ CLK: 0, S0: 0, S1: 1, SL: 0 });
  shift({ CLK: 1 }, pins(bus, 0x65));
  shift({ G1: 1 }, pins(bus, 255, true));
  shift({ CLR: 0 }, { ...pins(bus, 255, true), QA: 0, QH: 0 });

  const mux = part('74x356');
  const select = names('S', 3), data = names('D', 8);
  mux({ CP: 0, LE: 0, OE1: 0, OE2: 0, OE3: 1, ...pins(data, 0x81), ...pins(select, 0) });
  mux({ CP: 1 }, { Y: 1, YN: 0 });
  mux({ CP: 0, LE: 1, ...pins(select, 1), ...pins(data, 2) }, { Y: 1, YN: 0 });
  mux({ LE: 0 }, { Y: 0, YN: 1 });
  mux({ CP: 1 }, { Y: 1, YN: 0 });
  mux({ OE3: 0 }, { Y: Z, YN: Z });

  const cascade = part('74x396');
  const input = names('D', 4, 1), first = names('1Q', 4, 1), second = names('2Q', 4, 1);
  cascade({ CLK: 0, G: 1, ...pins(input, 5) }, { ...pins(first, 0), ...pins(second, 0) });
  cascade({ CLK: 1 }, { ...pins(first, 0), ...pins(second, 0) });
  cascade({ CLK: 0, G: 0, ...pins(input, 14) }, pins(first, 5));
  cascade({ CLK: 1 }, { ...pins(first, 14), ...pins(second, 5) });

  const latch = part('74x841');
  const inputs = names('', 10, 1).map(i => i + 'D'), outputs = names('', 10, 1).map(i => i + 'Q');
  latch({ OE: 0, LE: 1, ...pins(inputs, 0x266) }, pins(outputs, 0x266));
  latch({ LE: 0, ...pins(inputs, 0x11c) }, pins(outputs, 0x266));
  latch({ OE: 1, LE: 1 }, pins(outputs, 1023, true));
  latch({ OE: 0 }, pins(outputs, 0x11c));
}
