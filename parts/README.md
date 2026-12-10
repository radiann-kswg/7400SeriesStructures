# parts — 型番別の補足

`families/`（物理構造）と `patterns/`（構造の型）の図を、どう組み合わせるとその型番になるかをまとめる。型番固有の事情（内部の実際の組み方、ファミリによる違い、構造から読める使い方）もここに書く。

- ピン配置・真理値表・定格は扱わない（Collection の `usage/` を参照）。
- 「一次資料で確認したこと」に、参照した資料・頁・参照日・読み取り信頼度を書く。資料に載っていないこと（内部の論理図が無い型番など）は、載っていないと書く。
- 一般論で補った箇所は、そのことが分かるように書く。

| 型番 | 機能 | 構造の型 |
|---|---|---|
| [74x00](74x00.md) | Quad 2-input NAND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x02](74x02.md) | 2入力 NOR を4回路。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x03](74x03.md) | 2入力 NAND のオープンコレクタ出力を4回路。 解放時の出力はZ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x04](74x04.md) | Hex inverter | [01](../patterns/01_buffers_inverters/README.md) |
| [74x05](74x05.md) | 反転するオープンドレイン出力を6回路。 解放時の出力はZ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x06](74x06.md) | 反転するオープンコレクタ出力を6回路。 解放時の出力はZ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x07](74x07.md) | 非反転のオープンドレイン出力を6回路。 解放時の出力はZ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x08](74x08.md) | Quad 2-input AND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x09](74x09.md) | 2入力 AND のオープンコレクタ出力を4回路。 解放時の出力はZ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x10](74x10.md) | Triple 3-input NAND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x11](74x11.md) | 3入力ANDを3回路収録する。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x12](74x12.md) | 3入力 NAND のオープンコレクタ出力を3回路。 解放時の出力はZ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x14](74x14.md) | Hex Schmitt-trigger inverter | [01](../patterns/01_buffers_inverters/README.md) |
| [74x15](74x15.md) | 3入力 AND のオープンコレクタ出力を3回路。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x20](74x20.md) | 4入力NANDを2回路収録する。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x21](74x21.md) | Dual 4-input AND gate | [02](../patterns/02_nand_and_gates/README.md) |
| [74x23](74x23.md) | Expandable dual 4-input NOR gate with strobe | [03](../patterns/03_nor_or_gates/README.md) |
| [74x26](74x26.md) | 2入力 NAND の高耐圧オープンコレクタ出力を4回路。 解放時の出力はZ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x27](74x27.md) | 3入力 NOR を3回路。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x30](74x30.md) | 8入力NANDを1回路収録する。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x32](74x32.md) | 2入力 OR を4回路。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x33](74x33.md) | 2入力 NOR のオープンコレクタ出力を4回路。 解放時の出力はZ。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x34](74x34.md) | 非反転バッファを6回路。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x36](74x36.md) | 2入力 NOR を4回路。SN74F36N の配列に従う。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x37](74x37.md) | 2入力 NAND ドライバを4回路。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x38](74x38.md) | 2入力 NAND ドライバのオープンコレクタ出力を4回路。 解放時の出力はZ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x40](74x40.md) | 4入力 NAND のドライバを2回路。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x42](74x42.md) | BCD で指定した1本を Low にし、範囲外では全出力を High にする。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x47](74x47.md) | 負論理の7セグメント出力と連鎖ブランキング。6と9は端の横線を省く字形。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x50](74x50.md) | 2組の2入力 AND-OR-INVERT。第1回路に 74x60 の論理等価の拡張出力を接続できる。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x51](74x51.md) | 2組の AND-OR-INVERT。第1回路は3入力の積項を2組、第2回路は2入力の積項を2組持つ。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x53](74x53.md) | 2入力の積項4組を持つ AND-OR-INVERT。74x60 の論理等価の拡張出力を接続できる。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x54](74x54.md) | 2・3・3・2入力の積項を持つ AND-OR-INVERT。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x60](74x60.md) | 4入力積項を2組持つ拡張器。仮想 X/XN は 74x23・74x50・74x53 の拡張入力へ接続するデジタル等価信号。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x64](74x64.md) | 4・2・3・2入力の積項を持つ AND-OR-INVERT。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x73](74x73.md) | 立ち下がりで動作する2回路の JK フリップフロップ。個別の非同期クリアを持つ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x74](74x74.md) | Dual D-type positive-edge-triggered flip-flop | [05](../patterns/05_flipflops_latches/README.md) |
| [74x75](74x75.md) | 2ビットずつ独立したイネーブルを持つ4ビット D ラッチ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x76](74x76.md) | 立ち下がりで動作する2回路の JK フリップフロップ。個別の非同期プリセットとクリアを持つ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x82](74x82.md) | 2-bit binary full adder | [10](../patterns/10_arithmetic/README.md) |
| [74x85](74x85.md) | 4ビットの大小・一致比較。3本のカスケード入力を備える。 | [10](../patterns/10_arithmetic/README.md) |
| [74x86](74x86.md) | 2入力 XOR を4回路。 | [04](../patterns/04_xor_xnor_gates/README.md) |
| [74x89](74x89.md) | 64-bit (16 x 4) random-access memory | [12](../patterns/12_memory_storage/README.md) |
| [74x90](74x90.md) | 独立した2分周・5分周段を持つ10進カウンタ。零クリアと9プリセットを備える。 | [08](../patterns/08_counters/README.md) |
| [74x93](74x93.md) | 4-bit binary counter (divide-by-2 and divide-by-8) | [08](../patterns/08_counters/README.md) |
| [74x107](74x107.md) | 個別の非同期クリアを持つ JK フリップフロップを2回路。立ち下がりで状態を更新する。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x109](74x109.md) | 反転 K 入力の JK フリップフロップを2回路。立ち上がりで状態を更新する。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x112](74x112.md) | 立ち下がりで動作する2回路の JK フリップフロップ。個別の非同期プリセットとクリアを持つ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x113](74x113.md) | 非同期プリセット付きの立ち下がり JK フリップフロップを2回路。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x114](74x114.md) | クロックと非同期クリアを共有する2回路の JK フリップフロップ。個別にプリセットできる。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x123](74x123.md) | 再トリガ可能な単安定回路。A の立ち下がり、B の立ち上がりと有効条件下でのクリア解除でパルスを開始する。幅はシミュレーションステップ数で指定する。 | [08](../patterns/08_counters/README.md) |
| [74x124](74x124.md) | 2チャネルのデジタル発振出力。半周期をシミュレーションステップ数で指定し、停止中の出力を High にする。周波数端子の電圧や外付けコンデンサはホスト側で指定した半周期に置き換える。 | [08](../patterns/08_counters/README.md) |
| [74x125](74x125.md) | Quad bus buffer with 3-state outputs | [01](../patterns/01_buffers_inverters/README.md) |
| [74x126](74x126.md) | チャネルごとに High で有効になる三状態バッファを4回路。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x132](74x132.md) | シュミット入力の2入力NANDを4回路収録する。仮想モデルは確定した論理レベルを入力として扱う。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x133](74x133.md) | 13入力 NAND を1回路。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x136](74x136.md) | 2入力 XOR のオープンコレクタ出力を4回路。 解放時の出力はZ。 | [04](../patterns/04_xor_xnor_gates/README.md) |
| [74x137](74x137.md) | アドレスラッチ付き3→8デコーダ。選択出力は Low。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x138](74x138.md) | 3ビットをデコードする。有効時は選択出力だけL、無効時は全出力Hになる。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x139](74x139.md) | 独立した2→4デコーダ2回路。有効時は選択出力だけL、無効時は全出力Hになる。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x141](74x141.md) | ニキシー管向け BCD デコーダ。数字を指定すると1本だけ Low、範囲外では全出力を解放する。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x145](74x145.md) | BCD で指定した1本を Low にするオープンコレクタ出力。範囲外では全出力を解放する。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x147](74x147.md) | Low の入力のうち番号が最大のものを反転 BCD で出力する。全入力 High は0を表す。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x148](74x148.md) | Low の入力のうち番号が最大のものを反転3ビットで出力し、カスケード信号も出力する。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x151](74x151.md) | 8入力から一つを選び、正相・逆相を出力する。ストローブが無効なら正相出力L、逆相出力H。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x153](74x153.md) | 4入力セレクタ2回路で選択線を共有する。ストローブは回路ごとに作用し、無効側の出力はL。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x154](74x154.md) | 両方のイネーブルが Low のとき選択出力が Low になる4→16デコーダ。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x155](74x155.md) | アドレスを共有する2→4デコーダ2回路。データ入力の有効極性は第1回路がH、第2回路がL。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x156](74x156.md) | 74x155と同じ選択論理をオープンコレクタで出力する。解放された線は仮想モデルではZになる。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x157](74x157.md) | 共通の選択線で4回路のAまたはBを選ぶ。ストローブが無効なら全出力L。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x158](74x158.md) | 反転出力の2→1マルチプレクサを4回路。禁止時の出力は High。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x161](74x161.md) | 非同期クリア、同期ロードとキャリーを持つ4ビット2進カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x162](74x162.md) | 同期クリア・ロード付き BCD カウンタ。範囲外の BCD をロードした後のカウントは X で表す。 | [08](../patterns/08_counters/README.md) |
| [74x163](74x163.md) | 同期クリア、同期ロードとキャリーを持つ4ビット2進カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x164](74x164.md) | 2本の直列入力を AND して取り込む8ビットシフトレジスタ。 | [09](../patterns/09_registers/README.md) |
| [74x165](74x165.md) | 非同期並列ロード、直列入力、相補直列出力を持つ8ビットシフトレジスタ。 | [09](../patterns/09_registers/README.md) |
| [74x166](74x166.md) | 同期並列ロード・非同期クリア付き8ビットシフトレジスタ。 | [09](../patterns/09_registers/README.md) |
| [74x170](74x170.md) | 独立した読み書きアドレスを持つ4語×4ビットのレジスタファイル。読み出しはオープンコレクタ。 | [12](../patterns/12_memory_storage/README.md) |
| [74x173](74x173.md) | 入力保持、非同期クリアと独立した三状態出力制御を持つ4ビットレジスタ。 | [09](../patterns/09_registers/README.md) |
| [74x174](74x174.md) | 共通非同期クリアを持つ6回路の D フリップフロップ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x175](74x175.md) | 共通非同期クリアと相補出力を持つ4回路の D フリップフロップ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x181](74x181.md) | 算術16モードと論理16モードを持つ4ビット ALU。正論理データの解釈を採用し、一致出力はオープンコレクタ。 | [10](../patterns/10_arithmetic/README.md) |
| [74x182](74x182.md) | Look-ahead carry generator | [18](../patterns/18_carry_generators/README.md) |
| [74x189](74x189.md) | 64-bit (16 x 4) random-access memory with 3-state outputs | [12](../patterns/12_memory_storage/README.md) |
| [74x190](74x190.md) | 非同期ロードと方向入力を備える BCD アップダウンカウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x191](74x191.md) | 非同期ロードと方向入力を備える4ビット2進アップダウンカウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x192](74x192.md) | 上下独立のクロックと非同期ロード・クリアを備える BCD カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x193](74x193.md) | 上下独立のクロックと非同期ロード・クリアを備える4ビット2進カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x194](74x194.md) | 左右シフト、保持、並列ロードと非同期クリアを持つ4ビットシフトレジスタ。 | [09](../patterns/09_registers/README.md) |
| [74x195](74x195.md) | 同期並列ロードと非同期クリア付きの4ビットシフトレジスタ。先頭段に J と負論理 K の入力を持つ。 | [09](../patterns/09_registers/README.md) |
| [74x221](74x221.md) | パルスの途中で新しいトリガを受けても延長しない単安定回路。幅はシミュレーションステップ数で指定する。 | [08](../patterns/08_counters/README.md) |
| [74x227](74x227.md) | 16 x 4 synchronous FIFO memory (open-collector outputs) | [12](../patterns/12_memory_storage/README.md) |
| [74x237](74x237.md) | アドレスラッチ付き3→8デコーダ。選択出力は High。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x238](74x238.md) | 3本のストローブを備え、選択出力が High になる3→8デコーダ。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x240](74x240.md) | 反転バッファを4回路ずつ2組収録し、組ごとにLで出力を有効にする。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x241](74x241.md) | 非反転バッファを4回路ずつ2組収録する。第1組の出力イネーブルはL、第2組はHで有効。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x242](74x242.md) | 4ビット反転トランシーバ。両方向を同時に有効にした場合は両出力を解放する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x243](74x243.md) | 4ビット非反転トランシーバ。両方向を有効にすると直前のデータをバスに保持する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x244](74x244.md) | Octal buffer / line driver with 3-state outputs | [01](../patterns/01_buffers_inverters/README.md) |
| [74x245](74x245.md) | 方向指定と出力許可を持つ8ビット非反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x247](74x247.md) | 負論理の7セグメント出力と連鎖ブランキング。6と9に端の横線を持つ。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x249](74x249.md) | 正論理の7セグメント出力と連鎖ブランキング。オープンコレクタの点灯側を Z で表す。 | [06](../patterns/06_encoders_decoders/README.md) |
| [74x251](74x251.md) | 8→1マルチプレクサの正相・反転出力。禁止時は両出力を解放する。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x253](74x253.md) | 共通アドレスと個別の三状態制御を持つ4→1マルチプレクサを2回路。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x257](74x257.md) | 共通の選択線で4回路のAまたはBを選ぶ。出力イネーブルが無効なら全出力Z。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x258](74x258.md) | 反転三状態出力の2→1マルチプレクサを4回路。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x259](74x259.md) | アドレス指定ラッチ。デマルチプレクサ、保持、クリアとしても動作する。 | [09](../patterns/09_registers/README.md) |
| [74x260](74x260.md) | 5入力 NOR を2回路。 | [03](../patterns/03_nor_or_gates/README.md) |
| [74x265](74x265.md) | Quad complementary-output elements | [04](../patterns/04_xor_xnor_gates/README.md) |
| [74x273](74x273.md) | Octal D-type flip-flop with clear | [05](../patterns/05_flipflops_latches/README.md) |
| [74x274](74x274.md) | 4ビット同士の積を8ビットで出力する。2本の出力許可入力を持つ。 | [10](../patterns/10_arithmetic/README.md) |
| [74x276](74x276.md) | 共通プリセット・クリア、独立クロック、負論理 K 入力を持つ4回路の JK フリップフロップ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x279](74x279.md) | Low が有効な SR ラッチを4回路。1・3番はセット入力を2本持つ。セットとリセットの同時解除後は等価モデルの状態に依存する。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x280](74x280.md) | 9-bit odd / even parity generator / checker | [11](../patterns/11_error_detection_correction/README.md) |
| [74x283](74x283.md) | 4ビットの2進数とキャリー入力を加算し、和とキャリーを出力する。 | [10](../patterns/10_arithmetic/README.md) |
| [74x284](74x284.md) | 4-bit by 4-bit parallel binary multiplier (upper 4 bits of product) | [10](../patterns/10_arithmetic/README.md) |
| [74x285](74x285.md) | 4-bit by 4-bit parallel binary multiplier (lower 4 bits of product) | [10](../patterns/10_arithmetic/README.md) |
| [74x293](74x293.md) | 2分周と8分周を独立駆動できる4ビット2進カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x295](74x295.md) | 4-bit right-shift / left-shift register with 3-state outputs | [09](../patterns/09_registers/README.md) |
| [74x298](74x298.md) | 2本の4ビット入力から選んだ語をクロックの立ち下がりで保存する。 | [09](../patterns/09_registers/README.md) |
| [74x299](74x299.md) | 入出力兼用端子を持つ8ビット双方向シフトレジスタ。両端の状態は専用端子でも読める。 | [09](../patterns/09_registers/README.md) |
| [74x354](74x354.md) | データとアドレスの透明ラッチを別々に制御する8入力セレクタ。選択した値を正相・逆相の3ステート出力へ送る。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x356](74x356.md) | アドレスラッチと立ち上がりで更新するデータレジスタを内蔵する8→1マルチプレクサ。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x365](74x365.md) | 6回路の非反転三状態バッファを2本のイネーブルで一括制御する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x366](74x366.md) | 6回路の反転三状態バッファを2本のイネーブルで一括制御する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x367](74x367.md) | 非反転三状態バッファを4回路と2回路のグループに分けて制御する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x368](74x368.md) | 反転三状態バッファを4回路と2回路のグループに分けて制御する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x373](74x373.md) | 8回路の非反転 D ラッチ。三状態出力の有効化は保持動作と独立している。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x374](74x374.md) | Octal D-type flip-flop with 3-state outputs | [05](../patterns/05_flipflops_latches/README.md) |
| [74x375](74x375.md) | 共通イネーブルの2ビット D ラッチを2組。電源端子を対角に配置する。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x377](74x377.md) | Octal D-type flip-flop with clock enable | [05](../patterns/05_flipflops_latches/README.md) |
| [74x378](74x378.md) | 共通ロード許可を持つ6回路の D フリップフロップ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x379](74x379.md) | 共通ロード許可と相補出力を持つ4回路の D フリップフロップ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x381](74x381.md) | 4-bit arithmetic logic unit / function generator | [10](../patterns/10_arithmetic/README.md) |
| [74x382](74x382.md) | 4ビット ALU。算術モードではリップルキャリーと符号付きオーバーフローを出力する。論理モードの両端子は X。 | [10](../patterns/10_arithmetic/README.md) |
| [74x385](74x385.md) | Quad serial adder / subtractor | [10](../patterns/10_arithmetic/README.md) |
| [74x386](74x386.md) | 2入力 XOR を4回路。第3回路のピン配置が 74x86 と異なる。 | [04](../patterns/04_xor_xnor_gates/README.md) |
| [74x390](74x390.md) | 2分周・5分周段を2組持つ10進カウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x393](74x393.md) | 別々のクロックと非同期クリアを持つ4ビット2進リップルカウンタを2回路。 | [08](../patterns/08_counters/README.md) |
| [74x395](74x395.md) | 立ち下がりでシフトまたは並列ロードする4ビットレジスタ。出力禁止中にも直列出力を利用できる。 | [09](../patterns/09_registers/README.md) |
| [74x396](74x396.md) | 4ビット×2段の並列アクセスシフトレジスタ。ストローブ禁止中は出力を Low にする。 | [09](../patterns/09_registers/README.md) |
| [74x399](74x399.md) | 2本の4ビット入力から選んだ語をクロックの立ち上がりで保存する。 | [09](../patterns/09_registers/README.md) |
| [74x423](74x423.md) | 再トリガ可能な単安定回路。A または B の条件付きエッジで動作し、クリア解除単独ではパルスを開始しない。 | [08](../patterns/08_counters/README.md) |
| [74x461](74x461.md) | 同期クリア・保持・ロード・加算を選べるカスケード対応の8ビットカウンタ。 | [08](../patterns/08_counters/README.md) |
| [74x521](74x521.md) | 8ビットがすべて一致し、イネーブルが Low のとき一致出力が Low になる。 | [10](../patterns/10_arithmetic/README.md) |
| [74x533](74x533.md) | 8回路の反転 D ラッチと三状態出力。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x540](74x540.md) | 8回路の反転バッファ。2本のイネーブルが両方Lで出力し、どちらかがHなら全出力Z。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x541](74x541.md) | 8回路の非反転バッファ。2本のイネーブルが両方Lで出力し、どちらかがHなら全出力Z。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x543](74x543.md) | 方向ごとに入力保持と三状態出力の制御を持つ8ビットトランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x563](74x563.md) | 入力と出力をパッケージの左右に分けた8回路の反転 D ラッチ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x564](74x564.md) | 立ち上がりでラッチする反転出力の8ビット D レジスタ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x573](74x573.md) | 入力と出力をパッケージの左右に分けた8回路の非反転 D ラッチ。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x574](74x574.md) | Octal D-type flip-flop with 3-state outputs (flow-through pinout) | [05](../patterns/05_flipflops_latches/README.md) |
| [74x590](74x590.md) | 8ビット2進カウンタを別クロックのレジスタで読み出す。三状態出力と負論理キャリーを持つ。 | [08](../patterns/08_counters/README.md) |
| [74x592](74x592.md) | 8ビット入力レジスタからロードできるカウンタ。端子 RCO で FFh 到達を出力する。 | [08](../patterns/08_counters/README.md) |
| [74x595](74x595.md) | 8-bit shift register with 3-state output register | [05](../patterns/05_flipflops_latches/README.md) |
| [74x597](74x597.md) | 入力用の8ビットレジスタと独立したシフトレジスタ。並列転送とマスターリセットの同時有効時は不定。 | [09](../patterns/09_registers/README.md) |
| [74x620](74x620.md) | 8ビット反転トランシーバ。両方向有効時は反転関係を保って値を保持する。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x623](74x623.md) | 両方向を個別に有効化できる8ビット非反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x640](74x640.md) | 方向指定と出力許可を持つ8ビット反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x645](74x645.md) | 方向指定と出力許可を持つ8ビット非反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x646](74x646.md) | 各方向に独立した保存レジスタを持つ8ビット非反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x648](74x648.md) | 各方向に独立した保存レジスタを持つ8ビット反転トランシーバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x670](74x670.md) | 独立した読み書きアドレスと三状態出力を持つ4語×4ビットのレジスタファイル。 | [12](../patterns/12_memory_storage/README.md) |
| [74x682](74x682.md) | 8ビットの大小比較で一致と大なりをそれぞれ負論理で出力する。 | [10](../patterns/10_arithmetic/README.md) |
| [74x688](74x688.md) | 8ビットがすべて一致し、イネーブルが Low のとき一致出力が Low になる。 | [10](../patterns/10_arithmetic/README.md) |
| [74x725](74x725.md) | 2本の共通選択線を持つ4回路の4→1マルチプレクサ。 | [07](../patterns/07_data_selectors_mux_demux/README.md) |
| [74x760](74x760.md) | 4回路ずつ個別に有効化できる非反転のオープンコレクタドライバ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x804](74x804.md) | 2入力 NAND ドライバを6回路。 | [02](../patterns/02_nand_and_gates/README.md) |
| [74x825](74x825.md) | 8ビットのDフリップフロップ。クロック許可、非同期クリア、3本の三状態制御を備える。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x841](74x841.md) | 10回路を一括制御する正相 D ラッチと三状態出力。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x845](74x845.md) | 8ビット透明 D ラッチ。非同期プリセットとクリアを備え、両方 Low の場合はプリセットが優先する。 | [05](../patterns/05_flipflops_latches/README.md) |
| [74x1000](74x1000.md) | Quad 2-input NAND buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1002](74x1002.md) | Quad 2-input NOR buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1004](74x1004.md) | 反転ドライバを6回路。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1032](74x1032.md) | Quad 2-input OR buffer | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1034](74x1034.md) | 非反転ドライバを6回路。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1244](74x1244.md) | 4チャネルずつ個別に許可できる低電力の8ビット非反転三状態バッファ。 | [01](../patterns/01_buffers_inverters/README.md) |
| [74x1804](74x1804.md) | Hex 2-input NAND driver | [02](../patterns/02_nand_and_gates/README.md) |
| [74x5074](74x5074.md) | 同期用途の2回路 D フリップフロップ。論理機能と非同期制御を再現し、メタステーブル期間や時間特性は扱わない。 | [05](../patterns/05_flipflops_latches/README.md) |

仮想 IC の出典・端子配列の一覧は [モデル定義](../scripts/virtual_part_sources.json) を参照。
