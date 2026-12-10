# 決定事項（2026-10-08 設計インタビューより）

Collection 側の作業ログ `work-in-progress/2026-10-08_structures_submodule_pilot.md` から、本リポジトリに関わる決定だけを転記したもの。変更するときはここを更新する。

| # | 決定 |
|---|---|
| D1 | 粒度: ロジックファミリ別の物理構造（`families/`）＋ 型番横断の「構造の型」（`patterns/`）を基本とし、型番別のゲートレベル構造は `parts/` で補足 |
| D2 | 別リポジトリにする理由: 他リポジトリからの再利用、ライセンス／公開範囲の分離、Collection の肥大化回避、独立した読み物として公開 |
| D3 | 対象ファミリの優先順: 標準 TTL ＋ 手持ちのファミリ（H / S / LS / ALS / AS / F / HC / HCU / HCT / AHC / ACT / ABT）→ AC / LV / LVC 等の主要ファミリ |
| D4 | 図は KiCAD `.kicad_sch` を `scripts/gen_sch.py` で生成し、`kicad-cli sch export svg --exclude-drawing-sheet --no-background-color` で SVG を書き出してコミット。1 図 1 ファイル、標準に無いシンボルだけ `lib/structures.kicad_sym`（2026-11-22: 生成器を `.temp/` から `scripts/` に昇格し、手描き方式ではなく生成方式に統一） |
| D5 | 言語・ライセンス・公開: 日本語 / MIT / public |
| D6 | Collection の `getstarting/`（私物情報）は参照しない。入手済みかどうかは Collection 側にだけ書く |
| D7 | 出典: `families` はデータシート・アプリケーションノートを出典に描き直し（DocID / Rev / 頁を併記）。`patterns` は一般論と明記し、型番との結び付けは Collection の照合済みチートシートを参照 |
| D8 | Collection には `structures/` サブモジュールとして同梱。編集は単独の作業コピーで行い、push 後に Collection のポインタを更新。サブモジュール内で直接編集しない |
| D9 | `patterns/` の番号は Collection の `usage/` カテゴリ番号と共通 |
| D10 | 図中の文字は ASCII（英語）、解説は README に日本語 |
| D11 | 図は「描いたつもりの回路」と「KiCAD が解釈した回路」が一致することを機械的に確かめる。ゲートレベルの図はネットリストを論理シミュレートして真理値表・クロック列と照合し、トランジスタレベルの図は端子の接続を期待値と照合する（`scripts/verify_logic.py`。2026-11-23） |
| D12 | ゲート・バッファ・フリップフロップの箱のシンボルは `scripts/gen_lib.py` で生成する（ピンを 2.54 mm 格子に載せるため）。手描きのトランジスタ系シンボルはそのまま保持する（2026-11-23） |
| D13 | `parts/` は、Collection でピン仕様を照合済みの型番から順に追加する。専用図は固有の構造を持つ型番だけに描き、それ以外は `patterns/` の図へリンクする。資料に内部の論理図が無い型番は、無いと明記して推測で埋めない（2026-11-23） |
| D14 | `lib/structures.kicad_sym` のトランジスタ記号（Q_NPN / Q_PNP / Q_NPN_2E / Q_NPN_Schottky / Q_NPN_2E_Schottky）は `scripts/gen_lib.py` で一から生成する。以前の手描き版は KiCAD の Device:Q_NPN の座標を流用しており、改変版をライブラリとして配布すると CC-BY-SA 4.0 の例外が及ばないため描き直した。図の中の NPN / PNP も KiCAD の記号から自作の記号へ切り替えた（MOSFET・抵抗・ダイオード・電源記号は KiCAD 標準のまま。設計物に使う分には例外の範囲内）（2026-11-28） |
| D15 | リポジトリの読み方や図の生成の流れを示す「概要の図」は、回路の図（D4・D10）とは別に扱う。Claude Design のキャンバスで作図して PNG に書き出し、`docs/design/images/` に置く。回路ではないので `gen_sch.py` / `verify_logic.py` の対象外で、図中の文字は日本語でよい。正本は README などの本文で、図は閲覧用。一覧と直し方は `docs/design/images/README.md`（2026-12-07） |
| D16 | 仮想 IC は `unity/`・`dotnet/`・JavaScript パッケージとして配布する。ゲートレベルの回路は KiCad のネットリストから生成し、個別 IC は照合済みの DIP 仕様に基づく等価モデルを使う。出典は `scripts/virtual_part_sources.json`（2026-12-10） |

パイロット（2026-10-08）: `families/ttl_std/` 4 図、`families/cmos_hc/` 2 図、`patterns/05_flipflops_latches/` 3 図、`parts/74x00.md`。標準 TTL の抵抗値は TI SDLS029C p.4 で照合済み。

第 2 バッチ（2026-11-23）: `families/ttl_ls/` 2 図、`families/ttl_s/` 1 図、`patterns/` 12 カテゴリ 18 図、`parts/` 31 型番（Collection で pinspec 照合済みの型番）。74LS00 / 74S00 の回路と抵抗値は TI Standard TTL Logic Data Book（1988）印刷 p.2-4 で照合。全 30 図が `scripts/verify_logic.py` で 0 failure。

第 3 バッチ（2026-11-28）: `families/ttl_std/` と `families/ttl_ls/` にシュミットトリガインバータ（'14 / 'LS14）の 1 ゲート分の図を追加。TI Standard TTL Logic Data Book（1988）印刷 p.2-78 で照合（'14 は 95%、'LS14 は 88%）。原図に値があるのは '14 の 6 kΩ / 100 Ω と 'LS14 の 20 kΩ だけなので、ほかの抵抗は値を書いていない。全 32 図が `scripts/verify_logic.py` で 0 failure。

第 4 バッチ（2026-11-28）: `families/cmos_hc/` に 74HC04 のバッファ付きインバータ、`families/cmos_hcu/` に 74HCU04、`families/cmos_hct/` に HC と HCT の 1 段目の比較を追加。段構成は Toshiba TC74HC Series データブック（1986）、HCT の寸法比は TI SCLA011（文字層のみで確認、図は未目視）、HCU の利得と応用は Nexperia 74HCU04 Rev. 10。全 35 図が `scripts/verify_logic.py` で 0 failure。

第 5 バッチ（2026-11-28）: トランジスタ記号を自作に置き換え（D14）。`families/ttl_h/`（74H00、TI The TTL Data Book 第 2 版 1981）、`families/ttl_als/`（74ALS00、NSC AN-476。74AS は文章のみ）、`families/cmos_hc/` のトランスミッションゲート（TC74HC4066 の等価回路）を追加。全 38 図が `scripts/verify_logic.py` で 0 failure。続けて `patterns/` の「図なし」だった 4 項目（デコーダのツリー構成、プライオリティエンコーダ、パラレルレジスタ、直列加算）に図を追加。デコーダのツリー構成のために 2 → 4 デコーダの箱 `DEC24` を `lib/` と `verify_logic.py` のシミュレータに追加。全 42 図で 0 failure。

レビュー（2026-11-28）: 第 3〜5 バッチの全体を検証。回路面は kicad-happy の回路図アナライザ（KiCAD とは別のパーサ）でトランジスタレベルの 9 図の素子数・ネット数・接続を `figures_ttl.NETS` と照合して全一致（DS-001 / SS-001 / RS-001 は説明用の図なので対象外）。コードレビューの指摘で、`Sch.wire` が座標を 0.01 mm に丸めて長さ 0 の配線を拒否するようにし（既存の入力保護の図と 74ALS の図に長さ 0 の配線が残っていたのを削除）、`_rails` に GND 側の終端を指定できる引数を追加、2 → 4 デコーダの模型を「無効なら全出力 H」に修正、多エミッタ PNP を `gen_lib.py` で拒否。全 42 図で 0 failure。

未着手・保留:

- 型番専用の図（`parts/` 配下の `.kicad_sch`）はまだ無い。74x23・74x182・74x93・74x595 は対応する `patterns/` の図で代用している。データシートの論理図に忠実な専用図（74HC74 のトランスミッションゲート構成、74HC377 のクロックゲート、74x182 の AND-OR-INVERT 網など）を足すときは、`export_svg.py` / `verify_logic.py` の走査対象に `parts/` を加える。
- 読み取り信頼度が 85〜88% の項目（74x23 のエキスパンダ接続先、74x82 / 74x182 / 74x381 / 74x385 の積項、74x189 / 74x227 のブロック）は、各 `parts/*.md` の「一次資料で確認したこと」に範囲を書いてある。細部を本文に足す前に再読する。
- `patterns/` の「図なし」の残り: TTL の NOR の作り方（03。トランジスタレベルなので一次資料が要る）、相補出力素子（04。遅延の揃え方が要点で論理図では表せない）、FIFO（12。図が大きくなる）。
- `families/` の残り: ttl_f、cmos_ahc / act、bicmos_abt（手元のデータシートにトランジスタレベルの図が無い）。74AS00 の図（NSC AN-476 Figure 5）は読み取り信頼度が 85% 未満なので保留。
- TI SCLA011 の Figure 6（HC / HCT の入力段の寸法）は PDF を入手して目視で再確認する。
