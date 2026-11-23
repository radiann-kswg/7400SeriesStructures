# 02 NAND と AND — 構造の型

TTL でも CMOS でも、トランジスタで素直に作れるのは **反転する** ゲート（NAND / NOR）で、AND や OR はそれに反転段を足して作る。ここに出てくる回路は教科書的な一般論で、特定の型番の内部回路そのものではない（型番との対応は末尾）。NAND 1 ゲートのトランジスタレベルの構造は [`families/`](../../families/README.md) を参照。

## 1. AND = NAND + インバータ

![AND from NAND](svg/and_from_nand.svg)

AND は NAND の後ろにインバータを 1 段足したもの。74x08 の中身はこの形で、74x00 より 1 段ぶん遅い。逆に言えば、AND が欲しいところを NAND で済ませられるなら（次段が負論理入力なら）そのほうが速い。

## 2. AND-OR-INVERT

![AND-OR-INVERT](svg/and_or_invert.svg)

複数の AND の出力を NOR でまとめた形。TTL では AND の部分がマルチエミッタ入力、OR の部分が位相分割トランジスタの並列接続でできるので、**全体で反転 1 回ぶんの遅延** しかない。74x51 / 54 / 55 がこの形の単体品で、加算器・マルチプレクサ・桁上げ先見回路など MSI の内部はほとんどがこの AND-OR-INVERT の組み合わせで書かれている（[07](../07_data_selectors_mux_demux/README.md)、[10](../10_arithmetic/README.md)、[18](../18_carry_generators/README.md)）。

## 3. 入力数を増やす

3 入力・4 入力・8 入力の NAND（74x10 / 20 / 30）は、入力段の素子を増やすだけで作れる（標準 TTL ならエミッタを増やす、74LS なら入力ダイオードを増やす、CMOS なら直列 NMOS と並列 PMOS を増やす）。後段は 2 入力と同じ。

## 型番との対応（Collection のチートシートへ）

| 構造 | 型番の例 | 補足 |
|---|---|---|
| 2 入力 NAND × 4 | 74x00 | [parts/74x00](../../parts/74x00.md) |
| 2 入力 AND × 4 | 74x08 | [parts/74x08](../../parts/74x08.md) |
| 3 入力 NAND × 3 | 74x10 | [parts/74x10](../../parts/74x10.md) |
| 4 入力 AND × 2 | 74x21 | [parts/74x21](../../parts/74x21.md) |
| 2 入力 NAND ドライバ × 6 | 74x1804 | [parts/74x1804](../../parts/74x1804.md) |
| AND-OR-INVERT | 74x51, 74x54, 74x55 | — |

ピン配置・定格・真理値表は Collection 側で一次資料照合済みのものを参照すること。本ページはそれらの「中身の組み方」だけを扱う。
