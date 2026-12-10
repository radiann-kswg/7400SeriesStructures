"""Arithmetic units and legacy clocked devices."""

from virtual_combinational import numbered
from virtual_counters import arithmetic_step


def alu_181(device):
    carry = device.invert("CN")
    generated = "#0"
    propagate = []
    for bit in range(4):
        a, b = f"A{bit}", f"B{bit}"
        b_n = device.invert(b)
        p = device.gate("OR", a, device.gate("AND", b, "S0"), device.gate("AND", b_n, "S1"))
        g = device.gate("AND", a, device.gate("OR", device.gate("AND", b_n, "S2"),
                                              device.gate("AND", b, "S3")))
        device.gate("XOR", p, g, device.gate("OR", carry, "M"), into=f"F{bit}")
        carry = device.gate("OR", g, device.gate("AND", p, carry))
        generated = device.gate("OR", g, device.gate("AND", p, generated))
        propagate.append(p)
    device.gate("NAND", *propagate, into="P")
    device.gate("NOT", generated, into="G")
    device.gate("NOT", carry, into="CN4")
    device.gate("OC", device.gate("AND", *numbered("F", 4)), into="EQ")


def shift_register(device, part):
    value = "SER" if part == "395" else device.gate("MUX", "QA", "J", "KN")
    enable = device.invert("OC") if part == "395" else None
    for lane in "ABCD":
        output = f"Q{lane}"
        if part == "195":
            data = device.gate("MUX", "LOAD", lane, value)
            complement = "QDN" if lane == "D" else None
            value = device.flip(data, "CLK", into=output, complement=complement, clear="CLR")
        else:
            data = device.gate("MUX", "LOAD", value, lane)
            value = device.flip(data, "CLK", into="QD_SERIAL" if lane == "D" else None,
                                clear="CLR", falling=True)
            device.tri(output, value, enable)


def jk_276(device):
    for lane in range(1, 5):
        q = f"{lane}Q"
        data = device.gate("MUX", q, f"{lane}J", f"{lane}KN")
        device.flip(data, f"{lane}CLK", into=q, clear="CLR", preset="PRE", falling=True)


def counter_461(device):
    state = [device.temp() for _ in range(8)]
    advance = arithmetic_step(device, state, device.invert("CI"))
    enabled = device.invert("OC")
    for bit, (old, next_value) in enumerate(zip(state, advance, strict=True)):
        value = device.select(["I0", "I1"], ["#0", old, f"D{bit}", next_value])
        device.flip(value, "CLK", into=old)
        device.tri(f"Q{bit}", old, enabled)
    device.gate("NAND", *state, into="CO")


def storage_interface(device, part):
    enabled = device.gate("NOR", "OC1", "OC2", "OC3")
    if part == "845":
        preset = device.invert("PRE")
        control = device.gate("OR", "LE", preset, device.invert("CLR"))
    else:
        control = "EN"
    start = 0 if part == "825" else 1
    for lane in range(start, start + 8):
        datum = f"{lane}D"
        if part == "845":
            value = device.gate("OR", preset, device.gate("AND", "CLR", datum))
            state = device.gate("LATCH", value, control)
        else:
            state = device.temp()
            value = device.gate("MUX", control, datum, state)
            device.flip(value, "CLK", into=state, clear="CLR")
        device.tri(f"{lane}Q", state, enabled)


MODELS = {
    "181": lambda device, _: alu_181(device),
    "195": shift_register,
    "276": lambda device, _: jk_276(device),
    "395": shift_register,
    "461": lambda device, _: counter_461(device),
    "825": storage_interface,
    "845": storage_interface,
}
