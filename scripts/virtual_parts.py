"""Digital equivalents of the exact DIP variants listed in virtual_part_sources.json."""
import json
from pathlib import Path

from virtual_bus import MODELS as BUS_MODELS
from virtual_combinational import MODELS as COMBINATIONAL_MODELS
from virtual_counters import MODELS as COUNTER_MODELS
from virtual_legacy_logic import MODELS as LEGACY_LOGIC, expanded_term
from virtual_storage import MODELS as STORAGE_MODELS
from virtual_rare import MODELS as RARE_MODELS


class Device:
    def __init__(self, record):
        self.record = record
        self.ports = [
            (str(number), name, direction)
            for number, (name, direction) in enumerate((pin.split(":") for pin in record["pinLayout"].split()), start=1)
        ]
        self.signals = {name: number for number, name, direction in self.ports if direction != "nc"}
        self.gates = []
        self.serial = 0

    def temp(self):
        self.serial += 1
        return f"n{self.serial}"

    def wire(self, name):
        if name.startswith("#") or (name.startswith("n") and name[1:].isdigit()):
            return name
        return self.signals[name]

    def add(self, op, output, *inputs):
        self.gates.append((op, [self.wire(name) for name in output], [self.wire(name) for name in inputs]))

    def gate(self, op, *inputs, into=None):
        result = into if into is not None else self.temp()
        self.add(op, [result], *inputs)
        return result

    def invert(self, signal):
        return self.gate("NOT", signal)

    def flip(self, d, clock, *, into=None, complement=None, clear="#1", preset="#1", falling=False):
        q = into if into is not None else self.temp()
        outputs = [q] if complement is None else [q, complement]
        self.add("FALL" if falling else "RISE", outputs, d, clock, preset, clear)
        return q

    def tri(self, output, value, enable):
        self.add("TRI", [output], value, enable)

    def sum_bit(self, a, b, carry):
        propagate = self.gate("XOR", a, b)
        carry_out = self.gate("OR", self.gate("AND", a, b), self.gate("AND", carry, propagate))
        return self.gate("XOR", propagate, carry), carry_out

    def select(self, selectors, values):
        for select in selectors:
            values = [self.gate("MUX", select, a, b) for a, b in zip(values[::2], values[1::2])]
        return values[0]

    def model(self):
        record = self.record
        prefix = f'{record["manufacturer"]} {record["variant"]} {record["package"]}, {record["document"]} {record["pages"]}'
        assessed = f'reviewed {record["checked"]} ({record["confidence"]}%)'
        return record["part"], f'{prefix}; {assessed}; {record["url"]}', self.ports, self.gates, 2


def gates(device, operation, count, inputs, open_collector=False):
    for index in range(1, count + 1):
        args = [f"{index}{letter}" for letter in inputs]
        output = f"{index}Y"
        if open_collector:
            device.gate("OC", device.gate(operation, *args), into=output)
        else:
            device.gate(operation, *args, into=output)


def buffered(device, groups, width, *, active_high=False):
    for group in range(1, groups + 1):
        enable = f"{group}OE"
        if not active_high:
            enable = device.invert(enable)
        for bit in range(1, width + 1):
            suffix = "" if width == 1 else str(bit)
            device.tri(f"{group}Y{suffix}", f"{group}A{suffix}", enable)


def octal(device, part):
    clear = "CLR" if part == "273" else "#1"
    enable = device.invert("OE") if part in {"374", "574"} else None
    for index in range(1, 9):
        data, output = f"{index}D", f"{index}Q"
        if part == "377":
            data = device.gate("MUX", "CLKEN", data, output)
        if enable is None:
            device.flip(data, "CLK", into=output, clear=clear)
        else:
            device.tri(output, device.flip(data, "CLK"), enable)


def shift295(device):
    previous = "SER"
    for name in "ABCD":
        out = device.temp()
        data = device.gate("MUX", "LD/SH", previous, name)
        device.flip(data, "CLK", into=out, falling=True)
        device.tri(f"Q{name}", out, "OC")
        previous = out


def shift595(device):
    previous = "SER"
    enable = device.invert("OE")
    for name in "ABCDEFGH":
        shift = device.flip(previous, "SRCLK", clear="SRCLR", into="QH'" if name == "H" else None)
        storage = device.flip(shift, "RCLK")
        device.tri(f"Q{name}", storage, enable)
        previous = shift


def carry182(device):
    group_carry = "#0"
    carry = "CN"
    propagate = []
    for index in range(4):
        p = device.invert(f"P{index}")
        g = device.invert(f"G{index}")
        propagate.append(p)
        group_carry = device.gate("OR", g, device.gate("AND", p, group_carry))
        if index < 3:
            carry = device.gate("OR", g, device.gate("AND", p, carry), into="CN+" + "XYZ"[index])
    device.gate("NAND", *propagate, into="P")
    device.gate("NOT", group_carry, into="G")


def multiply(device, start, *, full=False):
    product = ["#0"] * 8
    for offset, digit in enumerate("ABCD"):
        carry = "#0"
        for column in range(offset, 8):
            term = "#0"
            if column - offset < 4:
                term = device.gate("AND", f"1{digit}", "2" + "ABCD"[column - offset])
            product[column], carry = device.sum_bit(product[column], term, carry)
    disabled = device.gate("OR", "GA", "GB")
    if full:
        enabled = device.invert(disabled)
        for bit, result in enumerate(product):
            device.tri(f"Y{bit}", result, enabled)
    else:
        for bit in range(start, start + 4):
            device.gate("OC", device.gate("OR", disabled, product[bit]), into=f"Y{bit}")


def memory(device, part):
    select, rw = ("ME", "WE") if part == "89" else ("S", "RW")
    addresses = [f"A{i}" for i in range(4)]
    inverted = [device.invert(a) for a in addresses]
    write = device.gate("NOR", select, rw)
    read = device.gate("AND", device.invert(select), rw)
    enables = [
        device.gate("AND", write, *(a if word & (1 << bit) else inv
                    for bit, (a, inv) in enumerate(zip(addresses, inverted))))
        for word in range(16)
    ]
    for bit in range(1, 5):
        data = f"D{bit}"
        cells = [device.gate("LATCH", data, en) for en in enables]
        word = device.select(addresses, cells)
        if part == "89":
            # When WE is low the output follows inverted D even with ME high.
            sink = device.gate("MUX", rw, data, device.gate("AND", read, word))
            device.gate("OC", device.invert(sink), into=f"Q{bit}")
        else:
            device.tri(f"Q{bit}", device.invert(word), read)



def fifo227(device):
    write_ptr = [device.temp() for _ in range(5)]
    read_ptr = [device.temp() for _ in range(5)]
    difference = [device.gate("XOR", w, r) for w, r in zip(write_ptr, read_ptr)]
    same_slot = device.gate("NOR", *difference[:4])
    empty = device.gate("AND", same_slot, device.invert(difference[4]))
    full = device.gate("AND", same_slot, difference[4])
    write_ok, read_ok = device.invert(full), device.invert(empty)
    device.gate("AND", "IRE", device.gate("OR", device.invert("CLR"),
                device.gate("AND", write_ok, device.invert("LDCK"))), into="IR")
    device.gate("AND", "ORE", "CLR", read_ok, "UNCK", into="OR")

    for pointer, enable, clock, falling in (
        (write_ptr, write_ok, "LDCK", True), (read_ptr, read_ok, "UNCK", False)
    ):
        carry = enable
        for bit in pointer:
            device.flip(device.gate("XOR", bit, carry), clock, into=bit, clear="CLR", falling=falling)
            carry = device.gate("AND", bit, carry)

    inverted = [device.invert(a) for a in write_ptr[:4]]
    write_address = [
        device.gate("AND", write_ok, "CLR", *(a if word & (1 << bit) else inv
                    for bit, (a, inv) in enumerate(zip(write_ptr, inverted))))
        for word in range(16)
    ]
    for bit in range(4):
        stored = [device.temp() for _ in range(16)]
        for word, q in enumerate(stored):
            d = device.gate("MUX", write_address[word], q, f"D{bit}")
            device.flip(d, "LDCK", into=q, falling=True)
        selected = device.select(read_ptr[:4], stored)
        valid = device.gate("MUX", read_ok, "#X", selected)
        device.gate("OC", device.gate("MUX", "OE", "#1", valid), into=f"Q{bit}")


def alu381_382(device, part):
    select = [f"S{i}" for i in range(3)]
    a = [f"A{i}" for i in range(4)]
    b = [f"B{i}" for i in range(4)]
    not_a, not_b = [device.invert(bit) for bit in a], [device.invert(bit) for bit in b]
    results = [["#0"] * 4]
    flag_outputs = ("G", "P") if part == "381" else ("CN4", "OVR")
    flags = {pin: ["#X"] for pin in flag_outputs}
    for lhs, rhs in ((b, not_a), (a, not_b), (a, b)):
        carry, generate, propagate = "CN", "#0", []
        result = []
        for x, y in zip(lhs, rhs):
            carry_in = carry
            value, carry = device.sum_bit(x, y, carry)
            result.append(value)
            if part == "381":
                p = device.gate("XOR", x, y)
                propagate.append(p)
                generate = device.gate("OR", device.gate("AND", x, y), device.gate("AND", p, generate))
        results.append(result)
        if part == "381":
            flags["G"].append(device.invert(generate))
            flags["P"].append(device.gate("NAND", *propagate))
        else:
            flags["CN4"].append(carry)
            flags["OVR"].append(device.gate("XOR", carry_in, carry))
    for op in ("XOR", "OR", "AND"):
        results.append([device.gate(op, x, y) for x, y in zip(a, b)])
    results.append(["#1"] * 4)
    for bit, choices in enumerate(zip(*results)):
        device.gate("BUF", device.select(select, list(choices)), into=f"F{bit}")
    for pin, choices in flags.items():
        device.gate("BUF", device.select(select, choices + ["#X"] * 4), into=pin)


def serial385(device):
    for lane in range(1, 5):
        sub = f"{lane}S/A"
        b = device.gate("XOR", f"{lane}B", sub)
        carry = device.temp()
        result, next_carry = device.sum_bit(f"{lane}A", b, carry)
        preset = device.gate("OR", "CLR", device.invert(sub))
        clear = device.gate("OR", "CLR", sub)
        device.flip(next_carry, "CLK", into=carry, clear=clear, preset=preset)
        device.flip(result, "CLK", into=f"{lane}SUM", clear="CLR")


def counter93(device):
    clear = device.gate("NAND", "R0(1)", "R0(2)")
    for bit, clock in zip("ABCD", ("CKA", "CKB", "QB", "QC")):
        output, feedback = f"Q{bit}", device.temp()
        device.flip(feedback, clock, into=output, complement=feedback, clear=clear, falling=True)


SIMPLE = {
    "15": ("AND", 3, "ABC", True),
    "34": ("BUF", 6, "A"),
    "36": ("NOR", 4, "AB"),
    "40": ("NAND", 2, "ABCD"),
    "386": ("XOR", 4, "AB"),
    "02": ("NOR", 4, "AB"),
    "03": ("NAND", 4, "AB", True),
    "05": ("NOT", 6, "A", True),
    "06": ("NOT", 6, "A", True),
    "07": ("BUF", 6, "A", True),
    "09": ("AND", 4, "AB", True),
    "12": ("NAND", 3, "ABC", True),
    "26": ("NAND", 4, "AB", True),
    "27": ("NOR", 3, "ABC"),
    "32": ("OR", 4, "AB"),
    "33": ("NOR", 4, "AB", True),
    "37": ("NAND", 4, "AB"),
    "38": ("NAND", 4, "AB", True),
    "86": ("XOR", 4, "AB"),
    "136": ("XOR", 4, "AB", True),
    "260": ("NOR", 2, "ABCDE"),
    "804": ("NAND", 6, "AB"),
    "1004": ("NOT", 6, "A"),
    "1034": ("BUF", 6, "A"),
    "00": ("NAND", 4, "AB"),
    "04": ("NOT", 6, "A"),
    "08": ("AND", 4, "AB"),
    "10": ("NAND", 3, "ABC"),
    "11": ("AND", 3, "ABC"),
    "14": ("NOT", 6, "A"),
    "20": ("NAND", 2, "ABCD"),
    "21": ("AND", 2, "ABCD"),
    "132": ("NAND", 4, "AB"),
    "1000": ("NAND", 4, "AB"),
    "1002": ("NOR", 4, "AB"),
    "1032": ("OR", 4, "AB"),
    "1804": ("NAND", 6, "AB"),
}


def timing_device(device, part):
    for lane in (1, 2):
        if part == "124":
            device.add("OSC", [f"{lane}Y"], device.invert(f"{lane}EN"))
        else:
            op = {"123": "PULSE", "221": "PULSE_ONCE", "423": "PULSE_NO_CLEAR"}[part]
            trigger = device.gate("AND", device.invert(f"{lane}AN"), f"{lane}B")
            device.add(op, [f"{lane}Q", f"{lane}QN"], trigger, f"{lane}CLR")


def build(device, part):
    if part in SIMPLE:
        gates(device, *SIMPLE[part])
    elif part in COMBINATIONAL_MODELS:
        COMBINATIONAL_MODELS[part](device)
    elif part in STORAGE_MODELS:
        STORAGE_MODELS[part](device, part)
    elif part in COUNTER_MODELS:
        COUNTER_MODELS[part](device, part)
    elif part in BUS_MODELS:
        BUS_MODELS[part](device, part)
    elif part in LEGACY_LOGIC:
        LEGACY_LOGIC[part](device)
    elif part in RARE_MODELS:
        RARE_MODELS[part](device, part)
    elif part in {"123", "124", "221", "423"}:
        timing_device(device, part)
    elif part == "23":
        for i in (1, 2):
            data = device.gate("OR", *(f"{i}{letter}" for letter in "ABCD"))
            strobed = device.gate("AND", f"{i}G", data)
            expansion = expanded_term(device, "1X", "1XN") if i == 1 else "#0"
            device.gate("NOR", strobed, expansion, into=f"{i}Y")
    elif part in {"74", "5074"}:
        for i in (1, 2):
            opposite = f"~{{{i}Q}}" if part == "74" else f"{i}QN"
            device.flip(f"{i}D", f"{i}CLK", into=f"{i}Q", complement=opposite,
                        clear=f"{i}CLR", preset=f"{i}PRE")
    elif part == "82":
        first, carry = device.sum_bit("A1", "B1", "C0")
        second, carry = device.sum_bit("A2", "B2", carry)
        for name, value in (("SUM1", first), ("SUM2", second), ("C2", carry)):
            device.gate("BUF", value, into=name)
    elif part in {"89", "189"}:
        memory(device, part)
    elif part == "93":
        counter93(device)
    elif part in {"125", "126"}:
        buffered(device, 4, 1, active_high=part == "126")
    elif part == "182":
        carry182(device)
    elif part == "227":
        fifo227(device)
    elif part in {"244", "1244"}:
        buffered(device, 2, 4)
    elif part == "265":
        for i in range(1, 5):
            a = f"{i}A"
            positive = device.gate("AND", a, f"{i}B") if i in (2, 3) else a
            device.gate("BUF", positive, into=f"{i}W")
            device.gate("NOT", positive, into=f"{i}Y")
    elif part in {"273", "374", "377", "574"}:
        octal(device, part)
    elif part == "280":
        device.gate("XOR", *"ABCDEFGHI", into="ODD")
        device.gate("NOT", "ODD", into="EVEN")
    elif part in {"274", "284", "285"}:
        multiply(device, 4 if part == "284" else 0, full=part == "274")
    elif part == "295":
        shift295(device)
    elif part in {"381", "382"}:
        alu381_382(device, part)
    elif part == "385":
        serial385(device)
    elif part == "595":
        shift595(device)
    else:
        raise ValueError(f"No implementation for {part}")


def parts():
    path = Path(__file__).with_name("virtual_part_sources.json")
    for record in json.loads(path.read_text(encoding="utf-8")):
        device = Device(record)
        build(device, record["part"][3:])
        yield device.model()
