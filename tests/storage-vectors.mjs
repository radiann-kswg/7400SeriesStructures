const Z = 3;
const lanes = (length, start = 1) => Array.from({ length }, (_, index) => start + index);

export function addStorageVectors(part, pins) {
  for (const id of ['73', '76', '107', '109', '112', '114']) {
    const step = part('74x' + id);
    for (const lane of [1, 2]) {
      const clk = id === '114' ? 'CLK' : lane + 'CLK';
      const clr = id === '114' ? 'CLR' : lane + 'CLR';
      const hasPreset = !['73', '107'].includes(id);
      const k = lane + (id === '109' ? 'KN' : 'K');
      const j = lane + 'J';
      const edge = Number(id === '109');
      const outputs = value => ({ [lane + 'Q']: value, [lane + 'QN']: value ^ 1 });
      step({ [clr]: 0, [clk]: edge, ...(hasPreset ? { [lane + 'PRE']: 1 } : {}) }, outputs(0));
      step({ [clr]: 1, [clk]: edge ^ 1, [j]: 1, [k]: edge }, outputs(0));
      step({ [clk]: edge }, outputs(1));
      step({ [clk]: edge ^ 1, [j]: 0 }, outputs(1));
      step({ [clk]: edge }, outputs(1));
      step({ [clk]: edge ^ 1, [j]: 1, [k]: edge ^ 1 }, outputs(1));
      step({ [clk]: edge }, outputs(0));
      step({ [clk]: edge ^ 1 }, outputs(0));
      step({ [clk]: edge }, outputs(1));
      step({ [clk]: edge ^ 1, [j]: 0 }, outputs(1));
      step({ [clk]: edge }, outputs(0));
      if (hasPreset) {
        step({ [lane + 'PRE']: 0 }, outputs(1));
        step({ [clr]: 0 }, { [lane + 'Q']: 1, [lane + 'QN']: 1 });
      }
    }
  }

  for (const id of ['75', '375']) {
    const step = part('74x' + id);
    const controls = id === '75' ? ['1E', '2E'] : ['E12', 'E34'];
    const ins = id === '75' ? ['1D0', '1D1', '2D0', '2D1'] : lanes(4).map(i => i + 'D');
    const outs = ins.map(pin => pin.replace('D', 'Q'));
    const complements = outs.map(pin => pin + 'N');
    step({ ...pins(ins, 5), ...pins(controls, 3) }, { ...pins(outs, 5), ...pins(complements, 10) });
    step({ ...pins(ins, 10), ...pins(controls, 2) }, { ...pins(outs, 9), ...pins(complements, 6) });
    step({ ...pins(ins, 5), ...pins(controls, 1) }, { ...pins(outs, 9), ...pins(complements, 6) });
  }

  for (const id of ['174', '175', '378', '379']) {
    const step = part('74x' + id);
    const control = ['174', '175'].includes(id) ? 'CLR' : 'G';
    const width = ['174', '378'].includes(id) ? 6 : 4;
    const input = lanes(width).map(i => i + 'D');
    const output = lanes(width).map(i => i + 'Q');
    const expect = value => ({
      ...pins(output, value),
      ...(width === 4 ? pins(output.map(pin => pin + 'N'), ~value) : {}),
    });
    const capture = control === 'CLR' ? 1 : 0;
    step({ [control]: capture, CLK: 0, ...pins(input, 0x15) });
    step({ CLK: 1 }, expect(0x15));
    step({ CLK: 0, ...pins(input, 0x2a) }, expect(0x15));
    step({ CLK: 1 }, expect(0x2a));
    step({ CLK: 0, [control]: capture ^ 1, ...pins(input, 0x3f) }, expect(control === 'CLR' ? 0 : 0x2a));
    step({ CLK: 1 }, expect(control === 'CLR' ? 0 : 0x2a));
  }

  const register = part('74x173');
  const inputs = lanes(4).map(i => i + 'D');
  const outputs = lanes(4).map(i => i + 'Q');
  register({ M: 0, N: 0, CLR: 1, CLK: 0 }, pins(outputs, 0));
  register({ CLR: 0, G1: 0, G2: 0, ...pins(inputs, 13), CLK: 1 }, pins(outputs, 13));
  register({ CLK: 0, G1: 1, ...pins(inputs, 6) }, pins(outputs, 13));
  register({ CLK: 1 }, pins(outputs, 13));
  register({ M: 1, CLK: 0, G1: 0 }, pins(outputs, 15, true));
  register({ CLK: 1 }, pins(outputs, 15, true));
  register({ M: 0 }, pins(outputs, 6));

  const latch = part('74x259');
  const select = ['S0', 'S1', 'S2'];
  const q = lanes(8, 0).map(i => 'Q' + i);
  latch({ CLR: 0, G: 1 }, pins(q, 0));
  for (let pos = 0; pos < 8; pos++) {
    latch({ CLR: 1, G: 0, D: 1, ...pins(select, pos) }, pins(q, (2 << pos) - 1));
    latch({ G: 1, D: 0 }, pins(q, (2 << pos) - 1));
  }
  for (let pos = 0; pos < 8; pos++) {
    latch({ CLR: 0, G: 0, D: 1, ...pins(select, pos) }, pins(q, 1 << pos));
  }

  const sr = part('74x279');
  for (let lane = 1; lane < 5; lane++) {
    const compound = lane === 1 || lane === 3;
    const set = lane + (compound ? 'S1' : 'S');
    const reset = lane + 'R';
    const out = lane + 'Q';
    sr({ [set]: 1, [reset]: 0, ...(compound ? { [lane + 'S2']: 1 } : {}) }, { [out]: 0 });
    sr({ [reset]: 1, [set]: 0 }, { [out]: 1 });
    sr({ [set]: 1 }, { [out]: 1 });
    if (compound) {
      sr({ [reset]: 0 }, { [out]: 0 });
      sr({ [reset]: 1, [lane + 'S2']: 0 }, { [out]: 1 });
    }
  }

  for (const id of ['373', '533', '563', '564', '573']) {
    const step = part('74x' + id);
    const invert = ['533', '563', '564'].includes(id) ? 255 : 0;
    const start = invert ? 0 : 1;
    const data = lanes(8, start).map(i => i + 'D');
    const output = lanes(8, start).map(i => i + 'Q');
    const clock = id === '564' ? 'CP' : 'LE';
    step({ OE: 0, [clock]: 0, ...pins(data, 0x81) });
    step({ [clock]: 1 }, pins(output, 0x81 ^ invert));
    step({ [clock]: 0, ...pins(data, 0x24) }, pins(output, 0x81 ^ invert));
    step({ OE: 1, [clock]: 1 }, pins(output, 255, true));
    step({ OE: 0 }, pins(output, 0x24 ^ invert));
  }
}
