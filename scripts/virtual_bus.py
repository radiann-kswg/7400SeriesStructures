"""Register files, bus transceivers and devices with programmable routing."""

from virtual_combinational import numbered


def register_file(device, part):
    write_enable = device.invert("WE")
    read_enable = device.invert("RE")
    address = ["WA0", "WA1"]
    inverse = [device.invert(pin) for pin in address]
    write = [device.gate("AND", write_enable, *(pin if slot & (1 << bit) else inverse[bit]
                                               for bit, pin in enumerate(address)))
             for slot in range(4)]
    for bit in range(4):
        words = [device.gate("LATCH", f"D{bit}", enable) for enable in write]
        word = device.select(["RA0", "RA1"], words)
        if part == "170":
            device.gate("OC", device.gate("OR", "RE", word), into=f"Q{bit}")
        else:
            device.tri(f"Q{bit}", word, read_enable)


def directional_bus(device, part):
    enable = device.invert("OE")
    a_to_b = device.gate("AND", enable, "DIR")
    b_to_a = device.gate("NOR", "OE", "DIR")
    registered = part in {"646", "648"}
    invert = part in {"640", "648"}
    for lane in range(1, 9):
        a, b = f"A{lane}", f"B{lane}"
        to_b, to_a = a, b
        if registered:
            to_b = device.gate("MUX", "SAB", a, device.flip(a, "CLKAB"))
            to_a = device.gate("MUX", "SBA", b, device.flip(b, "CLKBA"))
        device.tri(b, device.invert(to_b) if invert else to_b, a_to_b)
        device.tri(a, device.invert(to_a) if invert else to_a, b_to_a)


def independent_bus(device, part):
    a_to_b = device.invert("AB") if part in {"242", "243"} else "AB"
    b_to_a = "BA" if part in {"242", "243"} else device.invert("BA")
    if part == "242":
        to_b = device.gate("AND", a_to_b, device.invert(b_to_a))
        to_a = device.gate("AND", b_to_a, device.invert(a_to_b))
        for lane in range(1, 5):
            device.tri(f"B{lane}", device.invert(f"A{lane}"), to_b)
            device.tri(f"A{lane}", device.invert(f"B{lane}"), to_a)
        return

    hold = device.gate("AND", a_to_b, b_to_a)
    capture = device.gate("XOR", a_to_b, b_to_a)
    invert = part == "620"
    for lane in range(1, 5 if part == "243" else 9):
        a, b = f"A{lane}", f"B{lane}"
        projected_a = device.invert(b) if invert else b
        captured = device.gate("MUX", a_to_b, projected_a, a)
        stored = device.gate("LATCH", captured, capture)
        to_a = device.gate("MUX", hold, projected_a, stored)
        to_b = device.gate("MUX", hold, a, stored)
        device.tri(a, to_a, b_to_a)
        device.tri(b, device.invert(to_b) if invert else to_b, a_to_b)


def bus_543(device):
    for source, dest in ("AB", "BA"):
        direction = source + dest
        capture = device.gate("NOR", f"E{direction}", f"LE{direction}")
        transmit = device.gate("NOR", f"E{direction}", f"OE{direction}")
        for lane in range(8):
            state = device.gate("LATCH", f"{source}{lane}", capture)
            device.tri(f"{dest}{lane}", state, transmit)


def shift_299(device):
    port = list("ABCDEFGH")
    state = ["QA", *(device.temp() for _ in range(6)), "QH"]
    loading = device.gate("AND", "S0", "S1")
    enabled = device.gate("NOR", loading, "G1", "G2")
    right, left = ["SR", *state[:-1]], [*state[1:], "SL"]
    for bit, out in enumerate(state):
        data = device.select(["S0", "S1"], [out, right[bit], left[bit], port[bit]])
        device.flip(data, "CLK", clear="CLR", into=out)
        device.tri(port[bit], out, enabled)


def register_mux_356(device):
    select = device.invert("LE")
    address = [device.gate("LATCH", pin, select) for pin in numbered("S", 3)]
    data = [device.flip(pin, "CP") for pin in numbered("D", 8)]
    result = device.select(address, data)
    enabled = device.gate("AND", device.invert("OE1"), device.invert("OE2"), "OE3")
    device.tri("YN", device.invert(result), enabled)
    device.tri("Y", result, enabled)


def shift_396(device):
    enabled = device.invert("G")
    for lane in range(1, 5):
        first = device.flip(f"D{lane}", "CLK")
        second = device.flip(first, "CLK")
        device.gate("AND", enabled, first, into=f"1Q{lane}")
        device.gate("AND", enabled, second, into=f"2Q{lane}")


def latch_841(device):
    enabled = device.invert("OE")
    for lane in range(1, 11):
        state = device.gate("LATCH", f"{lane}D", "LE")
        device.tri(f"{lane}Q", state, enabled)


MODELS = {
    **{part: register_file for part in ("170", "670")},
    **{part: directional_bus for part in ("245", "640", "645", "646", "648")},
    **{part: independent_bus for part in ("242", "243", "620", "623")},
    "299": lambda device, _: shift_299(device),
    "356": lambda device, _: register_mux_356(device),
    "396": lambda device, _: shift_396(device),
    "543": lambda device, _: bus_543(device),
    "841": lambda device, _: latch_841(device),
}
