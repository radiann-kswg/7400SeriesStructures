const Z = 3;
const names = (prefix, count, start = 0) => Array.from({ length: count }, (_, bit) => prefix + (bit + start));
const q4 = [...'ABCD'].map(letter => 'Q' + letter);

export function addRareVectors(part, pins) {
  for (const id of ['113', '276', '5074']) {
    const step = part('74x' + id);
    const pos = id === '5074';
    const shared = id === '276';
    for (let lane = 1; lane <= (shared ? 4 : 2); lane++) {
      const clk = lane + 'CLK', q = lane + 'Q';
      const preset = shared ? 'PRE' : lane + 'PRE';
      const clear = shared ? 'CLR' : lane + 'CLR';
      const out = value => ({ [q]: value, ...(shared ? {} : { [q + 'N']: value ^ 1 }) });
      const quiet = Number(!pos);
      step({ [clk]: quiet, [preset]: 0, ...(id === '113' ? {} : { [clear]: 1 }) }, out(1));
      step({ [preset]: 1 }, out(1));
      const data = pos ? { [lane + 'D']: 0 } : { [lane + 'J']: 0, [lane + (shared ? 'KN' : 'K')]: Number(!shared) };
      step(data, out(1));
      step({ [clk]: quiet ^ 1 }, out(0));
      step({ [clk]: quiet }, out(0));
      if (id !== '113') step({ [clear]: 0 }, out(0));
    }
  }

  const alu = part('74x181');
  for (let a = 0; a < 16; a += 3) {
    for (let b = 0; b < 16; b++) {
      const nb = b ^ 15;
      const arithmetic = [a, a | b, a | nb, 15, a + (a & nb), (a | b) + (a & nb),
        a + nb, 15 + (a & nb), a + (a & b), a + b, (a | nb) + (a & b), 15 + (a & b),
        a + a, (a | b) + a, (a | nb) + a, 15 + a];
      const logical = [~a, ~(a | b), ~a & b, 0, ~(a & b), ~b, a ^ b, a & nb, ~a | b,
        ~(a ^ b), b, a & b, 15, a | nb, a | b, a];
      for (let mode = 0; mode < 16; mode++) {
        const drive = { ...pins(names('A', 4), a), ...pins(names('B', 4), b), ...pins(names('S', 4), mode) };
        const p = a | (mode & 1 ? b : 0) | (mode & 2 ? nb : 0);
        for (const cin of [0, 1]) {
          const result = arithmetic[mode] + (cin ^ 1);
          alu({ ...drive, CN: cin, M: 0 }, {
            ...pins(names('F', 4), result), CN4: Number(result < 16), EQ: (result & 15) === 15 ? Z : 0,
            P: Number(p !== 15), G: Number(arithmetic[mode] < 16),
          });
        }
        alu({ ...drive, M: 1 }, pins(names('F', 4), logical[mode]));
      }
    }
  }

  const mul = part('74x274');
  for (let a = 0; a < 16; a++) {
    for (let b = 0; b < 16; b++) {
      mul({ GA: 0, GB: 0, ...pins([...'ABCD'].map(x => '1' + x), a),
        ...pins([...'ABCD'].map(x => '2' + x), b) }, pins(names('Y', 8), a * b));
    }
  }
  mul({ GA: 1 }, pins(names('Y', 8), 255, true));
  mul({ GA: 0, GB: 1 }, pins(names('Y', 8), 255, true));

  const addSub = part('74x382');
  for (const a of [0, 3, 7, 8, 9, 15]) {
    for (const b of [0, 1, 6, 8, 10, 15]) {
      for (let mode = 0; mode < 8; mode++) {
        for (const cin of [0, 1]) {
          const inputs = { CN: cin, ...pins(names('A', 4), a), ...pins(names('B', 4), b), ...pins(names('S', 3), mode) };
          const sum = [0, b + (a ^ 15) + cin, a + (b ^ 15) + cin, a + b + cin, a ^ b, a | b, a & b, 15][mode];
          const signed = x => (x ^ 8) - 8;
          const s = mode === 1 ? signed(b) - signed(a) + cin - 1
            : mode === 2 ? signed(a) - signed(b) + cin - 1 : signed(a) + signed(b) + cin;
          addSub(inputs, { ...pins(names('F', 4), sum), CN4: mode >= 1 && mode <= 3 ? sum >> 4 : 2,
            OVR: mode >= 1 && mode <= 3 ? Number(s < -8 || s > 7) : 2 });
        }
      }
    }
  }

  const reg195 = part('74x195');
  reg195({ CLR: 0, CLK: 0 }, { ...pins(q4, 0), QDN: 1 });
  reg195({ CLR: 1, LOAD: 0, ...pins([...'ABCD'], 9), CLK: 1 }, { ...pins(q4, 9), QDN: 0 });
  reg195({ CLK: 0, LOAD: 1, J: 1, KN: 0 });
  reg195({ CLK: 1 }, { ...pins(q4, 2), QDN: 1 });
  reg195({ CLK: 0 });
  reg195({ CLK: 1 }, { ...pins(q4, 5), QDN: 1 });

  const reg395 = part('74x395');
  reg395({ CLK: 1, LOAD: 1, CLR: 0, OC: 0 }, { ...pins(q4, 0), QD_SERIAL: 0 });
  reg395({ CLR: 1, ...pins([...'ABCD'], 13), CLK: 0 }, { ...pins(q4, 13), QD_SERIAL: 1 });
  reg395({ CLK: 1, LOAD: 0, SER: 0, OC: 1 }, { ...pins(q4, 15, true), QD_SERIAL: 1 });
  reg395({ CLK: 0 }, { ...pins(q4, 15, true), QD_SERIAL: 1 });
  reg395({ OC: 0 }, pins(q4, 10));

  const cnt = part('74x461');
  const outputs = names('Q', 8);
  cnt({ CLK: 0, I0: 0, I1: 0, OC: 0 });
  cnt({ CLK: 1 }, { ...pins(outputs, 0), CO: 1 });
  cnt({ CLK: 0, I1: 1, ...pins(names('D', 8), 254) });
  cnt({ CLK: 1 }, { ...pins(outputs, 254), CO: 1 });
  cnt({ CLK: 0, I0: 1, CI: 0 });
  cnt({ CLK: 1 }, { ...pins(outputs, 255), CO: 0 });
  cnt({ CLK: 0, CI: 1 });
  cnt({ CLK: 1, OC: 1 }, { ...pins(outputs, 255, true), CO: 0 });
  cnt({ OC: 0, CLK: 0, CI: 0, I1: 0 });
  cnt({ CLK: 1 }, { ...pins(outputs, 255), CO: 0 });

  for (const id of ['825', '845']) {
    const step = part('74x' + id);
    const latch = id === '845';
    const input = names('', 8, Number(latch)).map(i => i + 'D');
    const output = names('', 8, Number(latch)).map(i => i + 'Q');
    const clk = latch ? 'LE' : 'CLK';
    step({ OC1: 0, OC2: 0, OC3: 0, CLR: 0, [clk]: 0, ...(latch ? { PRE: 1 } : { EN: 0 }) }, pins(output, 0));
    step({ CLR: 1, [clk]: 1, ...pins(input, 0x96) }, pins(output, 0x96));
    step({ [clk]: 0, ...pins(input, 0x17) }, pins(output, 0x96));
    for (const gate of ['OC1', 'OC2', 'OC3']) {
      step({ [gate]: 1 }, pins(output, 255, true));
      step({ [gate]: 0 }, pins(output, 0x96));
    }
    if (latch) {
      step({ PRE: 0, CLR: 0 }, pins(output, 255));
      step({ PRE: 1 }, pins(output, 0));
    } else {
      step({ EN: 1, CLK: 1 }, pins(output, 0x96));
    }
  }

  const buffer = part('74x1244');
  for (const bank of [1, 2]) {
    const q = names(bank + 'Y', 4, 1);
    buffer({ [bank + 'OE']: 0, ...pins(names(bank + 'A', 4, 1), 5) }, pins(q, 5));
    buffer({ [bank + 'OE']: 1 }, pins(q, 15, true));
  }
}
