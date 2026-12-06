# 7400SeriesStructures — 7400 シリーズ IC の回路構造

7400 シリーズ汎用ロジック IC の **中身の構造** をまとめた資料です。
「このゲートはトランジスタでどう組まれているか」（物理構造）と「この機能はゲートでどう組まれているか」（構造の型）を、KiCAD で描き直した図と短い解説で押さえます。

ピン配置・真理値表・電気特性・入手情報は扱いません。それらは [7400SeriesCollection](https://github.com/radiann-kswg/7400SeriesCollection) の `usage/` が担当しており、本リポジトリはそこへ `structures/` サブモジュールとして同梱されます。

## 構成

| ディレクトリ | 内容 |
|---|---|
| [`families/`](families/) | ロジックファミリ別の物理構造（入力段・位相分割段・出力段・入力保護など） |
| [`patterns/`](patterns/) | 型番横断の「構造の型」（ラッチ → フリップフロップ、デコーダ、カウンタ…）。番号は Collection の `usage/` カテゴリ番号と共通 |
| [`parts/`](parts/) | 型番別の補足。`families` / `patterns` の図をどう組み合わせるとその型番になるか |
| [`lib/`](lib/) | KiCAD 標準に無いシンボル（マルチエミッタ NPN、ショットキークランプ NPN、汎用ゲート、フリップフロップの箱） |
| [`scripts/`](scripts/) | `gen_lib.py` — シンボルライブラリを生成 / `gen_sch.py` — 図の定義から全 `.kicad_sch` を生成 / `export_svg.py` — `svg/` を再生成 / `verify_logic.py` — 図が意図どおりの回路かを検証 |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | 設計上の決定事項 |

各図は `scripts/gen_sch.py` の図定義から `.kicad_sch` を生成し、GitHub 上で読めるように SVG もコミットしています。

## 現在の内容

- `families/ttl_std/` — 標準 TTL（74）: 74x00 1 ゲート分の全体図、トーテムポール出力、オープンコレクタ出力、3 ステート出力、シュミットトリガインバータ（7414）
- `families/ttl_h/` — 74H: 74H00 1 ゲート分の全体図、標準 TTL / 74S との比較
- `families/ttl_als/` — 74ALS / 74AS: 74ALS00 1 ゲート分の全体図（PNP 入力）、74AS の追加回路の解説
- `families/ttl_s/` — 74S: 74S00 1 ゲート分の全体図、3 ファミリの比較
- `families/ttl_ls/` — 74LS: 74LS00 1 ゲート分の全体図、PNP 入力、シュミットトリガインバータ（74LS14）
- `families/cmos_hc/` — 74HC: CMOS NAND（相補 MOS）、入力保護回路、バッファ付きインバータ（74HC04）、トランスミッションゲート（74HC4066）
- `families/cmos_hcu/` — 74HCU: アンバッファインバータ（74HCU04）と水晶発振・リニアアンプでの使い道
- `families/cmos_hct/` — 74HCT: 入力段の寸法と TTL しきい値、ΔI_CC
- `patterns/` — 構造の型 13 カテゴリ（バッファ / NAND・AND / NOR・OR / XOR / ラッチ・FF / デコーダ / マルチプレクサ / カウンタ / レジスタ / 算術 / パリティ / メモリ / 桁上げ先見）。一覧は [`patterns/README.md`](patterns/README.md)
- `parts/` — 型番別の補足 32 件。一覧は [`parts/README.md`](parts/README.md)

対象ファミリは、標準 TTL と手持ちにあるファミリ（H / S / LS / ALS / AS / F / HC / HCU / HCT / AHC / ACT / ABT）を優先し、その後に AC / LV / LVC などの主要ファミリへ広げる予定です。

## 図の再生成

```
python scripts/gen_lib.py               # lib/structures.kicad_sym（シンボルを足したときだけ）
python scripts/gen_sch.py               # 図定義 → .kicad_sch（全部）
python scripts/export_svg.py            # .kicad_sch → svg/（全部）
python scripts/export_svg.py ttl_std    # パスに ttl_std を含むものだけ
python scripts/verify_logic.py          # ネットリストの論理検証 + ERC（全部）
```

`verify_logic.py` は、ゲートレベルの図については KiCAD が書き出したネットリストをシミュレートして真理値表・クロック列と照合し、トランジスタレベルの図（`families/` の全図）については素子の接続を期待値と照合します。どちらも最後に ERC をかけます。

`gen_sch.py` は KiCAD 同梱の `Device` / `power` シンボルライブラリを読みます（場所は `$KICAD_SYMBOL_DIR` で指定可）。

KiCAD 10 の `kicad-cli` を使います（`$KICAD_CLI` で場所を指定可）。

## 出典について

物理構造の図はメーカーのデータシートやアプリケーションノートを参照して **描き直した** もので、転載ではありません。定数は典型値で、ファミリ・メーカーにより異なります。各 README に出典（メーカー / 型番 / DocID / Rev / 参照日）を記載しています。構造の型は教科書的な一般知識として扱っています。

## ライセンス

MIT License（[LICENSE](LICENSE)）。文書・KiCAD ファイル・SVG・スクリプトすべてに適用します。

**創作ロールプレイプロンプトは、このリポジトリの MIT ライセンスの対象に含みません。** 外部またはプロジェクト設定から参照するキャラクター設定とプロンプトは、出典で示された権利者の利用条件に従います。百花繚乱研究所のキャラクターについては、[百花繚乱研究所ガイドライン](https://github.com/radiann-kswg/100BeautiesLab_CreationsDB/blob/develop/guideline.md)を参照してください。このリポジトリに置く [`SOUL.md`](SOUL.md)（「六花雙葉」のロールプレイプロンプトの写し）は CC BY-NC 4.0 で、条件は [ROLEPLAY-LICENSE.md](ROLEPLAY-LICENSE.md) にあります。

- `lib/structures.kicad_sym` のシンボルは `scripts/gen_lib.py` で一から描いたもので、KiCAD 標準ライブラリから派生していません。
- 図（`.kicad_sch` と SVG）には KiCAD 標準ライブラリの `Device` / `power` シンボル（抵抗・ダイオード・MOSFET・電源記号）が埋め込まれます。KiCAD ライブラリは CC-BY-SA 4.0 ですが、ライブラリを使った設計物と生成ファイルには同ライセンスの第 3 条を適用しない例外が付いているので、図は MIT のまま配布できます（[KiCAD ライブラリのライセンス](https://www.kicad.org/libraries/license/)）。
- 回路図はメーカーの資料を参照して描き直したもので、出典を各 README に記載しています。
