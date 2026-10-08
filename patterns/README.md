# patterns — 構造の型（ゲートレベル）

番号は Collection の `usage/` カテゴリ番号と共通。

| ディレクトリ | 内容 | 状態 |
|---|---|---|
| `01`〜`04` | ゲート（バッファ / NAND・AND / NOR・OR / XOR） | 予定（ゲートの組み合わせ則・ド・モルガン） |
| [`05_flipflops_latches/`](05_flipflops_latches/README.md) | ~S~R ラッチ → D ラッチ → エッジトリガ D-FF | 公開 |
| `06_encoders_decoders/` | デコーダのツリー構成、プライオリティエンコーダ | 予定 |
| `07_data_selectors_mux_demux/` | AND-OR 型マルチプレクサ | 予定 |
| `08_counters/` | リップル / 同期カウンタ | 予定 |
| `09_registers/` | シフトレジスタ、ラッチ型レジスタ | 予定 |
| `10_arithmetic/` | 半加算器 → 全加算器 → リップルキャリー、桁上げ先見 | 予定 |

各ディレクトリは `README.md`（解説。一般論であることを明記し、型番との対応表を末尾に置く）、`*.kicad_sch`、`svg/` で構成する。
