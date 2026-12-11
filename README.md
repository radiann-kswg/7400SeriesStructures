# 7400SeriesStructures — 7400 シリーズ IC の回路構造

**7400 シリーズ汎用ロジック IC の中身の構造を、ゲートレベルとトランジスタレベルの 2 つの深さで読むための資料です。**

「この機能はゲートでどう組まれているか」（構造の型）と「このゲートはトランジスタでどう組まれているか」（物理構造）を、KiCAD で描き直した図と短い解説で押さえます。型番から読み始めるときは、型番別の補足がその 2 つへ案内します。

![図1　parts/ が型番から patterns/（ゲートレベル）と families/（トランジスタレベル）へ案内する](docs/design/images/two_depths.png)

型番の資料と入手情報は [7400SeriesCollection](https://github.com/radiann-kswg/7400SeriesCollection) を参照してください。本リポジトリはそこへ `structures/` サブモジュールとして同梱されます。

回路の資料から生成した、Unity・.NET・JavaScript で動く仮想 IC もここにあります（下の「詳しく」の「仮想 IC」）。

## 図の例: 74x00 を 2 つの深さで読む

74x00（2 入力 NAND が 4 回路）を例にすると、次の 2 枚が「2 つの深さ」にあたります。型番からの入口は [`parts/74x00.md`](parts/74x00.md) です。

ゲートレベル: 74x00 の 2 ゲートをたすき掛けにすると \~S\~R ラッチになります（[`patterns/05_flipflops_latches/`](patterns/05_flipflops_latches/README.md)）。

![SR latch (NAND)](patterns/05_flipflops_latches/svg/sr_latch_nand.svg)

トランジスタレベル: その 1 ゲートの中身は、標準 TTL ならマルチエミッタ入力、位相分割、トーテムポール出力です（[`families/ttl_std/`](families/ttl_std/README.md)）。

![Standard TTL NAND gate](families/ttl_std/svg/nand_gate.svg)

## まず読む

| 読み始めるところ | 入口 |
| --- | --- |
| 型番から | [`parts/README.md`](parts/README.md) |
| 機能（構造の型）から | [`patterns/README.md`](patterns/README.md) |
| ロジックファミリから | [`families/`](families/)（下の「詳しく」の「現在の内容」に一覧） |
| 仮想 IC を使う | [`unity/Documentation~/usage.md`](unity/Documentation~/usage.md) |
| 決定事項を確かめる | [`docs/DECISIONS.md`](docs/DECISIONS.md) |

## 詳しく

見出しを開くと、その項目の説明が出ます。

<details>
<summary><b>構成</b>　ディレクトリごとの内容</summary>

| ディレクトリ | 内容 |
|---|---|
| [`families/`](families/) | ロジックファミリ別の物理構造（入力段・位相分割段・出力段・入力保護など） |
| [`patterns/`](patterns/) | 型番横断の「構造の型」（ラッチ → フリップフロップ、デコーダ、カウンタ…）。番号は Collection の `usage/` カテゴリ番号と共通 |
| [`parts/`](parts/) | 型番別の補足。`families` / `patterns` の図をどう組み合わせるとその型番になるか |
| [`lib/`](lib/) | KiCAD 標準に無いシンボル（マルチエミッタ NPN、ショットキークランプ NPN、汎用ゲート、フリップフロップの箱） |
| [`unity/`](unity/) / [`dotnet/`](dotnet/) / [`js/`](js/) | 仮想 IC のパッケージ（Unity・.NET・JavaScript）。カタログ `*.generated.*` は生成物 |
| [`tests/`](tests/) | 仮想 IC の検証。回路図の検証と同じクロック列・真理値表を JavaScript と .NET の両方で実行する |
| [`scripts/`](scripts/) | `gen_lib.py` — シンボルライブラリを生成 / `gen_sch.py` — 図の定義から全 `.kicad_sch` を生成 / `export_svg.py` — `svg/` を再生成 / `verify_logic.py` — 図が意図どおりの回路かを検証 / `gen_virtual_models.py` — 仮想 IC のカタログを生成 |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | 設計上の決定事項 |
| [`docs/design/images/`](docs/design/images/README.md) | 概要の図（この README の図1〜図3）。Claude Design で作図して PNG に書き出したもので、回路の図ではない |

回路の各図は `scripts/gen_sch.py` の図定義から `.kicad_sch` を生成し、GitHub 上で読めるように SVG もコミットしています。

</details>

<details>
<summary><b>現在の内容</b>　物理構造のファミリ、構造の型、型番別の補足</summary>

物理構造（`families/`）:

| ディレクトリ | ファミリ | 図と解説 |
|---|---|---|
| [`families/ttl_std/`](families/ttl_std/README.md) | 標準 TTL（74） | 74x00 1 ゲート分の全体図、トーテムポール出力、オープンコレクタ出力、3 ステート出力、シュミットトリガインバータ（7414） |
| [`families/ttl_h/`](families/ttl_h/README.md) | 74H | 74H00 1 ゲート分の全体図、標準 TTL / 74S との比較 |
| [`families/ttl_als/`](families/ttl_als/README.md) | 74ALS / 74AS | 74ALS00 1 ゲート分の全体図（PNP 入力）、74AS の追加回路の解説 |
| [`families/ttl_s/`](families/ttl_s/README.md) | 74S | 74S00 1 ゲート分の全体図、3 ファミリの比較 |
| [`families/ttl_ls/`](families/ttl_ls/README.md) | 74LS | 74LS00 1 ゲート分の全体図、PNP 入力、シュミットトリガインバータ（74LS14） |
| [`families/cmos_hc/`](families/cmos_hc/README.md) | 74HC | CMOS NAND（相補 MOS）、入力保護回路、バッファ付きインバータ（74HC04）、トランスミッションゲート（74HC4066） |
| [`families/cmos_hcu/`](families/cmos_hcu/README.md) | 74HCU | アンバッファインバータ（74HCU04）と水晶発振・リニアアンプでの使い道 |
| [`families/cmos_hct/`](families/cmos_hct/README.md) | 74HCT | 入力段の寸法と TTL しきい値、ΔI_CC |

構造の型と型番別の補足:

- `patterns/` — 構造の型 13 カテゴリ（バッファ / NAND・AND / NOR・OR / XOR / ラッチ・FF / デコーダ / マルチプレクサ / カウンタ / レジスタ / 算術 / パリティ / メモリ / 桁上げ先見）。一覧は [`patterns/README.md`](patterns/README.md)
- `parts/` — 型番別の構造・仮想モデルの補足。一覧は [`parts/README.md`](parts/README.md)

対象ファミリは、標準 TTL と手持ちにあるファミリ（H / S / LS / ALS / AS / F / HC / HCU / HCT / AHC / ACT / ABT）を優先し、その後に AC / LV / LVC などの主要ファミリへ広げる予定です。

</details>

<details>
<summary><b>図の再生成</b>　図の定義から回路図と SVG を作り、機械で検証する</summary>

回路の図は手で描かず、Python の図定義から KiCAD の回路図と SVG を生成し、意図どおりの回路かを機械で確かめます。

![図2　図の定義から .kicad_sch と SVG を生成し、verify_logic.py で検証する流れ](docs/design/images/figure_pipeline.png)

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

</details>

<details>
<summary><b>仮想 IC</b>　Unity・.NET・JavaScript で同じ動きをするモデル</summary>

ゲートレベルの回路図と、資料で照合した DIP のピン対応から、Unity・.NET・JavaScript で同じ動きをするモデルを生成しています（[`docs/DECISIONS.md`](docs/DECISIONS.md) D16）。

![図3　回路図と型番の等価モデルからカタログを生成し、同じテストベクトルを JavaScript と .NET で照合する流れ](docs/design/images/virtual_ic.png)

- モデルは 2 種類です。`patterns/` の回路図を KiCAD のネットリストにして読んだもの（名前は `pattern/<図の名前>`）と、型番の等価モデル（名前は `74xNN`。定義は `scripts/virtual_*.py`、出典は [`scripts/virtual_part_sources.json`](scripts/virtual_part_sources.json)）です。
- 信号は L・H・X・Z の 4 値です。扱うのは論理レベルと状態遷移で、伝搬時間・しきい値・トランジスタの電流と電圧は `families/` の資料で読みます。
- 単安定回路（`74x123` など）と発振器（`74x124`）は、外付けの RC の代わりに、パルス幅や半周期をステップ数で指定します。
- 導入方法と使用例は [`unity/Documentation~/usage.md`](unity/Documentation~/usage.md) にあります。

```
python scripts/gen_virtual_models.py           # カタログ（js/ と unity/Runtime/ の *.generated.*）を生成
python scripts/gen_virtual_models.py --check   # 生成物が最新かを確かめる
```

テストベクトルの書き出しと、JavaScript・.NET での照合の手順は `usage.md` の「検証とモデルの追加」にあります。

</details>

<details>
<summary><b>出典について</b>　図は描き直したもので、転載ではない</summary>

物理構造の図はメーカーのデータシートやアプリケーションノートを参照して **描き直した** もので、転載ではありません。定数は典型値で、ファミリ・メーカーにより異なります。各 README に出典（メーカー / 型番 / DocID / Rev / 参照日）を記載しています。構造の型は教科書的な一般知識として扱っています。

</details>

## ライセンス

MIT License（[LICENSE](LICENSE)）。文書・KiCAD ファイル・SVG・スクリプトすべてに適用します。

**創作ロールプレイプロンプトは、このリポジトリの MIT ライセンスの対象に含みません。** 外部またはプロジェクト設定から参照するキャラクター設定とプロンプトは、出典で示された権利者の利用条件に従います。百花繚乱研究所のキャラクターについては、[百花繚乱研究所ガイドライン](https://github.com/radiann-kswg/100BeautiesLab_CreationsDB/blob/develop/guideline.md)を参照してください。このリポジトリに置く [`SOUL.md`](SOUL.md)（「六花雙葉」のロールプレイプロンプトの写し）は CC BY-NC 4.0 で、条件は [ROLEPLAY-LICENSE.md](ROLEPLAY-LICENSE.md) にあります。

- `lib/structures.kicad_sym` のシンボルは `scripts/gen_lib.py` で一から描いたもので、KiCAD 標準ライブラリから派生していません。
- 図（`.kicad_sch` と SVG）には KiCAD 標準ライブラリの `Device` / `power` シンボル（抵抗・ダイオード・MOSFET・電源記号）が埋め込まれます。KiCAD ライブラリは CC-BY-SA 4.0 ですが、ライブラリを使った設計物と生成ファイルには同ライセンスの第 3 条を適用しない例外が付いているので、図は MIT のまま配布できます（[KiCAD ライブラリのライセンス](https://www.kicad.org/libraries/license/)）。
- 回路図はメーカーの資料を参照して描き直したもので、出典を各 README に記載しています。
