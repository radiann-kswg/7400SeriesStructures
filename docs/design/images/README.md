# 概要の図

リポジトリの読み方と、図の生成の流れを人が読み取るための図です。Claude Design のキャンバス「リポジトリ README 図解」の頁「7400SeriesStructures」で作図し、PNG に書き出しました（`docs/DECISIONS.md` D15）。

- 回路の図ではありません。回路の図は `families/` と `patterns/` の `svg/` にあり、`scripts/gen_sch.py` の図定義から生成します。ここの図は `gen_sch.py` / `export_svg.py` / `verify_logic.py` の対象外です。
- 正本ではありません。内容の正本は下の表の「対応する箇所」です。食い違ったら正本を正とし、図を直します。
- 図を直すときは、キャンバスのアートボードを直してから書き出し直します。この PNG を画像編集で直しません。
- 件数（型番の数、図の数など）は図に入れていません。増えるたびに図が古くなるためです。

| ファイル | アートボード | 内容 | 対応する箇所 |
|---|---|---|---|
| `two_depths.png` | StructLayers | `parts/` が型番から `patterns/`（ゲートレベル）と `families/`（トランジスタレベル）へ案内する。扱わない範囲は 7400SeriesCollection の `usage/` | `README.md` 冒頭と「構成」、`docs/DECISIONS.md` D1 |
| `figure_pipeline.png` | StructPipeline | 図の定義とシンボルから `.kicad_sch` と SVG を生成し、`verify_logic.py` で検証する流れ | `README.md`「図の再生成」、`AGENTS.md`「図（KiCAD）のルール」、`docs/DECISIONS.md` D4・D11 |
| `virtual_ic.png` | StructVirtual | 回路図と型番の等価モデルから仮想 IC のカタログを生成し、同じテストベクトルを JavaScript と .NET で照合する流れ | `README.md`「仮想 IC」、`unity/Documentation~/usage.md`、`docs/DECISIONS.md` D16 |

書き出し: 2026-12-11（3 枚とも基板の見た目に変えて書き出し直しました）。

## 図の約束

- 図は基板の見た目にそろえています（2026-12-11 から）。緑の地が基板、白い字と線がシルク、四隅の金の輪が取付穴です。7400SeriesCollection・7400SeriesProcessor の図と同じ約束です。
- 太い枠の箱は入口や生成元、細い枠の箱は読み物や検証、破線の枠は「ここでは扱わない」範囲です。
- 矢印は「左のものから右のものを作る」「上のものを下が使う」向きです。
- 文字は図の幅 1128 px に対して 12 px 以上です。
- 書体はドット文字の 3 つで、どれも患者長ひっく（hicc）さんの作です。本文がマルミーニャ（x12y12pxMaruMinya、SIL OFL 1.1）、型番・信号名・ファイル名がでんきチップ（x8y12pxDenkiChip、SIL OFL 1.1）、18 px 以上の行にある電気特性の値（電圧・抵抗・時間など）がヘッドアップデイジー（x14y24pxHeadUpDaisy、作者サイトの独自ライセンス）です。でんきチップに無い Ω は、線の太さがそろうようにヘッドアップデイジーを倍の大きさで補います。
- マルミーニャとでんきチップは、作者の GitHub のリポジトリ（`hicchicc/x12y12pxMaruMinya`・`hicchicc/x8y12pxDenkiChip`）をサブモジュールとして `third_party/fonts/` に置いています。取得は `git submodule update --init third_party/fonts/x12y12pxMaruMinya third_party/fonts/x8y12pxDenkiChip` です。ライセンスは各サブモジュールの `OFL.txt` にあります。
- ヘッドアップデイジーは単独のリポジトリが無いので、作者サイト（`hicchicc.github.io/00ff/`）の `x14y24pxHeadUpDaisy.ttf` を `third_party/fonts/` に手で置きます（Git 管理外）。
- ドットをくずさないよう、文字は 12 px の倍数（ヘッドアップデイジーは 24 px）にそろえ、2 倍の解像度で書き出します。
- 基板の見た目への変換は、7400SeriesCollection の `scripts/pcb_style.py` と同じ対応表で行いました。
