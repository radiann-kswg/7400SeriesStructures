# patterns — 構造の型（ゲートレベル）

番号は Collection の `usage/` カテゴリ番号と共通。どのページも教科書的な一般論で、特定の型番の内部回路そのものではない。型番ごとの事情は [`../parts/`](../parts/README.md) に書く。

| ディレクトリ | 内容 | 図 |
|---|---|---|
| [`01_buffers_inverters/`](01_buffers_inverters/README.md) | 3 ステートバッファとバス、シュミットトリガ、ドライバ | 1 |
| [`02_nand_and_gates/`](02_nand_and_gates/README.md) | AND = NAND + 反転、AND-OR-INVERT | 2 |
| [`03_nor_or_gates/`](03_nor_or_gates/README.md) | ド・モルガン、ストローブ付き NOR | 2 |
| [`04_xor_xnor_gates/`](04_xor_xnor_gates/README.md) | NAND 4 個の XOR、制御付き反転 | 1 |
| [`05_flipflops_latches/`](05_flipflops_latches/README.md) | ~S~R ラッチ → D ラッチ → エッジトリガ D-FF | 3 |
| [`06_encoders_decoders/`](06_encoders_decoders/README.md) | 2 → 4 デコーダ、ツリー構成、プライオリティエンコーダ | 3 |
| [`07_data_selectors_mux_demux/`](07_data_selectors_mux_demux/README.md) | AND-OR 型マルチプレクサ | 1 |
| [`08_counters/`](08_counters/README.md) | リップルカウンタ、同期カウンタ（Collection の 14 に分類される 74x160 / 190 番台もここ） | 2 |
| [`09_registers/`](09_registers/README.md) | シフトレジスタ、並列ロード段、シフト + ストレージ、パラレルレジスタ | 4 |
| [`10_arithmetic/`](10_arithmetic/README.md) | 半加算器 → 全加算器、減算と ALU、直列加算 | 3 |
| [`11_error_detection_correction/`](11_error_detection_correction/README.md) | パリティツリー | 1 |
| [`12_memory_storage/`](12_memory_storage/README.md) | RAM の最小形、FIFO | 1 |
| [`18_carry_generators/`](18_carry_generators/README.md) | 桁上げ先見（生成と伝搬） | 1 |
| `13` `15` `16` `17` `99` | プログラマブルロジック、インタフェース、アナログ混在、エキスパンダ、その他 | 予定 |

各ディレクトリは `README.md`（解説。一般論であることを明記し、型番との対応表を末尾に置く）、`*.kicad_sch`、`svg/` で構成する。

01〜04・06〜12・18 の図は `scripts/figures_gates.py` に定義と「期待する動作」（真理値表やクロック列）を並べて書いてあり、`scripts/verify_logic.py` が KiCAD のネットリストをシミュレートして照合する。図を足すときは動作の定義も一緒に足すこと。
