const highZ = 3;
const bit = (word, index) => (word >> index) & 1;
const names = (prefix, count) => Array.from({ length: count }, (_, index) => prefix + index);

export function addCombinationalVectors(part, pins) {
  for (const [id, lanes, inputs, evaluate] of [
    ['02', 4, 'AB', x => Number(x === 0)],
    ['03', 4, 'AB', x => x === 3 ? 0 : highZ],
    ['05', 6, 'A', x => x ? 0 : highZ],
    ['06', 6, 'A', x => x ? 0 : highZ],
    ['07', 6, 'A', x => x ? highZ : 0],
    ['09', 4, 'AB', x => x === 3 ? highZ : 0],
    ['11', 3, 'ABC', x => Number(x === 7)],
    ['12', 3, 'ABC', x => x === 7 ? 0 : highZ],
    ['26', 4, 'AB', x => x === 3 ? 0 : highZ],
    ['27', 3, 'ABC', x => Number(x === 0)],
    ['32', 4, 'AB', x => Number(x !== 0)],
    ['33', 4, 'AB', x => x ? 0 : highZ],
    ['37', 4, 'AB', x => Number(x !== 3)],
    ['38', 4, 'AB', x => x === 3 ? 0 : highZ],
    ['86', 4, 'AB', x => Number(x === 1 || x === 2)],
    ['136', 4, 'AB', x => x === 1 || x === 2 ? highZ : 0],
    ['260', 2, 'ABCDE', x => Number(x === 0)],
    ['804', 6, 'AB', x => Number(x !== 3)],
    ['1004', 6, 'A', x => 1 ^ x],
    ['1034', 6, 'A', x => x],
    ['20', 2, 'ABCD', x => Number(x !== 15)],
    ['132', 4, 'AB', x => Number(x !== 3)],
  ]) {
    const step = part('74x' + id);
    for (let lane = 1; lane <= lanes; lane++) {
      for (let value = 0; value < 1 << inputs.length; value++) {
        step(pins([...inputs].map(letter => lane + letter), value), { [lane + 'Y']: evaluate(value) });
      }
    }
  }

  const nand8 = part('74x30');
  for (let value = 0; value < 256; value++) {
    nand8(pins([...'ABCDEFGH'], value), { Y: Number(value !== 255) });
  }

  const buffer126 = part('74x126');
  for (let lane = 1; lane <= 4; lane++) {
    for (let mode = 0; mode < 4; mode++) {
      buffer126(pins([lane + 'OE', lane + 'A'], mode),
        { [lane + 'Y']: bit(mode, 0) ? bit(mode, 1) : highZ });
    }
  }

  const nand13 = part('74x133');
  const nand13Input = [...'ABCDEFGHIJKLM'];
  nand13(pins(nand13Input, 0x1fff), { Y: 0 });
  for (let bit = 0; bit < 13; bit++) {
    nand13(pins(nand13Input, 0x1fff ^ (1 << bit)), { Y: 1 });
  }

  const decoder138 = part('74x138');
  for (let gates = 0; gates < 8; gates++) {
    for (let address = 0; address < 8; address++) {
      decoder138({ ...pins([...'ABC'], address), ...pins(['G1', '~{G2A}', '~{G2B}'], gates) },
        pins(names('Y', 8).map(name => '~{' + name + '}'), gates === 1 ? ~(1 << address) : 255));
    }
  }

  for (const id of ['139', '155', '156']) {
    const step = part('74x' + id);
    for (const bank of [1, 2]) {
      const select = id === '139' ? [bank + 'A', bank + 'B'] : ['A', 'B'];
      const output = names(bank + 'Y', 4).map(name => '~{' + name + '}');
      for (let inhibit = 0; inhibit < 2; inhibit++) {
        for (let datum = 0; datum < (id === '139' ? 1 : 2); datum++) {
          const gate = { ['~{' + bank + 'G}']: inhibit };
          if (id !== '139') gate[bank === 1 ? '1C' : '~{2C}'] = datum;
          const enabled = inhibit === 0 && (id === '139' || datum === Number(bank === 1));
          for (let address = 0; address < 4; address++) {
            step({ ...gate, ...pins(select, address) }, pins(output, enabled ? ~(1 << address) : 15, id === '156'));
          }
        }
      }
    }
  }

  const select151 = part('74x151');
  for (let address = 0; address < 8; address++) {
    for (let datum = 0; datum < 2; datum++) {
      const d = datum ? 1 << address : ~(1 << address);
      select151({ '~{G}': 0, ...pins([...'ABC'], address), ...pins(names('D', 8), d) }, { Y: datum, W: 1 ^ datum });
      select151({ '~{G}': 1 }, { Y: 0, W: 1 });
    }
  }

  const select153 = part('74x153');
  for (const bank of [1, 2]) {
    for (let address = 0; address < 4; address++) {
      for (let datum = 0; datum < 2; datum++) {
        const d = datum ? 1 << address : ~(1 << address);
        select153({ ['~{' + bank + 'G}']: 0, ...pins(['A', 'B'], address), ...pins(names(bank + 'C', 4), d) },
          { [bank + 'Y']: datum });
        select153({ ['~{' + bank + 'G}']: 1 }, { [bank + 'Y']: 0 });
      }
    }
  }

  for (const id of ['157', '257']) {
    const step = part('74x' + id);
    for (let lane = 1; lane <= 4; lane++) {
      for (let value = 0; value < 4; value++) {
        const data = pins([lane + 'A', lane + 'B'], value);
        step({ ...data, '~{A}/B': 0, '~{G}': 0 }, { [lane + 'Y']: bit(value, 0) });
        step({ '~{A}/B': 1 }, { [lane + 'Y']: bit(value, 1) });
        step({ '~{G}': 1 }, { [lane + 'Y']: id === '157' ? 0 : highZ });
      }
    }
  }

  for (const id of ['240', '241']) {
    const step = part('74x' + id);
    for (let bank = 1; bank <= 2; bank++) {
      const active = Number(id === '241' && bank === 2);
      const gate = id === '240' ? '~{' + bank + 'G}' : bank === 1 ? '~{1OE}' : '2OE';
      for (let lane = 1; lane <= 4; lane++) {
        const input = bank + 'A' + lane;
        const output = id === '240' ? '~{' + bank + 'Y' + lane + '}' : bank + 'Y' + lane;
        for (const datum of [0, 1]) {
          step({ [gate]: active, [input]: datum }, { [output]: id === '240' ? 1 ^ datum : datum });
          step({ [gate]: 1 ^ active }, { [output]: highZ });
        }
      }
    }
  }

  for (const id of ['540', '541']) {
    const step = part('74x' + id);
    for (let lane = 1; lane <= 8; lane++) {
      for (const datum of [0, 1]) {
        step({ '~{OE1}': 0, '~{OE2}': 0, ['A' + lane]: datum }, { ['Y' + lane]: id === '540' ? 1 ^ datum : datum });
        step({ '~{OE1}': 1 }, { ['Y' + lane]: highZ });
        step({ '~{OE1}': 0, '~{OE2}': 1 }, { ['Y' + lane]: highZ });
      }
    }
  }

  const select354 = part('74x354');
  const enables = { '~{OE1}': 0, '~{OE2}': 0, OE3: 1 };
  select354({ ...enables, '~{LE}': 0, '~{E}': 0, ...pins(names('S', 3), 0), ...pins(names('D', 8), 0x01) },
    { Y: 1, '~{Y}': 0 });
  select354({ '~{E}': 1, '~{LE}': 1 }, { Y: 1, '~{Y}': 0 });
  select354({ ...pins(names('S', 3), 7), ...pins(names('D', 8), 0x80) }, { Y: 1, '~{Y}': 0 });
  select354({ '~{LE}': 0 }, { Y: 0, '~{Y}': 1 });
  select354({ '~{E}': 0 }, { Y: 1, '~{Y}': 0 });
  for (const [enable, active] of Object.entries(enables)) {
    select354({ [enable]: 1 ^ active }, { Y: highZ, '~{Y}': highZ });
    select354({ [enable]: active }, { Y: 1, '~{Y}': 0 });
  }
}
