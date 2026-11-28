"""Gate-level figures for patterns/ (unit grid: s.P(ux, uy) -> mm, 1 unit = 2.54 mm).

Each function draws one figure on a gen_sch.Sch. SPECS gives the intended behaviour of each
figure; scripts/verify_logic.py simulates KiCAD's netlist of the generated file against it.
These are textbook structures, not copies of any datasheet logic diagram.
"""
import itertools

ABCD = "ABCD"


# ------------------------------------------------------------------ 01 buffers
def buffer_three_state(s):
    P = s.P; s.autoj = True
    b1 = s.g("TRI", "U1", 22, 12); b2 = s.g("TRI", "U2", 22, 20)
    s.tin(b1["I"], "A1", 4); s.tin(b2["I"], "A2", 4)
    s.wire(b1["EN"], P(22, 8)); s.label("EN1", *P(22, 8), side="right")
    s.wire(b2["EN"], P(22, 16)); s.label("EN2", *P(22, 16), side="right")
    s.wire(b1["O"], P(30, 12), P(30, 16)); s.wire(b2["O"], P(30, 20), P(30, 16))
    s.wire(P(30, 16), P(36, 16)); s.label("BUS", *P(36, 16), side="right")
    s.text("Two 3-state buffers sharing one bus line. Only one enable may be active at a time;\\n"
           "with both disabled the line floats (Hi-Z).", *P(10, 27))


# ------------------------------------------------------------------ 02 NAND / AND
def and_from_nand(s):
    P = s.P; s.autoj = True
    g1 = s.g("NAND2", "G1", 20, 14); u1 = s.g("NOT", "U1", 28, 14)
    s.tin(g1["A"], "A"); s.tin(g1["B"], "B"); s.wire(g1["Y"], u1["I"]); s.tout(u1["O"], "Y")
    s.text("AND = NAND followed by an inverter. The inverting gate is the primitive in TTL and CMOS.", *P(10, 21))


def and_or_invert(s):
    P = s.P; s.autoj = True
    g1 = s.g("AND2", "G1", 20, 12); g2 = s.g("AND2", "G2", 20, 18); g3 = s.g("NOR2", "G3", 32, 15)
    for pin, n in ((g1["A"], "A"), (g1["B"], "B"), (g2["A"], "C"), (g2["B"], "D")): s.tin(pin, n)
    s.wire(g1["Y"], P(26, 12), P(26, 14), g3["A"]); s.wire(g2["Y"], P(26, 18), P(26, 16), g3["B"])
    s.tout(g3["Y"], "Y")
    s.text("AND-OR-INVERT: Y = NOT(A.B + C.D). One inversion only, so it is as fast as a single gate.", *P(10, 25))


# ------------------------------------------------------------------ 03 NOR / OR
def or_from_nand(s):
    P = s.P; s.autoj = True
    u1 = s.g("NOT", "U1", 18, 12); u2 = s.g("NOT", "U2", 18, 16); g1 = s.g("NAND2", "G1", 27, 14)
    s.tin(u1["I"], "A"); s.tin(u2["I"], "B")
    s.wire(u1["O"], P(22, 12), P(22, 13), g1["A"]); s.wire(u2["O"], P(22, 16), P(22, 15), g1["B"])
    s.tout(g1["Y"], "Y")
    s.text("De Morgan: NOT(NOT A . NOT B) = A + B. An OR built from inverters and one NAND.", *P(10, 22))


def nor_with_strobe(s):
    P = s.P; s.autoj = True
    gs = [s.g("AND2", "G%d" % (i + 1), 20, y) for i, y in enumerate((12, 17, 22, 27))]
    g5 = s.g("NOR4", "G5", 34, 19.5)
    for g, n in zip(gs, ABCD): s.tin(g["A"], n); s.tin(g["B"], "G")
    s.wire(gs[0]["Y"], P(28, 12), P(28, 18), g5["A"]); s.wire(gs[1]["Y"], P(27, 17), P(27, 19), g5["B"])
    s.wire(gs[2]["Y"], P(27, 22), P(27, 20), g5["C"]); s.wire(gs[3]["Y"], P(28, 27), P(28, 21), g5["D"])
    s.tout(g5["Y"], "Y")
    s.text("NOR with a common strobe: Y = NOT(G.(A + B + C + D)). G low forces Y high.", *P(10, 33))


# ------------------------------------------------------------------ 04 XOR
def xor_from_nand(s):
    P = s.P; s.autoj = True
    g1 = s.g("NAND2", "G1", 20, 17); g2 = s.g("NAND2", "G2", 30, 13); g3 = s.g("NAND2", "G3", 30, 21); g4 = s.g("NAND2", "G4", 40, 17)
    s.label("A", *P(12, 12)); s.wire(P(12, 12), P(15, 12)); s.wire(P(15, 12), g2["A"]); s.wire(P(15, 12), P(15, 16), g1["A"])
    s.label("B", *P(12, 22)); s.wire(P(12, 22), P(15, 22)); s.wire(P(15, 22), g3["B"]); s.wire(P(15, 22), P(15, 18), g1["B"])
    s.wire(g1["Y"], P(25, 17)); s.wire(P(25, 17), P(25, 14), g2["B"]); s.wire(P(25, 17), P(25, 20), g3["A"])
    s.wire(g2["Y"], P(35, 13), P(35, 16), g4["A"]); s.wire(g3["Y"], P(35, 21), P(35, 18), g4["B"])
    s.tout(g4["Y"], "Y")
    s.text("XOR from four NAND gates (one 74x00). G1 is shared by both product terms.", *P(10, 28))


# ------------------------------------------------------------------ 06 decoder
def decoder_2to4(s):
    P = s.P; s.autoj = True
    u1 = s.g("NOT", "U1", 16, 6); u2 = s.g("NOT", "U2", 16, 11); u3 = s.g("NOT", "U3", 16, 15)
    s.label("A", *P(10, 4)); s.wire(P(10, 4), P(12, 4)); s.wire(P(12, 4), P(22, 4)); s.wire(P(12, 4), P(12, 6), u1["I"])
    s.wire(u1["O"], P(24, 6))
    s.label("B", *P(10, 9)); s.wire(P(10, 9), P(12, 9)); s.wire(P(12, 9), P(26, 9)); s.wire(P(12, 9), P(12, 11), u2["I"])
    s.wire(u2["O"], P(28, 11))
    s.label("~{G}", *P(10, 15)); s.wire(P(10, 15), u3["I"]); s.wire(u3["O"], P(30, 15))
    railx = {"A": 22, "nA": 24, "B": 26, "nB": 28, "EN": 30}
    top = {"A": 4, "nA": 6, "B": 9, "nB": 11, "EN": 15}
    last = {}
    for i, (y, (a, b)) in enumerate(zip((19, 25, 31, 37), (("nA", "nB"), ("A", "nB"), ("nA", "B"), ("A", "B")))):
        g = s.g("NAND3", "G%d" % i, 38, y)
        s.wire(P(railx[a], y - 1), g["A"]); s.wire(P(railx[b], y), g["B"]); s.wire(P(30, y + 1), g["C"])
        last[a], last[b], last["EN"] = y - 1, y, y + 1
        s.tout(g["Y"], "~{Y%d}" % i)
    for k in top:
        s.wire(P(railx[k], top[k]), P(railx[k], last[k]))
    s.text("2-to-4 line decoder with active-low enable and outputs (one half of a 74x139-type decoder).\\n"
           "Each output NAND picks one combination of A/B, true or complemented.", *P(10, 43))


# ------------------------------------------------------------------ 07 multiplexer
def _mux2(s, a, b, sel):
    P = s.P
    u1 = s.g("NOT", "U1", 17, 15); g1 = s.g("AND2", "G1", 26, 12); g2 = s.g("AND2", "G2", 26, 20); g3 = s.g("OR2", "G3", 38, 16)
    s.label(a, *P(12, 11)); s.wire(P(12, 11), g1["A"])
    s.label(b, *P(12, 19)); s.wire(P(12, 19), g2["A"])
    s.label(sel, *P(12, 25)); s.wire(P(12, 25), P(14, 25)); s.wire(P(14, 25), P(21, 25), P(21, 21), g2["B"])
    s.wire(P(14, 25), P(14, 15), u1["I"]); s.wire(u1["O"], P(21, 15), P(21, 13), g1["B"])
    s.wire(g1["Y"], P(32, 12), P(32, 15), g3["A"]); s.wire(g2["Y"], P(32, 20), P(32, 17), g3["B"])
    return g3


def mux_2to1(s):
    s.autoj = True
    g3 = _mux2(s, "A", "B", "S"); s.tout(g3["Y"], "Y")
    s.text("2-to-1 multiplexer, AND-OR form: Y = A.NOT(S) + B.S. Wider selectors add one AND per input.", *s.P(10, 30))


# ------------------------------------------------------------------ 08 counters
def ripple_counter(s):
    P = s.P; s.autoj = True
    xs = (18, 30, 42, 54)
    ff = [s.g("TFF", "T%d" % i, x, 16) for i, x in enumerate(xs)]
    s.label("CLK", *P(12, 16)); s.wire(P(12, 16), ff[0]["C"])
    for i, (x, f) in enumerate(zip(xs, ff)):
        if i < 3:
            s.wire(f["Q"], P(x + 6, 16)); s.wire(P(x + 6, 16), ff[i + 1]["C"]); s.wire(P(x + 6, 16), P(x + 6, 12))
        else:
            s.wire(f["Q"], P(x + 6, 16), P(x + 6, 12))
        s.label("Q" + ABCD[i], *P(x + 6, 12), side="right")
        s.wire(f["R"], P(x, 22))
    s.label("~{CLR}", *P(12, 22)); s.wire(P(12, 22), P(54, 22))
    s.text("Ripple (asynchronous) binary counter: each toggle flip-flop is clocked by the falling edge of the previous Q.\\n"
           "The carry ripples through, so the outputs do not change at the same instant.", *P(10, 28))


def synchronous_counter(s):
    P = s.P; s.autoj = True
    ff = [s.g("DFF", "FF%d" % i, 40, 10 + 9 * i) for i in range(4)]
    for i, f in enumerate(ff):
        s.tin(f["C"], "CLK"); s.tout(f["Q"], "Q" + ABCD[i], 4)
        if i: s.nc(*f["QN"])
    s.wire(ff[0]["QN"], P(45, 11), P(45, 13), P(34, 13), P(34, 9), ff[0]["D"])
    x1 = s.g("XOR2", "G1", 30, 18); s.tin(x1["A"], "QB"); s.tin(x1["B"], "QA"); s.wire(x1["Y"], ff[1]["D"])
    x2 = s.g("XOR2", "G2", 30, 27); a2 = s.g("AND2", "G4", 20, 29)
    s.tin(x2["A"], "QC"); s.tin(a2["A"], "QA"); s.tin(a2["B"], "QB")
    s.wire(a2["Y"], P(25, 29), P(25, 28), x2["B"]); s.wire(x2["Y"], ff[2]["D"])
    x3 = s.g("XOR2", "G3", 30, 36); a3 = s.g("AND3", "G5", 20, 38)
    s.tin(x3["A"], "QD")
    for p, n in zip("ABC", ("QA", "QB", "QC")): s.tin(a3[p], n)
    s.wire(a3["Y"], P(25, 38), P(25, 37), x3["B"]); s.wire(x3["Y"], ff[3]["D"])
    s.text("Synchronous binary counter: every flip-flop shares CLK. A bit toggles (XOR) when all lower bits are 1 (AND).\\n"
           "Net labels QA..QD replace the feedback wires.", *P(10, 46))


# ------------------------------------------------------------------ 09 registers
def shift_register(s):
    P = s.P; s.autoj = True
    xs = (18, 30, 42, 54)
    ff = [s.g("DFF", "FF%d" % i, x, 14) for i, x in enumerate(xs)]
    s.label("SER", *P(12, 13)); s.wire(P(12, 13), ff[0]["D"])
    s.label("CLK", *P(10, 19)); s.wire(P(10, 19), P(49, 19))
    for i, (x, f) in enumerate(zip(xs, ff)):
        s.nc(*f["QN"]); s.wire(P(x - 5, 19), P(x - 5, 15), f["C"])
        if i < 3:
            s.wire(f["Q"], P(x + 6, 13)); s.wire(P(x + 6, 13), ff[i + 1]["D"]); s.wire(P(x + 6, 13), P(x + 6, 9))
        else:
            s.wire(f["Q"], P(x + 6, 13), P(x + 6, 9))
        s.label("Q" + ABCD[i], *P(x + 6, 9), side="right")
    s.text("Serial-in parallel-out shift register: a chain of D flip-flops on a common clock.", *P(10, 25))


def shift_load_bit(s):
    P = s.P; s.autoj = True
    g3 = _mux2(s, "QPREV", "P", "LOAD")
    f = s.g("DFF", "FF1", 48, 17)
    s.wire(g3["Y"], f["D"]); s.tin(f["C"], "CLK"); s.tout(f["Q"], "Q"); s.nc(*f["QN"])
    s.text("One stage of a parallel-load shift register: a 2-to-1 multiplexer in front of the flip-flop\\n"
           "chooses between the previous stage (shift) and the parallel input (load).", *P(10, 30))


def shift_storage_register(s):
    P = s.P; s.autoj = True
    s0 = s.g("DFF_R", "FF1", 18, 14); t0 = s.g("DFF", "FF3", 34, 14); b0 = s.g("TRI_N", "U1", 46, 13)
    s1 = s.g("DFF_R", "FF2", 18, 28); t1 = s.g("DFF", "FF4", 34, 28); b1 = s.g("TRI_N", "U2", 46, 27)
    s.label("SER", *P(12, 13)); s.wire(P(12, 13), s0["D"])
    for f, y in ((s0, 14), (s1, 28)):
        s.tin(f["C"], "SRCLK"); s.nc(*f["QN"])
        s.wire(f["R"], P(18, y + 5)); s.label("~{SRCLR}", *P(18, y + 5))
    for f in (t0, t1):
        s.tin(f["C"], "RCLK"); s.nc(*f["QN"])
    s.wire(s0["Q"], P(24, 13)); s.wire(P(24, 13), t0["D"]); s.wire(P(24, 13), P(24, 22), P(13, 22), P(13, 27), s1["D"])
    s.wire(s1["Q"], P(24, 27)); s.wire(P(24, 27), t1["D"]); s.wire(P(24, 27), P(24, 33)); s.label("SER_OUT", *P(24, 33), side="right")
    s.wire(t0["Q"], b0["I"]); s.wire(t1["Q"], b1["I"])
    for b, y, n in ((b0, 13, "QA"), (b1, 27, "QB")):
        s.wire(b["EN"], P(46, y - 4)); s.label("~{OE}", *P(46, y - 4), side="right"); s.tout(b["O"], n)
    s.text("Shift register feeding a storage register with 3-state outputs (first two bits of a 74x595-type device).\\n"
           "SRCLK shifts, RCLK copies the shift stages to the outputs, OE only gates the output buffers.", *P(10, 39))


# ------------------------------------------------------------------ 10 arithmetic
def half_adder(s):
    P = s.P; s.autoj = True
    g1 = s.g("XOR2", "G1", 24, 13); g2 = s.g("AND2", "G2", 24, 20)
    s.label("A", *P(12, 12)); s.wire(P(12, 12), P(16, 12)); s.wire(P(16, 12), g1["A"]); s.wire(P(16, 12), P(16, 19), g2["A"])
    s.label("B", *P(12, 14)); s.wire(P(12, 14), P(14, 14)); s.wire(P(14, 14), g1["B"]); s.wire(P(14, 14), P(14, 21), g2["B"])
    s.tout(g1["Y"], "S"); s.tout(g2["Y"], "C")
    s.text("Half adder: sum = A XOR B, carry = A AND B.", *P(10, 26))


def full_adder(s):
    P = s.P; s.autoj = True
    g1 = s.g("XOR2", "G1", 22, 12); g2 = s.g("XOR2", "G2", 36, 13); g3 = s.g("AND2", "G3", 36, 20)
    g4 = s.g("AND2", "G4", 22, 26); g5 = s.g("OR2", "G5", 46, 23)
    s.label("A", *P(10, 11)); s.wire(P(10, 11), P(14, 11)); s.wire(P(14, 11), g1["A"]); s.wire(P(14, 11), P(14, 25), g4["A"])
    s.label("B", *P(10, 13)); s.wire(P(10, 13), P(12, 13)); s.wire(P(12, 13), g1["B"]); s.wire(P(12, 13), P(12, 27), g4["B"])
    s.wire(g1["Y"], P(28, 12)); s.wire(P(28, 12), g2["A"]); s.wire(P(28, 12), P(28, 19), g3["A"])
    s.label("CIN", *P(10, 16)); s.wire(P(10, 16), P(30, 16)); s.wire(P(30, 16), P(30, 14), g2["B"]); s.wire(P(30, 16), P(30, 21), g3["B"])
    s.wire(g3["Y"], P(41, 20), P(41, 22), g5["A"]); s.wire(g4["Y"], P(41, 26), P(41, 24), g5["B"])
    s.tout(g2["Y"], "S"); s.tout(g5["Y"], "COUT")
    s.text("Full adder from two half adders and an OR: S = A XOR B XOR CIN, COUT = A.B + CIN.(A XOR B).", *P(10, 32))


# ------------------------------------------------------------------ 11 parity
def parity_tree(s):
    P = s.P; s.autoj = True
    g1 = s.g("XOR2", "G1", 20, 12); g2 = s.g("XOR2", "G2", 20, 20); g3 = s.g("XOR2", "G3", 32, 16); u1 = s.g("NOT", "U1", 40, 22)
    for pin, n in ((g1["A"], "A"), (g1["B"], "B"), (g2["A"], "C"), (g2["B"], "D")): s.tin(pin, n)
    s.wire(g1["Y"], P(26, 12), P(26, 15), g3["A"]); s.wire(g2["Y"], P(26, 20), P(26, 17), g3["B"])
    s.wire(g3["Y"], P(36, 16)); s.wire(P(36, 16), P(44, 16)); s.label("ODD", *P(44, 16), side="right")
    s.wire(P(36, 16), P(36, 22), u1["I"]); s.tout(u1["O"], "EVEN")
    s.text("Parity tree: XOR gates in a tree. ODD is high when an odd number of inputs are high.\\n"
           "More inputs add more levels (a 9-bit checker needs 8 two-input XORs).", *P(10, 28))


# ------------------------------------------------------------------ 12 memory
def ram_cell_array(s):
    P = s.P; s.autoj = True
    u1 = s.g("NOT", "U1", 14, 6); s.tin(u1["I"], "A"); s.tout(u1["O"], "AN")
    rows = ((13, "AN", "L0"), (25, "A", "L1"))
    outs = []
    for i, (y, sel, ref) in enumerate(rows):
        g = s.g("AND2", "G%d" % (i + 1), 20, y); l = s.g("DLATCH", ref, 30, y - 1); r = s.g("AND2", "G%d" % (i + 3), 40, y - 1)
        s.tin(g["A"], sel); s.tin(g["B"], "WE"); s.wire(g["Y"], l["EN"]); s.tin(l["D"], "D")
        s.wire(l["Q"], r["A"]); s.tin(r["B"], sel); outs.append(r["Y"])
    g5 = s.g("OR2", "G5", 50, 18)
    s.wire(outs[0], P(45, 12), P(45, 17), g5["A"]); s.wire(outs[1], P(45, 24), P(45, 19), g5["B"])
    s.tout(g5["Y"], "Q")
    s.text("Two words of one bit: address decode (A / NOT A) gates the write enable of each latch\\n"
           "and selects which latch reaches the output. A real RAM repeats this per word and per bit.", *P(10, 32))


# ------------------------------------------------------------------ 18 carry look-ahead
def carry_lookahead(s):
    P = s.P; s.autoj = True
    x1 = s.g("AND2", "G1", 20, 12); o1 = s.g("OR2", "G2", 34, 11)
    s.tin(x1["A"], "P0"); s.tin(x1["B"], "C0"); s.wire(x1["Y"], o1["B"]); s.tin(o1["A"], "G0"); s.tout(o1["Y"], "C1")
    x2 = s.g("AND2", "G3", 20, 22); x3 = s.g("AND3", "G4", 20, 28); o2 = s.g("OR3", "G5", 34, 24)
    s.tin(x2["A"], "P1"); s.tin(x2["B"], "G0")
    for p, n in zip("ABC", ("P1", "P0", "C0")): s.tin(x3[p], n)
    s.tin(o2["A"], "G1"); s.wire(x2["Y"], P(27, 22), P(27, 24), o2["B"]); s.wire(x3["Y"], P(27, 28), P(27, 25), o2["C"])
    s.tout(o2["Y"], "C2")
    s.text("Carry look-ahead, first two stages: C1 = G0 + P0.C0, C2 = G1 + P1.G0 + P1.P0.C0.\\n"
           "Every carry is two gate levels from the inputs, whatever the word length.", *P(10, 34))


# ------------------------------------------------------------------ added 2026-11-28
def decoder_tree(s):
    P = s.P; s.autoj = True
    d1 = s.g("DEC24", "D1", 36, 12); d2 = s.g("DEC24", "D2", 36, 26)
    for d in (d1, d2):
        s.tin(d["A"], "A0"); s.tin(d["B"], "A1")
    g1 = s.g("OR2", "G1", 24, 14.5); s.tin(g1["A"], "A2"); s.tin(g1["B"], "~{G}")
    s.wire(g1["Y"], P(29, 14.5), P(29, 13.5), d1["G"])
    u1 = s.g("NOT", "U1", 16, 27.5); s.tin(u1["I"], "A2")
    g2 = s.g("OR2", "G2", 24, 28.5); s.wire(u1["O"], g2["A"]); s.tin(g2["B"], "~{G}")
    s.wire(g2["Y"], P(29, 28.5), P(29, 27.5), d2["G"])
    for k, d in enumerate((d1, d2)):
        for i in range(4): s.tout(d["Y%d" % i], "~{Y%d}" % (4 * k + i))
    s.text("Decoder tree: a 3-to-8 decoder from two 2-to-4 decoders (D1, D2, each like the previous figure).\\n"
           "A2 picks which decoder is enabled; the common enable ~{G} is ORed into both enables.", *P(10, 34))


def priority_encoder(s):
    P = s.P; s.autoj = True
    g1 = s.g("OR2", "G1", 24, 10); s.tin(g1["A"], "I3"); s.tin(g1["B"], "I2"); s.tout(g1["Y"], "Y1")
    u1 = s.g("NOT", "U1", 16, 17); s.tin(u1["I"], "I2")
    g2 = s.g("AND2", "G2", 24, 18); s.wire(u1["O"], g2["A"]); s.tin(g2["B"], "I1")
    g3 = s.g("OR2", "G3", 34, 17); s.wire(g2["Y"], g3["B"]); s.tin(g3["A"], "I3"); s.tout(g3["Y"], "Y0")
    g4 = s.g("OR3", "G4", 24, 26)
    for p, n in zip("ABC", ("I0", "I1", "Y1")): s.tin(g4[p], n)
    s.tout(g4["Y"], "V")
    s.text("4-to-2 priority encoder (active high): the highest-numbered active input wins.\\n"
           "Y1 = I3 + I2, Y0 = I3 + I1.NOT(I2), V = any input active.", *P(10, 32))


def parallel_register(s):
    P = s.P; s.autoj = True
    for i in range(4):
        y = 8 + 8 * i
        f = s.g("DFF_R", "FF%d" % i, 24, y)
        s.tin(f["D"], "D%d" % i); s.tin(f["C"], "CLK"); s.tout(f["Q"], "Q%d" % i); s.nc(*f["QN"])
        s.wire(f["R"], P(24, y + 4)); s.label("~{CLR}", *P(24, y + 4), side="right")
    s.text("Parallel (storage) register: D flip-flops side by side on a common clock and clear.\\n"
           "74x273 is this with 8 bits; 374/574 add 3-state outputs, 377 a clock enable.", *P(10, 41))


def serial_adder(s):
    P = s.P; s.autoj = True
    g1 = s.g("XOR2", "G1", 20, 10); s.tin(g1["A"], "A"); s.tin(g1["B"], "B"); s.tout(g1["Y"], "P")
    g2 = s.g("XOR2", "G2", 34, 11); s.tin(g2["A"], "P"); s.tin(g2["B"], "C"); s.tout(g2["Y"], "S")
    g3 = s.g("AND2", "G3", 20, 18); s.tin(g3["A"], "A"); s.tin(g3["B"], "B")
    g4 = s.g("AND2", "G4", 20, 24); s.tin(g4["A"], "P"); s.tin(g4["B"], "C")
    g5 = s.g("OR2", "G5", 30, 21)
    s.wire(g3["Y"], P(25, 18), P(25, 20), g5["A"]); s.wire(g4["Y"], P(25, 24), P(25, 22), g5["B"])
    f = s.g("DFF_R", "FF1", 42, 22)
    s.wire(g5["Y"], f["D"]); s.tin(f["C"], "CLK"); s.tout(f["Q"], "C"); s.nc(*f["QN"])
    s.wire(f["R"], P(42, 27)); s.label("~{CLR}", *P(42, 27), side="right")
    s.text("Serial adder: one full adder (G1-G5) plus a flip-flop that keeps the carry C for the next clock.\\n"
           "Feed A and B least significant bit first; S is valid before each rising edge of CLK.", *P(10, 32))


U = 2.54
FIGS = [(rel, w * U, h * U, title, fn) for rel, w, h, title, fn in [
    ("patterns/01_buffers_inverters/buffer_three_state.kicad_sch", 46, 30, "3-state buffers on a bus", buffer_three_state),
    ("patterns/02_nand_and_gates/and_from_nand.kicad_sch", 44, 24, "AND from NAND", and_from_nand),
    ("patterns/02_nand_and_gates/and_or_invert.kicad_sch", 46, 28, "AND-OR-INVERT", and_or_invert),
    ("patterns/03_nor_or_gates/or_from_nand.kicad_sch", 44, 25, "OR from NAND (De Morgan)", or_from_nand),
    ("patterns/03_nor_or_gates/nor_with_strobe.kicad_sch", 48, 36, "NOR with strobe", nor_with_strobe),
    ("patterns/04_xor_xnor_gates/xor_from_nand.kicad_sch", 54, 31, "XOR from four NAND gates", xor_from_nand),
    ("patterns/06_encoders_decoders/decoder_2to4.kicad_sch", 54, 47, "2-to-4 line decoder", decoder_2to4),
    ("patterns/07_data_selectors_mux_demux/mux_2to1.kicad_sch", 54, 33, "2-to-1 multiplexer", mux_2to1),
    ("patterns/08_counters/ripple_counter.kicad_sch", 70, 32, "Ripple counter", ripple_counter),
    ("patterns/08_counters/synchronous_counter.kicad_sch", 58, 50, "Synchronous counter", synchronous_counter),
    ("patterns/09_registers/shift_register.kicad_sch", 70, 28, "Shift register", shift_register),
    ("patterns/09_registers/shift_load_bit.kicad_sch", 62, 34, "Parallel-load shift register stage", shift_load_bit),
    ("patterns/09_registers/shift_storage_register.kicad_sch", 62, 43, "Shift register with storage register", shift_storage_register),
    ("patterns/10_arithmetic/half_adder.kicad_sch", 44, 29, "Half adder", half_adder),
    ("patterns/10_arithmetic/full_adder.kicad_sch", 62, 35, "Full adder", full_adder),
    ("patterns/11_error_detection_correction/parity_tree.kicad_sch", 54, 32, "Parity tree", parity_tree),
    ("patterns/12_memory_storage/ram_cell_array.kicad_sch", 64, 36, "RAM cell array (2 x 1)", ram_cell_array),
    ("patterns/18_carry_generators/carry_lookahead.kicad_sch", 50, 38, "Carry look-ahead", carry_lookahead),
    ("patterns/06_encoders_decoders/decoder_tree.kicad_sch", 56, 38, "Decoder tree (3-to-8 from 2-to-4)", decoder_tree),
    ("patterns/06_encoders_decoders/priority_encoder.kicad_sch", 46, 36, "Priority encoder (4-to-2)", priority_encoder),
    ("patterns/09_registers/parallel_register.kicad_sch", 44, 45, "Parallel register", parallel_register),
    ("patterns/10_arithmetic/serial_adder.kicad_sch", 56, 36, "Serial adder", serial_adder),
]]


# ------------------------------------------------------------------ specs
def comb(inputs, outputs):
    """Exhaustive truth-table check. outputs: {net: fn(env) -> 0/1}."""
    def run(sim):
        for bits in itertools.product((0, 1), repeat=len(inputs)):
            env = dict(zip(inputs, bits)); sim.apply(env)
            for o, fn in outputs.items():
                assert sim.get(o) == fn(env), (env, o, sim.get(o), fn(env))
        return 2 ** len(inputs)
    return run


def _bus(sim):
    n = 0
    for a1, a2, e1, e2 in itertools.product((0, 1), repeat=4):
        if e1 and e2 and a1 != a2: continue          # bus conflict: not a legal operating condition
        sim.apply({"A1": a1, "A2": a2, "EN1": e1, "EN2": e2})
        assert sim.get("BUS") == (a1 if e1 else a2 if e2 else None), (a1, a2, e1, e2, sim.get("BUS")); n += 1
    return n


def _q4(sim):
    return sum(sim.get("Q" + c) << i for i, c in enumerate(ABCD))


def _ripple(sim):
    sim.apply({"CLK": 1, "~{CLR}": 0}); sim.apply({"~{CLR}": 1}); assert _q4(sim) == 0
    for n in range(1, 20):
        sim.apply({"CLK": 0}); assert _q4(sim) == n % 16, (n, _q4(sim)); sim.apply({"CLK": 1})
    return 19


def _sync(sim):
    sim.apply({"CLK": 0}); assert _q4(sim) == 0
    for n in range(1, 20):
        sim.apply({"CLK": 1}); assert _q4(sim) == n % 16, (n, _q4(sim)); sim.apply({"CLK": 0})
    return 19


def _shift(sim):
    reg = [0, 0, 0, 0]; sim.apply({"CLK": 0, "SER": 0})
    for b in (1, 0, 1, 1, 0, 0, 1):
        sim.apply({"SER": b}); sim.apply({"CLK": 1}); reg = [b] + reg[:3]
        assert [sim.get("Q" + c) for c in ABCD] == reg, reg
        sim.apply({"CLK": 0})
    return 7


def _load(sim):
    for load, qp, p in itertools.product((0, 1), repeat=3):
        sim.apply({"CLK": 0, "LOAD": load, "QPREV": qp, "P": p}); sim.apply({"CLK": 1})
        assert sim.get("Q") == (p if load else qp), (load, qp, p)
    return 8


def _storage(sim):
    q = lambda: (sim.get("QA"), sim.get("QB"))
    sim.apply({"SRCLK": 0, "RCLK": 0, "~{SRCLR}": 0, "~{OE}": 0, "SER": 0}); sim.apply({"~{SRCLR}": 1})
    for b in (1, 0):
        sim.apply({"SER": b}); sim.apply({"SRCLK": 1}); sim.apply({"SRCLK": 0})
    assert sim.get("SER_OUT") == 1 and q() == (0, 0), (sim.get("SER_OUT"), q())   # shifted, not yet stored
    sim.apply({"RCLK": 1}); sim.apply({"RCLK": 0}); assert q() == (0, 1), q()
    sim.apply({"~{OE}": 1}); assert q() == (None, None), q()
    sim.apply({"~{SRCLR}": 0}); sim.apply({"~{SRCLR}": 1, "~{OE}": 0})
    assert sim.get("SER_OUT") == 0 and q() == (0, 1), q()                           # clear does not touch storage
    return 5


def _ram(sim):
    def write(a, d):
        sim.apply({"A": a, "D": d}); sim.apply({"WE": 1}); sim.apply({"WE": 0})
    def read(a):
        sim.apply({"A": a}); return sim.get("Q")
    sim.apply({"A": 0, "WE": 0, "D": 0})
    write(0, 1); write(1, 0); assert (read(0), read(1)) == (1, 0)
    write(1, 1); assert (read(0), read(1)) == (1, 1)
    write(0, 0); assert (read(0), read(1)) == (0, 1)
    return 6


def _preg(sim):
    q = lambda: sum(sim.get("Q%d" % i) << i for i in range(4))
    d = lambda v: {"D%d" % i: (v >> i) & 1 for i in range(4)}
    sim.apply({"CLK": 0, "~{CLR}": 0, **d(0)}); assert q() == 0; sim.apply({"~{CLR}": 1})
    for v in (0b1010, 0b0111, 0b0001):
        sim.apply(d(v)); sim.apply({"CLK": 1}); assert q() == v, (v, q())
        sim.apply({"CLK": 0, **d(v ^ 0b1111)}); assert q() == v, (v, q())       # no clock edge, no change
    sim.apply({"~{CLR}": 0}); assert q() == 0
    return 7


def _serial(sim):
    n = 0
    for a, b in ((11, 6), (15, 15), (0, 9)):
        sim.apply({"CLK": 0, "~{CLR}": 0, "A": 0, "B": 0}); sim.apply({"~{CLR}": 1})
        total = 0
        for i in range(5):
            sim.apply({"A": (a >> i) & 1, "B": (b >> i) & 1}); total |= sim.get("S") << i
            sim.apply({"CLK": 1}); sim.apply({"CLK": 0})
        assert total == a + b, (a, b, total); n += 1
    return n


SPECS = {
    "patterns/01_buffers_inverters/buffer_three_state.kicad_sch": _bus,
    "patterns/02_nand_and_gates/and_from_nand.kicad_sch": comb("AB", {"Y": lambda e: e["A"] & e["B"]}),
    "patterns/02_nand_and_gates/and_or_invert.kicad_sch": comb("ABCD", {"Y": lambda e: 1 - (e["A"] & e["B"] | e["C"] & e["D"])}),
    "patterns/03_nor_or_gates/or_from_nand.kicad_sch": comb("AB", {"Y": lambda e: e["A"] | e["B"]}),
    "patterns/03_nor_or_gates/nor_with_strobe.kicad_sch": comb("ABCDG", {"Y": lambda e: 1 - (e["G"] & (e["A"] | e["B"] | e["C"] | e["D"]))}),
    "patterns/04_xor_xnor_gates/xor_from_nand.kicad_sch": comb("AB", {"Y": lambda e: e["A"] ^ e["B"]}),
    "patterns/06_encoders_decoders/decoder_2to4.kicad_sch": comb(["A", "B", "~{G}"], {
        "~{Y%d}" % i: (lambda e, i=i: 0 if (e["~{G}"] == 0 and e["A"] + 2 * e["B"] == i) else 1) for i in range(4)}),
    "patterns/07_data_selectors_mux_demux/mux_2to1.kicad_sch": comb("ABS", {"Y": lambda e: e["B"] if e["S"] else e["A"]}),
    "patterns/08_counters/ripple_counter.kicad_sch": _ripple,
    "patterns/08_counters/synchronous_counter.kicad_sch": _sync,
    "patterns/09_registers/shift_register.kicad_sch": _shift,
    "patterns/09_registers/shift_load_bit.kicad_sch": _load,
    "patterns/09_registers/shift_storage_register.kicad_sch": _storage,
    "patterns/10_arithmetic/half_adder.kicad_sch": comb("AB", {"S": lambda e: e["A"] ^ e["B"], "C": lambda e: e["A"] & e["B"]}),
    "patterns/10_arithmetic/full_adder.kicad_sch": comb(["A", "B", "CIN"], {
        "S": lambda e: (e["A"] + e["B"] + e["CIN"]) % 2, "COUT": lambda e: (e["A"] + e["B"] + e["CIN"]) // 2}),
    "patterns/11_error_detection_correction/parity_tree.kicad_sch": comb("ABCD", {
        "ODD": lambda e: sum(e.values()) % 2, "EVEN": lambda e: 1 - sum(e.values()) % 2}),
    "patterns/12_memory_storage/ram_cell_array.kicad_sch": _ram,
    "patterns/18_carry_generators/carry_lookahead.kicad_sch": comb(["G0", "P0", "G1", "P1", "C0"], {
        "C1": lambda e: e["G0"] | e["P0"] & e["C0"],
        "C2": lambda e: e["G1"] | e["P1"] & e["G0"] | e["P1"] & e["P0"] & e["C0"]}),
    "patterns/06_encoders_decoders/decoder_tree.kicad_sch": comb(["A0", "A1", "A2", "~{G}"], {
        "~{Y%d}" % i: (lambda e, i=i: 0 if (e["~{G}"] == 0 and e["A0"] + 2 * e["A1"] + 4 * e["A2"] == i) else 1) for i in range(8)}),
    "patterns/06_encoders_decoders/priority_encoder.kicad_sch": comb(["I0", "I1", "I2", "I3"], {
        "Y1": lambda e: e["I3"] | e["I2"], "Y0": lambda e: e["I3"] | (e["I1"] & (1 - e["I2"])),
        "V": lambda e: e["I0"] | e["I1"] | e["I2"] | e["I3"]}),
    "patterns/09_registers/parallel_register.kicad_sch": _preg,
    "patterns/10_arithmetic/serial_adder.kicad_sch": _serial,
}
