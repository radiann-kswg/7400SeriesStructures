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
        if part == "157":
            device.gate("AND", enable, selected, into=f"{lane}Y")
        else:
            device.tri(f"{lane}Y", selected, enable)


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


MODELS = {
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
