"""Wire verified gate, decoder, multiplexer and buffer functions."""


def bus_buffer(device, data, outputs, enable, *, invert=False):
    for a, y in zip(data, outputs, strict=True):
        device.tri(y, device.invert(a) if invert else a, enable)


def numbered(prefix, count, start=0):
    return [f"{prefix}{i}" for i in range(start, start + count)]


def decode(device, address, outputs, enables, *, low=False, open_collector=False):
    inverse = [device.invert(pin) for pin in address]
    for code, out in enumerate(outputs):
        match = [pin if code & (1 << bit) else inverse[bit] for bit, pin in enumerate(address)]
        if open_collector:
            device.gate("OC", device.gate("NAND", *enables, *match), into=out)
        else:
            device.gate("NAND" if low else "AND", *enables, *match, into=out)


def decoder_138(device):
    enabled = ["G1", device.invert("~{G2A}"), device.invert("~{G2B}")]
    decode(device, "ABC", [f"~{{Y{y}}}" for y in range(8)], enabled, low=True)


def dual_decoder(device, part):
    for bank in (1, 2):
        enables = [device.invert(f"~{{{bank}G}}")]
        if part in {"155", "156"}:
            enables += ["1C" if bank == 1 else device.invert("~{2C}")]
        address = [f"{bank}A", f"{bank}B"] if part == "139" else ["A", "B"]
        decode(device, address, [f"~{{{bank}Y{i}}}" for i in range(4)], enables,
               low=True, open_collector=part == "156")


def mux_151(device):
    selected = device.select("ABC", numbered("D", 8))
    device.gate("AND", device.invert("~{G}"), selected, into="Y")
    device.gate("NOT", "Y", into="W")


def mux_153(device):
    for bank in (1, 2):
        selected = device.select("AB", numbered(f"{bank}C", 4))
        device.gate("AND", device.invert(f"~{{{bank}G}}"), selected, into=f"{bank}Y")


def quad_mux(device, part):
    enable = device.invert("~{G}")
    for lane in range(1, 5):
        selected = device.gate("MUX", "~{A}/B", f"{lane}A", f"{lane}B")
        if part in {"157", "158"}:
            device.gate("NAND" if part == "158" else "AND", enable, selected, into=f"{lane}Y")
        else:
            device.tri(f"{lane}Y", device.invert(selected) if part == "258" else selected, enable)


def buffer_240_241(device, part):
    for bank in (1, 2):
        data = numbered(f"{bank}A", 4, 1)
        output = numbered(f"{bank}Y", 4, 1)
        if part == "240":
            bus_buffer(device, data, [f"~{{{y}}}" for y in output],
                       device.invert(f"~{{{bank}G}}"), invert=True)
        else:
            enable = device.invert("~{1OE}") if bank == 1 else "2OE"
            bus_buffer(device, data, output, enable)


def mux_354(device):
    capture_address = device.invert("~{LE}")
    capture_data = device.invert("~{E}")
    address = [device.gate("LATCH", pin, capture_address) for pin in numbered("S", 3)]
    data = [device.gate("LATCH", pin, capture_data) for pin in numbered("D", 8)]
    selected = device.select(address, data)
    enable = device.gate("AND", device.invert("~{OE1}"), device.invert("~{OE2}"), "OE3")
    device.tri("Y", selected, enable)
    device.tri("~{Y}", device.invert(selected), enable)


def buffer_540_541(device, part):
    enable = device.gate("NOR", "~{OE1}", "~{OE2}")
    bus_buffer(device, numbered("A", 8, 1), numbered("Y", 8, 1), enable, invert=part == "540")


def decimal_decoder(device, *, open_collector):
    decode(device, "ABCD", numbered("Y", 10), [], low=True, open_collector=open_collector)


def address_decoder(device, part):
    width = 4 if part == "154" else 3
    address = numbered("A", width)
    if part == "154":
        enables = [device.invert("E1"), device.invert("E2")]
    elif part == "238":
        enables = [device.invert("G0"), device.invert("G1"), "G2"]
    else:
        transparent = device.invert("LE")
        address = [device.gate("LATCH", pin, transparent) for pin in address]
        enables = ["OE0", device.invert("OE1")]
    decode(device, address, numbered("Y", 1 << width), enables, low=part in {"137", "154"})


def priority_encoder(device, part):
    start, stop, width = (1, 10, 4) if part == "147" else (0, 8, 3)
    enable = "#1" if part == "147" else device.invert("EI")
    active = [device.invert(f"I{code}") for code in range(start, stop)]
    selected = ["#0"] * width
    for code, pin in zip(range(start, stop), active, strict=True):
        for bit, signal in enumerate(selected):
            selected[bit] = device.gate("MUX", pin, signal, "#1" if code & (1 << bit) else "#0")
    prefix = "Y" if part == "147" else "A"
    for bit, result in enumerate(selected):
        device.gate("NAND", enable, result, into=f"{prefix}{bit}")
    if part == "148":
        found = device.gate("OR", *active)
        device.gate("NAND", enable, found, into="GS")
        device.gate("NAND", enable, device.invert(found), into="EO")


def mux_251(device):
    selected = device.select("ABC", numbered("D", 8))
    enable = device.invert("OE")
    device.tri("Y", selected, enable)
    device.tri("W", device.invert(selected), enable)


def mux_253(device):
    for bank in (1, 2):
        value = device.select(["S0", "S1"], numbered(f"{bank}I", 4))
        device.tri(f"{bank}Y", value, device.invert(f"{bank}OE"))


def add_283(device):
    carry = "CIN"
    for bit in range(4):
        result, carry = device.sum_bit(f"A{bit}", f"B{bit}", carry)
        device.gate("BUF", result, into=f"S{bit}")
    device.gate("BUF", carry, into="COUT")


def buffer_365_366(device, part):
    enable = device.gate("NOR", "~{OE1}", "~{OE2}")
    output = numbered("Y", 6, 1)
    if part == "366":
        output = [f"~{{{pin}}}" for pin in output]
    bus_buffer(device, numbered("A", 6, 1), output, enable, invert=part == "366")


def buffer_367_368(device, part):
    for bank, width in ((1, 4), (2, 2)):
        enable = device.invert(f"~{{{bank}OE}}")
        bus_buffer(device, numbered(f"{bank}A", width, 1), numbered(f"{bank}Y", width, 1),
                   enable, invert=part == "368")


def compare_8bit(device, part):
    equal = [device.invert(device.gate("XOR", f"P{index}", f"Q{index}")) for index in range(8)]
    if part == "682":
        greater = "#0"
        for bit, matches in enumerate(equal):
            greater = device.gate("MUX", matches, f"P{bit}", greater)
        device.gate("NOT", greater, into="GT_N")
        enabled = "#1"
    else:
        enabled = device.invert("G" if part == "521" else "OE")
    device.gate("NAND", enabled, *equal, into="EQ_N")


def buffer_760(device):
    for bank in (1, 2):
        disabled = f"~{{{bank}OE}}"
        for lane in range(1, 5):
            value = device.gate("OR", disabled, f"{bank}A{lane}")
            device.gate("OC", value, into=f"{bank}Y{lane}")


MODELS = {
    "42": lambda device: decimal_decoder(device, open_collector=False),
    "137": lambda device: address_decoder(device, "137"),
    "145": lambda device: decimal_decoder(device, open_collector=True),
    "147": lambda device: priority_encoder(device, "147"),
    "148": lambda device: priority_encoder(device, "148"),
    "154": lambda device: address_decoder(device, "154"),
    "158": lambda device: quad_mux(device, "158"),
    "237": lambda device: address_decoder(device, "237"),
    "238": lambda device: address_decoder(device, "238"),
    "251": mux_251,
    "253": mux_253,
    "258": lambda device: quad_mux(device, "258"),
    "283": add_283,
    "365": lambda device: buffer_365_366(device, "365"),
    "366": lambda device: buffer_365_366(device, "366"),
    "367": lambda device: buffer_367_368(device, "367"),
    "368": lambda device: buffer_367_368(device, "368"),
    "521": lambda device: compare_8bit(device, "521"),
    "682": lambda device: compare_8bit(device, "682"),
    "688": lambda device: compare_8bit(device, "688"),
    "760": buffer_760,
    "30": lambda device: device.gate("NAND", *"ABCDEFGH", into="Y"),
    "133": lambda device: device.gate("NAND", *"ABCDEFGHIJKLM", into="Y"),
    "138": decoder_138,
    "139": lambda device: dual_decoder(device, "139"),
    "151": mux_151,
    "153": mux_153,
    "155": lambda device: dual_decoder(device, "155"),
    "156": lambda device: dual_decoder(device, "156"),
    "157": lambda device: quad_mux(device, "157"),
    "240": lambda device: buffer_240_241(device, "240"),
    "241": lambda device: buffer_240_241(device, "241"),
    "257": lambda device: quad_mux(device, "257"),
    "354": mux_354,
    "540": lambda device: buffer_540_541(device, "540"),
    "541": lambda device: buffer_540_541(device, "541"),
}
