"""Legacy gates, comparators and seven-segment devices."""

from virtual_combinational import decode, numbered


def expanded_term(device, positive="X", negative="XN"):
    data = device.gate("DEFAULT", positive, "#0")
    complement = device.gate("DEFAULT", negative, "#1")
    return device.gate("AND", data, device.invert(complement))


def aoi(device, output, terms, expansion="#0"):
    product = [device.gate("AND", *term) for term in terms]
    device.gate("NOR", *product, expansion, into=output)


def dual_aoi(device, part):
    first = ("1A 1B", "1C 1D") if part == "50" else ("1A 1B 1C", "1D 1E 1F")
    aoi(device, "1Y", [term.split() for term in first],
        expansion=expanded_term(device) if part == "50" else "#0")
    aoi(device, "2Y", [["2A", "2B"], ["2C", "2D"]])


def expander_60(device):
    for lane in (1, 2):
        data = [f"{lane}{pin}" for pin in "ABCD"]
        result = device.gate("AND", *data, into=f"{lane}X")
        device.gate("NOT", result, into=f"{lane}XN")


def compare_85(device):
    gt = device.gate("NOR", "LT_IN", "EQ_IN")
    lt = device.gate("NOR", "GT_IN", "EQ_IN")
    eq = "EQ_IN"
    for i in range(4):
        a, b = f"A{i}", f"B{i}"
        match = device.invert(device.gate("XOR", a, b))
        gt = device.gate("MUX", match, a, gt)
        lt = device.gate("MUX", match, b, lt)
        eq = device.gate("AND", match, eq)
    for pin, output in zip((gt, eq, lt), ("GT", "EQ", "LT"), strict=True):
        device.gate("BUF", pin, into=output)


def seven_segment(device, part):
    symbols = ["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "cdefg", "abc",
               "abcdefg", "abcfg", "deg", "cdg", "bfg", "adfg", "defg", ""]
    if part != "47":
        symbols[6] += "a"
        symbols[9] += "d"
    lt = device.gate("DEFAULT", "LT", "#1")
    rbi = device.gate("DEFAULT", "RBI", "#1")
    bi = device.gate("DEFAULT", "BI_RBO", "#1")
    zero = device.gate("NOR", *"ABCD", rbi)
    rbo = device.gate("NAND", lt, zero)
    device.gate("OC", rbo, into="BI_RBO")
    for segment in "abcdefg":
        selected = device.select("ABCD", ["#1" if segment in digit else "#0" for digit in symbols])
        lit = device.gate("AND", bi, device.gate("OR", selected, device.invert(lt)))
        device.gate("OC", lit if part == "249" else device.invert(lit), into=segment)


def mux_725(device):
    for lane in range(4):
        data = [f"D{lane}{name}" for name in "abcd"]
        selected = device.select(["S0", "S1"], data)
        device.gate("BUF", selected, into=f"Q{lane}")


MODELS = {
    "47": lambda device: seven_segment(device, "47"),
    "50": lambda device: dual_aoi(device, "50"),
    "51": lambda device: dual_aoi(device, "51"),
    "53": lambda device: aoi(device, "Y", ["AB", "CD", "EF", "GH"], expansion=expanded_term(device)),
    "54": lambda device: aoi(device, "Y", ["AB", "CDE", "FGH", "IJ"]),
    "60": expander_60,
    "64": lambda device: aoi(device, "Y", ["ABCD", "EF", "GHI", "JK"]),
    "85": compare_85,
    "141": lambda device: decode(device, "ABCD", numbered("Y", 10), [], low=True, open_collector=True),
    "247": lambda device: seven_segment(device, "247"),
    "249": lambda device: seven_segment(device, "249"),
    "725": mux_725,
}
