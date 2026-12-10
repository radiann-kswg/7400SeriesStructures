"""Convert the existing KiCad logic checks to portable test vectors."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from figures_gates import SPECS
from verify_logic import Sim, TMP, export_netlist, find_cli, load


class Trace(Sim):
    def __init__(self, *args):
        super().__init__(*args)
        self.steps = []

    def apply(self, env):
        super().apply(env)
        self.steps.append({"drive": env, "expect": {}})

    def get(self, net):
        value = super().get(net)
        self.steps[-1]["expect"][net] = 3 if value is None else value
        return value


def main():
    models = []
    for path, spec in SPECS.items():
        cached = Path(TMP) / path.replace("/", "__").replace(".kicad_sch", ".xml")
        netlist = cached if "--cached-netlists" in sys.argv and cached.exists() else export_netlist(find_cli(), path)
        trace = Trace(*load(netlist))
        spec(trace)
        models.append({"id": f"pattern/{Path(path).stem}", "steps": trace.steps})
    print(json.dumps(models, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
