"""Pin-level digital models for flip-flops, latches and storage registers."""

from virtual_combinational import numbered


def jk_pair(device, part):
    for lane in (1, 2):
        clock = "CLK" if part == "114" else f"{lane}CLK"
        clear = "#1" if part == "113" else "CLR" if part == "114" else f"{lane}CLR"
        preset = "#1" if part in {"73", "107"} else f"{lane}PRE"
        output = f"{lane}Q"
        k_n = f"{lane}KN" if part == "109" else device.invert(f"{lane}K")
        value = device.gate("MUX", output, f"{lane}J", k_n)
        device.flip(value, clock, into=output, complement=f"{lane}QN",
                    clear=clear, preset=preset, falling=part != "109")


def gated_latches(device, part):
    if part == "75":
        lanes = [(f"{bank}D{i}", f"{bank}Q{i}", f"{bank}E") for bank in (1, 2) for i in (0, 1)]
    else:
        lanes = [(f"{i}D", f"{i}Q", "E12" if i <= 2 else "E34") for i in range(1, 5)]
    for data, output, enable in lanes:
        device.gate("LATCH", data, enable, into=output)
        device.gate("NOT", output, into=f"{output}N")


def d_register(device, part):
    lanes = 6 if part in {"174", "378"} else 4
    for lane in range(1, lanes + 1):
        data = f"{lane}D"
        output = f"{lane}Q"
        complement = f"{lane}QN" if part in {"175", "379"} else None
        if part in {"378", "379"}:
            value = device.gate("MUX", "G", data, output)
            clear = "#1"
        else:
            value = data
            clear = "CLR"
        device.flip(value, "CLK", into=output, complement=complement, clear=clear)


def register_173(device):
    hold = device.gate("OR", "G1", "G2")
    enabled = device.gate("NOR", "M", "N")
    clear_n = device.invert("CLR")
    for lane in range(1, 5):
        state = device.temp()
        value = device.gate("MUX", hold, f"{lane}D", state)
        device.flip(value, "CLK", into=state, clear=clear_n)
        device.tri(f"{lane}Q", state, enabled)


def latch_259(device):
    address = numbered("S", 3)
    inverted = [device.invert(pin) for pin in address]
    clear = device.invert("CLR")
    for lane in range(8):
        selected = [pin if lane & (1 << bit) else inverted[bit] for bit, pin in enumerate(address)]
        write = device.gate("AND", device.invert("G"), *selected)
        data = device.gate("AND", "D", write)
        enable = device.gate("OR", write, clear)
        device.gate("LATCH", data, enable, into=f"Q{lane}")


def latch_279(device):
    for lane in range(1, 5):
        set_n = (device.gate("AND", f"{lane}S1", f"{lane}S2") if lane in (1, 3) else f"{lane}S")
        update = device.gate("NAND", set_n, f"{lane}R")
        device.gate("LATCH", device.invert(set_n), update, into=f"{lane}Q")


def octal_storage(device, part):
    enabled = device.invert("OE")
    start = 0 if part in {"533", "563", "564"} else 1
    for lane in range(start, start + 8):
        data = f"{lane}D"
        preserved = device.flip(data, "CP") if part == "564" else device.gate("LATCH", data, "LE")
        if part in {"533", "563", "564"}:
            preserved = device.invert(preserved)
        device.tri(f"{lane}Q", preserved, enabled)


MODELS = {
    **{part: jk_pair for part in ("73", "76", "107", "109", "112", "113", "114")},
    **{part: gated_latches for part in ("75", "375")},
    **{part: d_register for part in ("174", "175", "378", "379")},
    **{part: octal_storage for part in ("373", "533", "563", "564", "573")},
    "173": lambda device, _: register_173(device),
    "259": lambda device, _: latch_259(device),
    "279": lambda device, _: latch_279(device),
}
