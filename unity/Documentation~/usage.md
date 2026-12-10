# 7400 Series Structures 仮想 IC

ピン番号で接続できる180型番の仮想 IC と、KiCad のネットリストから生成した 25 回路を収録する。Unity と .NET は同じ C# ソースを使い、C# と JavaScript は同じ回路定義からカタログを生成する。

## 導入

| 環境 | 方法 |
| --- | --- |
| Unity 2022.3 以降 | Package Manager の **Add package from disk** で、このリポジトリの `unity/package.json` を選ぶ。カスタム asmdef から使う場合は `RadianN.Logic7400` をアセンブリ参照に加える。 |
| .NET | `dotnet add reference <checkout>/dotnet/RadianN.Logic7400.csproj`。NuGet 用のローカル成果物は `dotnet pack dotnet/RadianN.Logic7400.csproj --output .temp/packages` で生成する。 |
| Node.js | 利用プロジェクトから `npm install <checkout>`。ES Modules で `@radiann-kswg/7400-series-structures` を読み込む。配布用のローカル tarball は `npm pack --pack-destination .temp` で生成する。 |
| ブラウザー | 静的配信した `js/index.mjs` を `<script type="module">` 内から読み込む。依存モジュールも同じ `js/` に置く。 |

## NAND の出力を読む

### Unity・.NET

```csharp
using RadianN.Logic7400;

var circuit = new Circuit();
var nand = circuit.Add("U1", "74x00");
circuit.Drive(nand.Net(1), Level.High);
circuit.Drive(nand.Net(2), Level.High);
circuit.Step();
Level y = nand.Read(3); // Low
```

### JavaScript

```js
import { Circuit, Logic } from '@radiann-kswg/7400-series-structures';

const circuit = new Circuit();
const nand = circuit.add('U1', '74x00');
circuit.drive(nand.net(1), Logic.High);
circuit.drive(nand.net(2), Logic.High);
circuit.step();
const y = nand.read(3); // Logic.Low
```

`Circuit.Models`（C#）または `models`（JavaScript）でモデルの ID、出典、端子一覧を取得できる。IC は `74xNN`、KiCad 回路は `pattern/<回路図のファイル名から拡張子を除いたもの>` を使う。たとえば `pattern/full_adder` のポートには `A`、`B`、`CIN`、`S`、`COUT` がある。IC のポートにはパッケージのピン番号を使う。

複数の端子に同じネット名を指定すると接続できる。たとえば先の例で `circuit.add('U1', '74x00', { 3: 'n' })` と `circuit.add('U2', '74x04', { 1: 'n' })` を使うと、NAND からインバータへ信号が伝わる。C# では第3引数に `IReadOnlyDictionary<string, string>` を渡す。

## シミュレーションの規約

- `Drive` は次の `Step` に適用する入力を指定する。連続した `Step` の間に明示的に L→H または H→L を与えることでクロックを進められる。
- 未駆動のネットは `Z`。`Drive(net, Z)` で外部駆動を解除し、`Pull(net, High)` でプルアップを指定できる。複数の駆動が食い違うと `X` になる。
- IC は理想電源で動作する。順序回路は通常 `X` から始まり、リセットやクロックで状態が定まる。既存の KiCad パターンに含まれる抽象フリップフロップとラッチは、既存検証に合わせて L から始まる。
- `Step` は組合せ回路を安定させたあと、同じクロックエッジで動く素子を同時に更新する。遅延ゼロで安定しない回路では例外を返す。
- シミュレーションは論理レベルと状態遷移が対象。伝搬時間、シュミット入力の電圧ヒステリシス、電源断、トランジスタの電流や電圧は、回路資料で扱う。
- `74x23`・`74x50`・`74x53` の拡張端子は `74x60` の論理等価出力に接続できる。`74x381` の論理演算時の G/P は資料上のドントケアを `X` で返す。`74x227` はデータシートのクロック順序に従う機能モデルで、パルス幅・セットアップ時間はモデル化しない。

## 単安定回路と発振器

`74x123`・`74x221`・`74x423` は、チャネルごとのパルス幅を第4引数の `timingTicks` で受け取る。`74x124` では同じ引数が発振器の半周期を指定する。配列の順序は第1、第2チャネル。各値は正の整数で、省略時は両方とも1ステップである。

```csharp
var timer = circuit.Add("U2", "74x123", connections: null, timingTicks: new[] { 4, 8 });
```

```js
const timer = circuit.add('U2', '74x123', {}, [4, 8]);
```

パルス幅にはトリガを検出した `Step` を含む。発振器は有効化後に Low から始まり、半周期ごとにトグルする。外付け RC、124の周波数制御電圧、発振の立ち上がり時間は、配置時に指定するステップ数へ置き換える。端子一覧で `analog` と表示される端子は仮想ネットへ接続できない。

表示デコーダの `BI_RBO` は、論理モデルでは非アクティブ時に解放する。外部からのブランキングが不要なら未接続で動作する。共有線を High として読み取るときは `Pull` で指定する。

## 検証とモデルの追加

IC の型番、パッケージ、資料、参照日とピン対応はリポジトリの `scripts/virtual_part_sources.json` に記録する。KiCad パターンは回路図を正本とする。IC のゲート等価モデルと回路図を編集したら、リポジトリのルートでカタログと検証データを再生成する。

```powershell
py scripts/gen_virtual_models.py
py scripts/gen_virtual_models.py --check
py tests/export_patterns.py | Set-Content -Encoding utf8 .temp/pattern-vectors.json
node tests/verify.mjs .temp/pattern-vectors.json .temp/all-vectors.json
dotnet run --project tests/dotnet/Verify7400.csproj --artifacts-path .temp/dotnet-artifacts -- .temp/all-vectors.json
```
