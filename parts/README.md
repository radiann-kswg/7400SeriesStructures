# parts — 型番別の補足

`families/`（物理構造）と `patterns/`（構造の型）の図を、どう組み合わせるとその型番になるかをまとめる。型番固有の事情（内部の実際の組み方、ファミリによる違い、構造から読める使い方）もここに書く。

- ピン配置・真理値表・定格は扱わない（Collection の `usage/` を参照）。
- 「一次資料で確認したこと」に、参照した資料・頁・参照日・読み取り信頼度を書く。資料に載っていないこと（内部の論理図が無い型番など）は、載っていないと書く。
- 一般論で補った箇所は、そのことが分かるように書く。

| 型番 | 機能 | 構造の型 |
|---|---|---|
| [74x00](74x00.md) | Quad 2-input NAND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x04](74x04.md) | Hex inverter | [01](../patterns/01_buffers_inverters/README.md) |
| [74x08](74x08.md) | Quad 2-input AND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x10](74x10.md) | Triple 3-input NAND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x14](74x14.md) | Hex Schmitt-trigger inverter | [01](../patterns/01_buffers_inverters/README.md) |
| [74x21](74x21.md) | Dual 4-input AND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x23](74x23.md) | Expandable dual 4-input NOR gate with strobe | [03](../patterns/03_nor_or_gates/README.md) |
| [74x74](74x74.md) | Dual D-type positive-edge-triggered flip-flop | [05](../patterns/05_flipflops_latches/README.md) |
| [74x82](74x82.md) | 2-bit binary full adder | [10](../patterns/10_arithmetic/README.md) |
| [74x89](74x89.md) | 64-bit (16 x 4) random-access memory | [12](../patterns/12_memory_storage/README.md) |
| [74x93](74x93.md) | 4-bit binary counter (divide-by-2 and divide-by-8) | [08](../patterns/08_counters/README.md) |
| [74x125](74x125.md) | Quad bus buffer with 3-state outputs | [01](../patterns/01_buffers_inverters/README.md) |
| [74x182](74x182.md) | Look-ahead carry generator | [18](../patterns/18_carry_generators/README.md) |
| [74x189](74x189.md) | 64-bit (16 x 4) random-access memory with 3-state outputs | [12](../patterns/12_memory_storage/README.md) |
| [74x227](74x227.md) | 16 x 4 synchronous FIFO memory (open-collector outputs) | [12](../patterns/12_memory_storage/README.md) |
| [74x244](74x244.md) | Octal buffer / line driver with 3-state outputs | [01](../patterns/01_buffers_inverters/README.md) |
| [74x265](74x265.md) | Quad complementary-output elements | [04](../patterns/04_xor_xnor_gates/README.md) |
| [74x273](74x273.md) | Octal D-type flip-flop with clear | [05](../patterns/05_flipflops_latches/README.md) |
| [74x280](74x280.md) | 9-bit odd / even parity generator / checker | [11](../patterns/11_error_detection_correction/README.md) |
| [74x284](74x284.md) | 4-bit by 4-bit parallel binary multiplier (upper 4 bits of product) | [10](../patterns/10_arithmetic/README.md) |
| [74x285](74x285.md) | 4-bit by 4-bit parallel binary multiplier (lower 4 bits of product) | [10](../patterns/10_arithmetic/README.md) |
| [74x295](74x295.md) | 4-bit right-shift / left-shift register with 3-state outputs | [09](../patterns/09_registers/README.md) |
| [74x374](74x374.md) | Octal D-type flip-flop with 3-state outputs | [05](../patterns/05_flipflops_latches/README.md) |
| [74x377](74x377.md) | Octal D-type flip-flop with clock enable | [05](../patterns/05_flipflops_latches/README.md) |
| [74x381](74x381.md) | 4-bit arithmetic logic unit / function generator | [10](../patterns/10_arithmetic/README.md) |
| [74x385](74x385.md) | Quad serial adder / subtractor | [10](../patterns/10_arithmetic/README.md) |
| [74x574](74x574.md) | Octal D-type flip-flop with 3-state outputs (flow-through pinout) | [05](../patterns/05_flipflops_latches/README.md) |
| [74x595](74x595.md) | 8-bit shift register with 3-state output register | [05](../patterns/05_flipflops_latches/README.md) |
| [74x1000](74x1000.md) | Quad 2-input NAND buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1002](74x1002.md) | Quad 2-input NOR buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1032](74x1032.md) | Quad 2-input OR buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1804](74x1804.md) | Hex 2-input NAND driver | [02](../patterns/02_nand_and_gates/README.md) |

現在は Collection でピン仕様（`pcb-demo/_carrier/pinspec/`）を照合済みの 32 型番を収録している。
