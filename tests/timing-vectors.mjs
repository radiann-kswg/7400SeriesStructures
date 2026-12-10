export function addTimingVectors(part) {
  for (const id of ['123', '221', '423']) {
    const step = part('74x' + id, undefined, [4, 3]);
    for (const lane of [1, 2]) {
      const a = lane + 'AN', b = lane + 'B', clr = lane + 'CLR';
      const q = level => ({ [lane + 'Q']: level, [lane + 'QN']: level ^ 1 });
      const width = lane === 1 ? 4 : 3;
      step({ [a]: 1, [b]: 1, [clr]: 1 }, q(0));
      step({ [a]: 0 }, q(1));
      step({ [a]: 1 }, q(1));
      step({ [a]: 0 }, q(1));
      for (let elapsed = 3; elapsed <= width + 2; elapsed++) {
        const expires = id === '221' ? width : width + 2;
        step({}, q(Number(elapsed < expires)));
      }
      step({ [clr]: 0, [b]: 0 }, q(0));
      step({ [b]: 1 }, q(0));
      step({ [clr]: 1 }, q(Number(id !== '423')));
      step({ [clr]: 0 }, q(0));
      step({ [clr]: 1, [b]: 0 }, q(0));
      step({ [b]: 1 }, q(1));
      step({ [clr]: 0 }, q(0));
    }
  }

  const osc = part('74x124', undefined, [2, 3]);
  osc({ '1EN': 1, '2EN': 1 }, { '1Y': 1, '2Y': 1 });
  osc({ '1EN': 0, '2EN': 0 }, { '1Y': 0, '2Y': 0 });
  for (const [a, b] of [[0, 0], [1, 0], [1, 1], [0, 1], [0, 1], [1, 0]])
    osc({}, { '1Y': a, '2Y': b });
  osc({ '1EN': 1 }, { '1Y': 1, '2Y': 0 });
  osc({ '1EN': 0 }, { '1Y': 0, '2Y': 0 });
  osc({ '1EN': 1, '2EN': 1 }, { '1Y': 1, '2Y': 1 });
}
