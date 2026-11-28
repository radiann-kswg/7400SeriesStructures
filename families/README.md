# families — ロジックファミリ別の物理構造

| ディレクトリ | ファミリ | 状態 |
|---|---|---|
| [`ttl_std/`](ttl_std/README.md) | 標準 TTL（74） | NAND 全体図、トーテムポール / オープンコレクタ / 3 ステート出力、シュミットトリガ（'14） |
| [`cmos_hc/`](cmos_hc/README.md) | 74HC | NAND、入力保護回路、バッファ付きインバータ（74HC04）、トランスミッションゲート |
| [`cmos_hcu/`](cmos_hcu/README.md) | 74HCU | アンバッファインバータ（74HCU04） |
| [`cmos_hct/`](cmos_hct/README.md) | 74HCT | 入力段の寸法としきい値（74HC との比較） |
| [`ttl_s/`](ttl_s/README.md) | 74S | NAND 全体図、3 ファミリの比較表 |
| [`ttl_ls/`](ttl_ls/README.md) | 74LS | NAND 全体図、PNP 入力、シュミットトリガ（'LS14） |
| [`ttl_h/`](ttl_h/README.md) | 74H | NAND 全体図、標準 TTL / 74S との比較 |
| [`ttl_als/`](ttl_als/README.md) | 74ALS / 74AS | 74ALS00 の NAND 全体図、74AS は文章のみ |
| `ttl_f/` | 74F | 予定 |
| `cmos_ahc/` `cmos_act/` | CMOS 派生 | 予定 |
| `bicmos_abt/` | BiCMOS | 予定 |
| `cmos_ac/` `cmos_lv/` `cmos_lvc/` … | 手持ちの無い主要ファミリ | 予定（文献のみ） |

各ディレクトリは `README.md`（解説と出典）、`*.kicad_sch`（図の正本）、`svg/`（書き出し）で構成する。
