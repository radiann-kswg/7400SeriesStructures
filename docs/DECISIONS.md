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

パイロット（2026-10-08）: `families/ttl_std/` 4 図、`families/cmos_hc/` 2 図、`patterns/05_flipflops_latches/` 3 図、`parts/74x00.md`。標準 TTL の抵抗値は TI SDLS029C p.4 で照合済み。
