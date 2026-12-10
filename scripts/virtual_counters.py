"""Digital counter and shift-register models."""

from virtual_combinational import numbered


def arithmetic_step(device, bits, carry, *, down=False):
    result = []
    for bit in bits:
        result.append(device.gate("XOR", bit, carry))
        carry = device.gate("AND", carry, device.invert(bit) if down else bit)
    return result


def matches(device, bits, code):
    return device.gate("AND", *(pin if code & (1 << i) else device.invert(pin)
                               for i, pin in enumerate(bits)))


def sequence(device, bits, states):
    return [device.select(bits, ["#X" if value is None else ("#1" if value & (1 << i) else "#0")
                                 for value in states])
            for i in range(len(bits))]


def preload_controls(device, active, data, clear="#1"):
    preset = device.gate("NAND", active, data, clear)
    reset = device.gate("AND", clear, device.gate("NAND", active, device.invert(data)))
    return preset, reset


def synchronous_count(device, part):
    outputs = [f"Q{letter}" for letter in "ABCD"]
    enable = device.gate("AND", "ENP", "ENT")
    if part == "162":
        incremented = sequence(device, outputs, [*range(1, 10), 0, *([None] * 6)])
    else:
        incremented = arithmetic_step(device, outputs, "#1")
    for data, old, new in zip("ABCD", outputs, incremented, strict=True):
        advance = device.gate("MUX", enable, old, new)
        value = device.gate("MUX", "LOAD", data, advance)
        if part != "161":
            value = device.gate("AND", value, "CLR")
        device.flip(value, "CLK", clear="CLR" if part == "161" else "#1", into=old)
    device.gate("AND", "ENT", matches(device, outputs, 9 if part == "162" else 15), into="RCO")


# Manufacturer state diagrams define transitions for all six non-BCD input codes.
DECADE_UP = [*range(1, 10), 0, 9, 4, 9, 0, 9, 0]
DECADE_DOWN = [9, *range(9), 9, 10, 3, 4, 5, 6]


def up_down_count(device, part):
    decimal = part in {"190", "192"}
    dual_clock = part in {"192", "193"}
    outputs = [f"Q{letter}" for letter in "ABCD"]
    if dual_clock:
        clock = device.gate("AND", "UP", "DOWN")
        direction = device.gate("LATCH", device.invert("DOWN"), device.invert(clock))
        enable = "#1"
        clear = device.invert("CLR")
    else:
        clock, direction, clear = "CLK", "DOWN", "#1"
        enable = device.invert("CTEN")
    if decimal:
        up = sequence(device, outputs, DECADE_UP)
        down = sequence(device, outputs, DECADE_DOWN)
    else:
        up = arithmetic_step(device, outputs, "#1")
        down = arithmetic_step(device, outputs, "#1", down=True)
    load = device.invert("LOAD")
    for data, old, u, d in zip("ABCD", outputs, up, down, strict=True):
        advance = device.gate("MUX", direction, u, d)
        next_data = device.gate("MUX", enable, old, advance)
        preset, reset = preload_controls(device, load, data, clear)
        device.flip(next_data, clock, into=old, clear=reset, preset=preset)
    high = matches(device, outputs, 9 if decimal else 15)
    low = matches(device, outputs, 0)
    if dual_clock:
        device.gate("NAND", high, device.invert("UP"), into="CO")
        device.gate("NAND", low, device.invert("DOWN"), into="BO")
    else:
        terminal = device.gate("MUX", "DOWN", high, low, into="MAXMIN")
        device.gate("NAND", terminal, enable, device.invert("CLK"), into="RCO")


def ripple_chain(device, clock, outputs, clear):
    for output in outputs:
        device.flip(device.invert(output), clock, into=output, clear=clear, falling=True)
        clock = output


def ripple_count(device, part):
    for prefix in (("1", "2") if part in {"390", "393"} else ("",)):
        qa, qb, qc, qd = [f"{prefix}Q{letter}" for letter in "ABCD"]
        clear = device.invert(f"{prefix}CLR") if prefix else device.gate("NAND", "R01", "R02")
        if part == "393":
            ripple_chain(device, f"{prefix}CLK", [qa, qb, qc, qd], clear)
            continue
        preset = "#1"
        if part == "90":
            preset = device.gate("NAND", "R91", "R92")
            clear = device.gate("OR", clear, device.invert(preset))
        device.flip(device.invert(qa), f"{prefix}CKA", into=qa, clear=clear, preset=preset, falling=True)
        if part == "293":
            ripple_chain(device, "CKB", [qb, qc, qd], clear)
        else:
            next_bits = sequence(device, [qb, qc, qd], [1, 2, 3, 4, 0, None, None, None])
            for output, data in zip([qb, qc, qd], next_bits, strict=True):
                reset, set_n = (clear, preset) if output == qd else (device.gate("AND", clear, preset), "#1")
                device.flip(data, f"{prefix}CKB", into=output, clear=reset, preset=set_n, falling=True)


def serial_register(device, part):
    if part == "164":
        data = device.gate("AND", "A", "B")
        for lane in "ABCDEFGH":
            data = device.flip(data, "CLK", into=f"Q{lane}", clear="CLR")
        return
    clock = device.gate("OR", "CLK", "INH")
    data = "SER"
    load = device.invert("LOAD")
    for lane in "ABCDEFGH":
        output = "QH" if lane == "H" else None
        if part == "165":
            preset, clear = preload_controls(device, load, lane)
        else:
            preset, clear = "#1", "CLR"
            data = device.gate("MUX", load, data, lane)
        data = device.flip(data, clock, into=output, complement="QHN" if output and part == "165" else None,
                           clear=clear, preset=preset)


def shift_194(device):
    state = numbered("Q", 4)
    right = ["DSR", *state[:-1]]
    left = [*state[1:], "DSL"]
    for bit, output in enumerate(state):
        data = device.select(["S0", "S1"], [output, right[bit], left[bit], f"D{bit}"])
        device.flip(data, "CP", into=output, clear="MR")


def mux_register(device, part):
    for bit in "ABCD":
        source = device.gate("MUX", "WS", f"{bit}1", f"{bit}2")
        device.flip(source, "CLK", into=f"Q{bit}", falling=part == "298")


def counter_with_register(device, part):
    state = [device.temp() for _ in range(8)]
    enabled = device.invert("CCKEN")
    increment = arithmetic_step(device, state, enabled)
    if part == "592":
        load = device.invert("CLOAD")
    else:
        output_enable = device.invert("G")
    for lane, value, current in zip("ABCDEFGH", increment, state, strict=True):
        if part == "592":
            datum = device.flip(lane, "RCK")
            preset, clear = preload_controls(device, load, datum, "CCLR")
        else:
            preset, clear = "#1", "CCLR"
        device.flip(value, "CCK", into=current, clear=clear, preset=preset)
        if part == "590":
            device.tri(f"Q{lane}", device.flip(current, "RCK"), output_enable)
    device.gate("NAND", *state, into="RCO")


def shift_597(device):
    data = "DS"
    load = device.invert("PL")
    valid = device.gate("OR", "PL", "MR")
    for i in range(8):
        held = device.flip(f"D{i}", "STCP")
        preset, clear = preload_controls(device, load, held, "MR")
        preset = device.gate("AND", preset, valid)
        data = device.flip(data, "SHCP", clear=clear, preset=preset)
    device.gate("MUX", valid, "#X", data, into="Q7")


MODELS = {
    **{part: synchronous_count for part in ("161", "162", "163")},
    **{part: up_down_count for part in ("190", "191", "192", "193")},
    **{part: ripple_count for part in ("90", "293", "390", "393")},
    **{part: serial_register for part in ("164", "165", "166")},
    **{part: mux_register for part in ("298", "399")},
    **{part: counter_with_register for part in ("590", "592")},
    "194": lambda device, _: shift_194(device),
    "597": lambda device, _: shift_597(device),
}
