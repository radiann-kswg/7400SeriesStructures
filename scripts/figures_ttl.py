"""Transistor-level figures for families/ (bipolar TTL and CMOS; absolute mm coordinates).

Each function draws one figure on a gen_sch.Sch. NETS gives the intended connectivity as groups
of "ref.pin" that must share a net; scripts/verify_logic.py compares it with KiCAD's netlist.
Sources for the circuits are listed in the README of each family directory.
"""
SQ = "structures:Q_NPN_Schottky"
SD = "Device:D_Schottky"


def _R(s, ref, val, x, y):
    return s.sym("Device:R", ref, val, x, y, ref_at=(x + 1.9, y - 1.3), val_at=(x + 1.9, y + 1.3))


def _Q(s, lib, ref, x, y, **kw):
    return s.sym(lib, ref, "", x, y, ref_at=(x + 5.08, y - 1.9), **kw)


def _rails(s, vcc_y, gnd_y, x_end):
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 25.4, vcc_y)
    gnd = s.sym("power:GND", "#PWR02", "GND", 25.4, gnd_y)
    s.wire(vcc["1"], (x_end, vcc_y)); s.wire(gnd["1"], (x_end, gnd_y))


def ls_nand(s):
    s.autoj = True
    w = s.wire
    VCC, GND = 27.94, 106.68
    # diode inputs with clamp diodes
    d1 = s.sym(SD, "D1", "", 43.18, 50.8, ref_at=(41.91, 48.26))
    d2 = s.sym(SD, "D2", "", 43.18, 58.42, ref_at=(41.91, 55.88))
    s.label("A", 25.4, 50.8); w((25.4, 50.8), (27.94, 50.8)); w((27.94, 50.8), d1["K"])
    s.label("B", 30.48, 58.42); w((30.48, 58.42), (33.02, 58.42)); w((33.02, 58.42), d2["K"])
    for x, y, ref in ((27.94, 50.8, "D3"), (33.02, 58.42, "D4")):
        d = s.sym(SD, ref, "", x, 86.36, rot=270, ref_at=((x - 5.6) if ref == "D3" else (x + 1.9), 85.09))
        w((x, y), d["K"]); w(d["A"], (x, GND))
    # input node, pull-up R1, phase splitter Q1
    w(d1["A"], (50.8, 50.8)); w(d2["A"], (50.8, 58.42), (50.8, 50.8))
    r1 = _R(s, "R1", "20k", 50.8, 38.1); w(r1["1"], (50.8, VCC)); w(r1["2"], (50.8, 50.8))
    q1 = _Q(s, SQ, "Q1", 63.5, 50.8)
    w((50.8, 50.8), (55.88, 50.8)); w((55.88, 50.8), q1["B"])
    r4 = _R(s, "R4", "12k", 55.88, 60.96); w((55.88, 50.8), r4["1"]); w(r4["2"], (55.88, 68.58), (66.04, 68.58))
    w(q1["E"], (66.04, 68.58)); w((66.04, 68.58), (66.04, 78.74))
    r2 = _R(s, "R2", "8k", 66.04, 35.56); w(r2["1"], (66.04, VCC)); w(r2["2"], (66.04, 43.18)); w((66.04, 43.18), q1["C"])
    # Darlington pull-up Q2/Q3
    q2 = _Q(s, SQ, "Q2", 81.28, 43.18)
    w((66.04, 43.18), (73.66, 43.18)); w((73.66, 43.18), q2["B"])
    w((73.66, 43.18), (73.66, 53.34)); w((73.66, 53.34), (73.66, 68.58))
    q3 = _Q(s, "structures:Q_NPN", "Q3", 109.22, 48.26)
    w(q2["E"], (93.98, 48.26)); w((93.98, 48.26), q3["B"])
    r3 = _R(s, "R3", "120", 111.76, 33.02)
    w(r3["1"], (111.76, VCC)); w(r3["2"], (111.76, 38.1)); w((111.76, 38.1), q3["C"]); w(q2["C"], (111.76, 38.1))
    d5 = s.sym(SD, "D5", "", 83.82, 53.34, ref_at=(82.55, 50.9))
    w((73.66, 53.34), d5["K"]); w(d5["A"], (93.98, 53.34)); w((93.98, 48.26), (93.98, 53.34))
    r5 = _R(s, "R5", "4k", 93.98, 60.96); w((93.98, 53.34), r5["1"]); w(r5["2"], (93.98, 68.58))
    d6 = s.sym(SD, "D6", "", 83.82, 68.58, ref_at=(82.55, 66.1))
    w((73.66, 68.58), d6["K"]); w(d6["A"], (93.98, 68.58)); w((93.98, 68.58), (111.76, 68.58))
    # output node and pull-down Q4 with its base discharge network (Q5)
    w(q3["E"], (111.76, 60.96)); w((111.76, 60.96), (111.76, 68.58))
    q4 = _Q(s, SQ, "Q4", 109.22, 78.74); w((111.76, 68.58), q4["C"]); w(q4["E"], (111.76, GND))
    w((111.76, 60.96), (121.92, 60.96)); s.label("Y", 121.92, 60.96, side="right")
    w((66.04, 78.74), (78.74, 78.74)); w((78.74, 78.74), (91.44, 78.74)); w((91.44, 78.74), q4["B"])
    r6 = _R(s, "R6", "1.5k", 78.74, 86.36); w((78.74, 78.74), r6["1"])
    r7 = _R(s, "R7", "3k", 91.44, 86.36); w((91.44, 78.74), r7["1"])
    q5 = _Q(s, SQ, "Q5", 88.9, 99.06)
    w(r7["2"], q5["C"]); w(r6["2"], (78.74, 99.06), q5["B"]); w(q5["E"], (91.44, GND))
    _rails(s, VCC, GND, 111.76)
    s.text("74LS 2-input NAND, one gate of 74LS00. Values are nominal.\\n"
           "Diode inputs D1/D2, phase splitter Q1, Darlington pull-up Q2/Q3,\\n"
           "pull-down Q4 with base discharge network Q5.", 25.4, 119.38)


def s_nand(s):
    s.autoj = True
    w = s.wire
    VCC, GND = 27.94, 104.14
    q1 = s.sym("structures:Q_NPN_2E_Schottky", "Q1", "", 55.88, 50.8, rot=270, ref_at=(49.53, 44.45))
    upper, lower = q1["E2"], q1["E1"]
    s.label("A", 25.4, upper[1]); w((25.4, upper[1]), (27.94, upper[1])); w((27.94, upper[1]), upper)
    s.label("B", 30.48, lower[1]); w((30.48, lower[1]), (33.02, lower[1])); w((33.02, lower[1]), lower)
    for x, y, ref in ((27.94, upper[1], "D1"), (33.02, lower[1], "D2")):
        d = s.sym(SD, ref, "", x, 71.12, rot=270, ref_at=((x - 5.6) if ref == "D1" else (x + 1.9), 69.85))
        w((x, y), d["K"]); w(d["A"], (x, GND))
    r1 = _R(s, "R1", "2.8k", 55.88, 38.1); w(r1["1"], (55.88, VCC)); w(r1["2"], q1["B"])
    q2 = _Q(s, SQ, "Q2", 73.66, 58.42); w(q1["C"], (60.96, 58.42), q2["B"])
    r2 = _R(s, "R2", "900", 76.2, 38.1); w(r2["1"], (76.2, VCC)); w(r2["2"], (76.2, 48.26)); w((76.2, 48.26), q2["C"])
    q3 = _Q(s, SQ, "Q3", 88.9, 48.26); w((76.2, 48.26), q3["B"])
    q4 = _Q(s, "structures:Q_NPN", "Q4", 104.14, 53.34); w(q3["E"], (96.52, 53.34)); w((96.52, 53.34), q4["B"])
    r4 = _R(s, "R4", "3.5k", 96.52, 60.96); w((96.52, 53.34), r4["1"])
    g2 = s.sym("power:GND", "#PWR03", "GND", 96.52, 66.04); w(r4["2"], g2["1"])
    r3 = _R(s, "R3", "50", 106.68, 35.56)
    w(r3["1"], (106.68, VCC)); w(r3["2"], (106.68, 43.18)); w((106.68, 43.18), q4["C"]); w(q3["C"], (106.68, 43.18))
    q5 = _Q(s, SQ, "Q5", 104.14, 78.74)
    w(q4["E"], (106.68, 66.04)); w((106.68, 66.04), q5["C"]); w(q5["E"], (106.68, GND))
    w((106.68, 66.04), (116.84, 66.04)); s.label("Y", 116.84, 66.04, side="right")
    w(q2["E"], (76.2, 78.74)); w((76.2, 78.74), (81.28, 78.74)); w((81.28, 78.74), (93.98, 78.74)); w((93.98, 78.74), q5["B"])
    r5 = _R(s, "R5", "500", 81.28, 86.36); w((81.28, 78.74), r5["1"])
    r6 = _R(s, "R6", "250", 93.98, 86.36); w((93.98, 78.74), r6["1"])
    q6 = _Q(s, SQ, "Q6", 91.44, 96.52)
    w(r6["2"], q6["C"]); w(r5["2"], (81.28, 96.52), q6["B"]); w(q6["E"], (93.98, GND))
    _rails(s, VCC, GND, 106.68)
    s.text("74S 2-input NAND, one gate of 74S00. Values are nominal.\\n"
           "Standard-TTL skeleton with Schottky-clamped transistors,\\n"
           "Darlington pull-up Q3/Q4, discharge network Q6 on pull-down Q5.", 25.4, 116.84)


def ls_input_pnp(s):
    s.autoj = True
    w = s.wire
    q1 = s.sym("structures:Q_PNP", "Q1", "", 45.72, 50.8, mirror="x", ref_at=(50.8, 49.53))
    s.label("IN", 25.4, 50.8); w((25.4, 50.8), (33.02, 50.8)); w((33.02, 50.8), q1["B"])
    r1 = _R(s, "R1", "9k", 48.26, 35.56)
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 48.26, 27.94); w(vcc["1"], r1["1"])
    w(r1["2"], (48.26, 43.18)); w((48.26, 43.18), q1["E"])
    w((48.26, 43.18), (63.5, 43.18)); s.label("to logic", 63.5, 43.18, side="right")
    d1 = s.sym(SD, "D1", "", 33.02, 60.96, rot=270, ref_at=(34.92, 59.69)); w((33.02, 50.8), d1["K"])
    gnd = s.sym("power:GND", "#PWR02", "GND", 48.26, 68.58)
    w(q1["C"], gnd["1"]); w(d1["A"], (33.02, 68.58), gnd["1"])
    s.text("PNP input (74LS240 family, simplified).\\n"
           "The input only has to sink the base current of Q1, so the\\n"
           "low-level input current is far smaller than with a diode input.", 25.4, 83.82)


def std_schmitt(s):
    # one gate of SN7414 (TI Standard TTL Logic Data Book 1988, p.2-78)
    s.autoj = True
    w = s.wire
    VCC, GND = 27.94, 101.6
    s.label("A", 25.4, 66.04); w((25.4, 66.04), (30.48, 66.04))
    d1 = s.sym("Device:D", "D1", "", 38.1, 66.04, ref_at=(36.83, 63.5)); w((30.48, 66.04), d1["K"])
    d2 = s.sym("Device:D", "D2", "", 30.48, 86.36, rot=270, ref_at=(32.39, 85.09))
    w((30.48, 66.04), d2["K"]); w(d2["A"], (30.48, GND))
    # input node, emitter-coupled pair Q1/Q2 with common emitter resistor R3
    r1 = _R(s, "R1", "6k", 45.72, 40.64); w(r1["1"], (45.72, VCC)); w(r1["2"], (45.72, 66.04))
    w(d1["A"], (45.72, 66.04))
    q1 = _Q(s, "structures:Q_NPN", "Q1", 53.34, 66.04); w((45.72, 66.04), q1["B"])
    r2 = _R(s, "R2", "", 55.88, 45.72); w(r2["1"], (55.88, VCC)); w(r2["2"], (55.88, 55.88)); w((55.88, 55.88), q1["C"])
    q2 = _Q(s, "structures:Q_NPN", "Q2", 66.04, 55.88); w((55.88, 55.88), q2["B"])
    w(q1["E"], (55.88, 76.2)); w((55.88, 76.2), (68.58, 76.2)); w(q2["E"], (68.58, 76.2))
    r3 = _R(s, "R3", "", 68.58, 83.82); w((68.58, 76.2), r3["1"]); w(r3["2"], (68.58, GND))
    r4 = _R(s, "R4", "", 68.58, 38.1); w(r4["1"], (68.58, VCC)); w(r4["2"], (68.58, 45.72)); w((68.58, 45.72), q2["C"])
    # level-shift diode D3, phase splitter Q3
    d3 = s.sym("Device:D", "D3", "", 76.2, 45.72, mirror="y", ref_at=(74.93, 43.18))
    w((68.58, 45.72), d3["A"]); w(d3["K"], (83.82, 45.72))
    r5 = _R(s, "R5", "", 83.82, 83.82)
    w((83.82, 45.72), (83.82, 55.88)); w((83.82, 55.88), r5["1"]); w(r5["2"], (83.82, GND))
    q3 = _Q(s, "structures:Q_NPN", "Q3", 93.98, 55.88); w((83.82, 55.88), q3["B"])
    r6 = _R(s, "R6", "", 96.52, 38.1); w(r6["1"], (96.52, VCC)); w(r6["2"], (96.52, 45.72)); w((96.52, 45.72), q3["C"])
    # totem-pole output Q4 / D4 / Q5
    q4 = _Q(s, "structures:Q_NPN", "Q4", 109.22, 45.72); w((96.52, 45.72), q4["B"])
    r7 = _R(s, "R7", "100", 111.76, 33.02); w(r7["1"], (111.76, VCC)); w(r7["2"], q4["C"])
    d4 = s.sym("Device:D", "D4", "", 111.76, 58.42, rot=90, ref_at=(113.67, 57.15)); w(q4["E"], d4["A"])
    q5 = _Q(s, "structures:Q_NPN", "Q5", 109.22, 71.12)
    w(d4["K"], q5["C"]); w(q5["C"], (121.92, 66.04)); s.label("Y", 121.92, 66.04, side="right")
    w(q3["E"], (96.52, 71.12)); w((96.52, 71.12), q5["B"])
    r8 = _R(s, "R8", "", 96.52, 83.82); w((96.52, 71.12), r8["1"]); w(r8["2"], (96.52, GND))
    w(q5["E"], (111.76, GND))
    _rails(s, VCC, GND, 111.76)
    s.text("Standard TTL Schmitt-trigger inverter, one gate of 7414.\\n"
           "Q1/Q2: emitter-coupled pair sharing R3 (feedback -> hysteresis).\\n"
           "D3 level shift, Q3 phase splitter, Q4/D4/Q5 totem-pole output.\\n"
           "Only R1 and R7 carry values in the source schematic.", 25.4, 116.84)


def ls_schmitt(s):
    # one gate of SN74LS14 (TI Standard TTL Logic Data Book 1988, p.2-78)
    s.autoj = True
    w = s.wire
    VCC, GND = 27.94, 111.76
    s.label("A", 25.4, 66.04); w((25.4, 66.04), (30.48, 66.04))
    d1 = s.sym(SD, "D1", "", 38.1, 66.04, ref_at=(36.83, 63.5)); w((30.48, 66.04), d1["K"])
    d2 = s.sym(SD, "D2", "", 30.48, 86.36, rot=270, ref_at=(32.39, 85.09))
    w((30.48, 66.04), d2["K"]); w(d2["A"], (30.48, GND))
    # input node, emitter-coupled pair Q1/Q2 with common emitter resistor R3
    r1 = _R(s, "R1", "20k", 45.72, 40.64); w(r1["1"], (45.72, VCC)); w(r1["2"], (45.72, 66.04))
    w(d1["A"], (45.72, 66.04))
    q1 = _Q(s, SQ, "Q1", 53.34, 66.04); w((45.72, 66.04), q1["B"])
    r2 = _R(s, "R2", "", 55.88, 45.72); w(r2["1"], (55.88, VCC)); w(r2["2"], (55.88, 55.88)); w((55.88, 55.88), q1["C"])
    q2 = _Q(s, SQ, "Q2", 66.04, 55.88); w((55.88, 55.88), q2["B"])
    w(q1["E"], (55.88, 76.2)); w((55.88, 76.2), (68.58, 76.2)); w(q2["E"], (68.58, 76.2))
    r3 = _R(s, "R3", "", 68.58, 83.82); w((68.58, 76.2), r3["1"]); w(r3["2"], (68.58, GND))
    r4 = _R(s, "R4", "", 68.58, 38.1); w(r4["1"], (68.58, VCC)); w(r4["2"], (68.58, 45.72)); w((68.58, 45.72), q2["C"])
    # Darlington emitter follower Q3/Q4 (level shift)
    q3 = _Q(s, SQ, "Q3", 78.74, 45.72); w((68.58, 45.72), q3["B"])
    q4 = _Q(s, SQ, "Q4", 91.44, 55.88)
    r5 = _R(s, "R5", "", 93.98, 36.83); w(r5["1"], (93.98, VCC)); w(q3["C"], r5["2"]); w(r5["2"], q4["C"])
    w(q3["E"], (81.28, 55.88)); w((81.28, 55.88), q4["B"])
    r6 = _R(s, "R6", "", 81.28, 63.5); w((81.28, 55.88), r6["1"]); w(r6["2"], (81.28, 71.12))
    w((81.28, 71.12), (88.9, 71.12)); w((88.9, 71.12), (93.98, 71.12)); w(q4["E"], (93.98, 71.12))
    r7 = _R(s, "R7", "", 88.9, 83.82); w((88.9, 71.12), r7["1"]); w(r7["2"], (88.9, GND))
    # phase splitter Q5
    q5 = _Q(s, SQ, "Q5", 104.14, 71.12); w((93.98, 71.12), q5["B"])
    r8 = _R(s, "R8", "", 106.68, 38.1); w(r8["1"], (106.68, VCC))
    w(r8["2"], (106.68, 45.72)); w((106.68, 45.72), (106.68, 55.88)); w((106.68, 55.88), (106.68, 63.5)); w((106.68, 63.5), q5["C"])
    # Darlington pull-up Q6/Q9, speed-up diodes D3/D4, R9 to the output
    q6 = _Q(s, SQ, "Q6", 116.84, 45.72); w((106.68, 45.72), q6["B"])
    q9 = _Q(s, "structures:Q_NPN", "Q9", 129.54, 55.88)
    w(q6["E"], (119.38, 55.88)); w((119.38, 55.88), q9["B"])
    r10 = _R(s, "R10", "", 132.08, 36.83); w(r10["1"], (132.08, VCC)); w(q6["C"], r10["2"]); w(r10["2"], q9["C"])
    d3 = s.sym(SD, "D3", "", 113.03, 55.88, ref_at=(111.76, 53.34)); w((106.68, 55.88), d3["K"]); w(d3["A"], (119.38, 55.88))
    r9 = _R(s, "R9", "", 119.38, 59.69)
    d4 = s.sym(SD, "D4", "", 113.03, 63.5, ref_at=(111.76, 60.96)); w((106.68, 63.5), d4["K"]); w(d4["A"], r9["2"])
    # output node, pull-down Q8 with squaring network Q7 / R11 / R12
    q8 = _Q(s, SQ, "Q8", 129.54, 76.2)
    w(r9["2"], (132.08, 63.5)); w(q9["E"], (132.08, 63.5)); w((132.08, 63.5), q8["C"])
    w((132.08, 63.5), (142.24, 63.5)); s.label("Y", 142.24, 63.5, side="right")
    w(q8["E"], (132.08, GND))
    w(q5["E"], (111.76, 76.2)); w((111.76, 76.2), (121.92, 76.2)); w((121.92, 76.2), q8["B"])
    r11 = _R(s, "R11", "", 111.76, 83.82); w((111.76, 76.2), r11["1"])
    r12 = _R(s, "R12", "", 121.92, 83.82); w((121.92, 76.2), r12["1"])
    q7 = _Q(s, SQ, "Q7", 119.38, 96.52)
    w(r12["2"], q7["C"]); w(r11["2"], (111.76, 96.52)); w((111.76, 96.52), q7["B"]); w(q7["E"], (121.92, GND))
    _rails(s, VCC, GND, 132.08)
    s.text("74LS Schmitt-trigger inverter, one gate of 74LS14.\\n"
           "D1 diode input, Q1/Q2 emitter-coupled pair sharing R3 (hysteresis).\\n"
           "Q3/Q4 Darlington level shift, Q5 phase splitter, Q6/Q9 pull-up,\\n"
           "Q8 pull-down with squaring network Q7. Q9 is not Schottky-clamped.\\n"
           "Only R1 carries a value in the source schematic.", 25.4, 129.54)


def _inv(s, k, x, y, vcc, gnd, pval="", nval=""):
    """CMOS inverter stage k: gates joined at (x - 7.62, y), output at (x + 2.54, y)."""
    w = lambda *pts: s.wire(*[(round(a, 2), round(b, 2)) for a, b in pts])
    kw = dict(val_at=(x + 5.08, y - 6.35 + 1.27)) if pval else {}
    p = s.sym("Device:Q_PMOS", "P%d" % k, pval, x, y - 7.62, mirror="x", ref_at=(x + 5.08, y - 9.53), **kw)
    kw = dict(val_at=(x + 5.08, y + 8.89)) if nval else {}
    n = s.sym("Device:Q_NMOS", "N%d" % k, nval, x, y + 7.62, ref_at=(x + 5.08, y + 6.35), **kw)
    xi = round(x - 7.62, 2)
    w((xi, y), (xi, y - 7.62)); w((xi, y - 7.62), p["G"]); w((xi, y), (xi, y + 7.62)); w((xi, y + 7.62), n["G"])
    w(p["D"], (x + 2.54, y)); w((x + 2.54, y), n["D"])
    w(p["S"], (x + 2.54, vcc)); w(n["S"], (x + 2.54, gnd))
    return (xi, y), (round(x + 2.54, 2), y)


def _cmos_in(s, y, vcc, gnd):
    """Input A -> series resistor Rs -> clamp diodes Du / Dd; returns the protected node (45.72, y)."""
    w = s.wire
    s.label("A", 25.4, y)
    rs = s.sym("Device:R", "Rs", "", 35.56, y, rot=90, ref_at=(34.29, y - 3.81))
    w((25.4, y), rs["1"]); w(rs["2"], (45.72, y))
    du = s.sym("Device:D", "Du", "", 45.72, y - 10.16, rot=270, ref_at=(47.63, y - 11.43))
    dd = s.sym("Device:D", "Dd", "", 45.72, y + 10.16, rot=270, ref_at=(47.63, y + 8.89))
    w(du["K"], (45.72, vcc)); w(du["A"], (45.72, y)); w((45.72, y), dd["K"]); w(dd["A"], (45.72, gnd))
    return (45.72, y)


def _cmos_out(s, node, xd, vcc, gnd):
    """Output node -> parasitic drain diodes Dp / Dn at column xd -> label Y."""
    w = lambda *pts: s.wire(*[(round(a, 2), round(b, 2)) for a, b in pts])
    y = node[1]
    dp = s.sym("Device:D", "Dp", "", xd, y - 10.16, rot=270, ref_at=(xd + 1.91, y - 11.43))
    dn = s.sym("Device:D", "Dn", "", xd, y + 10.16, rot=270, ref_at=(xd + 1.91, y + 8.89))
    w(node, (xd, y)); w(dp["K"], (xd, vcc)); w(dp["A"], (xd, y)); w((xd, y), dn["K"]); w(dn["A"], (xd, gnd))
    w((xd, y), (xd + 10.16, y)); s.label("Y", round(xd + 10.16, 2), y, side="right")


def hcu_inverter(s):
    # one gate of TC74HCU04 (Toshiba TC74HC Series data book 1986, p.29 "circuit schematic")
    s.autoj = True
    VCC, GND, Y = 33.02, 78.74, 55.88
    x_in = _cmos_in(s, Y, VCC, GND)
    i, o = _inv(s, 1, 60.96, Y, VCC, GND)
    s.wire(x_in, i)
    _cmos_out(s, o, 76.2, VCC, GND)
    _rails(s, VCC, GND, 76.2)
    s.text("74HCU04, one gate: a single CMOS inverter P1/N1 (unbuffered).\\n"
           "Rs/Du/Dd: input protection. Dp/Dn: drain junctions of P1/N1.\\n"
           "Low gain without re-squaring stages: usable as a linear amp.", 25.4, 93.98)


def hc_buffered_inverter(s):
    # one gate of TC74HC04 (Toshiba TC74HC Series data book 1986, p.24: three-inverter
    # logic diagram + input/output equivalent circuit)
    s.autoj = True
    VCC, GND, Y = 33.02, 78.74, 55.88
    node = _cmos_in(s, Y, VCC, GND)
    for k, x in ((1, 60.96), (2, 81.28), (3, 101.6)):
        i, o = _inv(s, k, x, Y, VCC, GND)
        s.wire(node, i)
        node = o
    _cmos_out(s, node, 116.84, VCC, GND)
    _rails(s, VCC, GND, 116.84)
    s.text("74HC04, one gate: three CMOS inverters in series (buffered).\\n"
           "Stage 1 sees the input pin, stage 3 drives the output pin.\\n"
           "Rs/Du/Dd: input protection. Dp/Dn: drain junctions of P3/N3.", 25.4, 93.98)


def hct_input_stage(s):
    # first inverter of an HC vs an HCT input; relative widths after TI SCLA011 (1996) pp.6-7
    s.autoj = True
    VCC, GND, Y = 33.02, 78.74, 55.88
    for k, x, name, pv, nv in ((1, 50.8, "HC", "Wp=2", "Wn=1"), (2, 99.06, "HCT", "Wp=1", "Wn=7")):
        i, o = _inv(s, k, x, Y, VCC, GND, pv, nv)
        xl, xr = round(i[0] - 7.62, 2), round(o[0] + 7.62, 2)
        s.wire((xl, Y), i); s.label("IN_" + name, xl, Y)
        s.wire(o, (xr, Y)); s.label("OUT_" + name, xr, Y, side="right")
    _rails(s, VCC, GND, 101.6)
    s.text("First input stage, HC (left) vs HCT (right).\\n"
           "Values: relative channel widths after TI SCLA011.\\n"
           "HC: p ~2x n -> threshold ~50% VCC.\\n"
           "HCT: n ~7x p -> threshold ~30% VCC (~1.5 V at 5 V).\\n"
           "TTL high (2.4 V) leaves P2 partly on -> extra supply current.", 25.4, 96.52)


def h_nand(s):
    # one gate of SN74H00 (TI The TTL Data Book, 2nd ed. 1981, p.6-3 "'H00 ... circuits")
    s.autoj = True
    w = s.wire
    VCC, GND = 27.94, 101.6
    q1 = s.sym("structures:Q_NPN_2E", "Q1", "", 55.88, 50.8, rot=270, ref_at=(49.53, 44.45))
    upper, lower = q1["E2"], q1["E1"]
    s.label("A", 25.4, upper[1]); w((25.4, upper[1]), (27.94, upper[1])); w((27.94, upper[1]), upper)
    s.label("B", 30.48, lower[1]); w((30.48, lower[1]), (33.02, lower[1])); w((33.02, lower[1]), lower)
    for x, y, ref in ((27.94, upper[1], "D1"), (33.02, lower[1], "D2")):
        d = s.sym("Device:D", ref, "", x, 71.12, rot=270, ref_at=((x - 5.6) if ref == "D1" else (x + 1.9), 69.85))
        w((x, y), d["K"]); w(d["A"], (x, GND))
    r1 = _R(s, "R1", "2.8k", 55.88, 38.1); w(r1["1"], (55.88, VCC)); w(r1["2"], q1["B"])
    q2 = _Q(s, "structures:Q_NPN", "Q2", 73.66, 58.42); w(q1["C"], (60.96, 58.42), q2["B"])
    r2 = _R(s, "R2", "760", 76.2, 38.1); w(r2["1"], (76.2, VCC)); w(r2["2"], (76.2, 48.26)); w((76.2, 48.26), q2["C"])
    q3 = _Q(s, "structures:Q_NPN", "Q3", 88.9, 48.26); w((76.2, 48.26), q3["B"])
    q4 = _Q(s, "structures:Q_NPN", "Q4", 104.14, 53.34); w(q3["E"], (96.52, 53.34)); w((96.52, 53.34), q4["B"])
    r4 = _R(s, "R4", "4k", 96.52, 60.96); w((96.52, 53.34), r4["1"]); w(r4["2"], (96.52, GND))
    r3 = _R(s, "R3", "58", 106.68, 35.56)
    w(r3["1"], (106.68, VCC)); w(r3["2"], (106.68, 43.18)); w((106.68, 43.18), q4["C"]); w(q3["C"], (106.68, 43.18))
    q5 = _Q(s, "structures:Q_NPN", "Q5", 104.14, 78.74)
    w(q4["E"], (106.68, 66.04)); w((106.68, 66.04), q5["C"]); w(q5["E"], (106.68, GND))
    w((106.68, 66.04), (116.84, 66.04)); s.label("Y", 116.84, 66.04, side="right")
    w(q2["E"], (76.2, 78.74)); w((76.2, 78.74), (81.28, 78.74)); w((81.28, 78.74), q5["B"])
    r5 = _R(s, "R5", "470", 81.28, 86.36); w((81.28, 78.74), r5["1"]); w(r5["2"], (81.28, GND))
    _rails(s, VCC, GND, 106.68)
    s.text("74H 2-input NAND, one gate of 74H00. Values are nominal.\\n"
           "Standard-TTL skeleton with smaller resistors, Darlington\\n"
           "pull-up Q3/Q4 (no level-shift diode), pull-down Q5.", 25.4, 116.84)


def als_nand(s):
    # one gate of DM74ALS00 (National Semiconductor AN-476 "Guide to ALS and AS", Figure 4)
    s.autoj = True
    w = lambda *pts: s.wire(*[(round(a, 2), round(b, 2)) for a, b in pts])
    VCC, GND = 27.94, 124.46
    gnd = [0]
    def G(x, y):
        gnd[0] += 1
        return s.sym("power:GND", "#PWR%02d" % (gnd[0] + 2), "GND", x, y)
    # PNP inputs with clamp transistors (base and emitter to GND)
    for name, y, q, d in (("A", 86.36, "Q1A", "D1A"), ("B", 106.68, "Q1B", "D1B")):
        s.label(name, 25.4, y); w((25.4, y), (33.02, y))
        qp = s.sym("structures:Q_PNP", q, "", 45.72, y, mirror="x", ref_at=(36.83, y - 3.81))
        w((33.02, y), qp["B"])
        dc = s.sym("structures:Q_NPN_Schottky", d, "", 30.48, y + 7.62, ref_at=(35.56, y + 8.89))
        w((33.02, y), dc["C"])
        w(dc["B"], (25.4, y + 12.7)); w((25.4, y + 12.7), dc["E"])
        if name == "A":
            w((33.02, y + 12.7), G(33.02, y + 15.24)["1"])
            w(qp["E"], (48.26, 76.2))
        else:
            w(dc["E"], (33.02, GND))
            w(qp["E"], (50.8, y - 5.08)); w((50.8, y - 5.08), (50.8, 76.2))
        w(qp["C"], G(48.26, y + 10.16)["1"])
    r1 = _R(s, "R1", "", 53.34, 40.64); w(r1["1"], (53.34, VCC)); w(r1["2"], (53.34, 76.2))
    w((48.26, 76.2), (50.8, 76.2)); w((50.8, 76.2), (53.34, 76.2))
    q2 = _Q(s, "structures:Q_NPN", "Q2", 63.5, 76.2); w((53.34, 76.2), q2["B"])
    r2 = _R(s, "R2", "", 66.04, 40.64); w(r2["1"], (66.04, VCC))
    w(r2["2"], (66.04, 63.5)); w((66.04, 63.5), q2["C"])
    # Q3 phase splitter, speed-up diodes D2A / D2B back to the inputs
    q3 = _Q(s, "structures:Q_NPN", "Q3", 73.66, 88.9)
    w(q2["E"], (66.04, 88.9)); w((66.04, 88.9), q3["B"]); w((66.04, 88.9), (66.04, 93.98)); w((66.04, 93.98), (66.04, 99.06))
    for name, y, ref in (("A", 93.98, "D2A"), ("B", 99.06, "D2B")):
        d = s.sym("Device:D_Schottky", ref, "", 60.96, y, ref_at=(59.69, y - 2.54))
        w(d["A"], (66.04, y)); w((54.61, y), d["K"]); s.label(name, 54.61, y)
    r3 = _R(s, "R3", "", 76.2, 40.64); w(r3["1"], (76.2, VCC))
    w(r3["2"], (76.2, 50.8)); w((76.2, 50.8), (76.2, 58.42)); w((76.2, 58.42), (76.2, 73.66)); w((76.2, 73.66), q3["C"])
    # Darlington pull-up Q6 / Q7 with R4 / R5
    q6 = _Q(s, "structures:Q_NPN", "Q6", 83.82, 50.8); w((76.2, 50.8), q6["B"])
    r4 = _R(s, "R4", "", 101.6, 36.83); w(r4["1"], (101.6, VCC))
    r5 = _R(s, "R5", "", 101.6, 44.45)
    w(q6["C"], (86.36, 40.64)); w((86.36, 40.64), r4["2"])
    q7 = _Q(s, "structures:Q_NPN", "Q7", 104.14, 55.88)
    w(r5["2"], (101.6, 50.8)); w((101.6, 50.8), q7["C"])
    w(q6["E"], (96.52, 55.88)); w((96.52, 55.88), q7["B"])
    w((96.52, 55.88), (96.52, 58.42)); w((96.52, 58.42), (96.52, 63.5))
    r6 = _R(s, "R6", "", 96.52, 67.31); w((96.52, 63.5), r6["1"])
    d7 = s.sym("Device:D_Schottky", "D7", "", 86.36, 58.42, ref_at=(85.09, 56.0))
    w(d7["K"], (76.2, 58.42)); w(d7["A"], (96.52, 58.42))
    d5 = s.sym("Device:D_Schottky", "D5", "", 86.36, 63.5, ref_at=(85.09, 61.1))
    w(d5["K"], (66.04, 63.5)); w(d5["A"], (96.52, 63.5))
    # output node, D3 back to Q3 collector, output clamp D4
    d3 = s.sym("Device:D_Schottky", "D3", "", 86.36, 73.66, ref_at=(85.09, 71.2))
    w(d3["K"], (76.2, 73.66)); w(d3["A"], (96.52, 73.66))
    w(r6["2"], (96.52, 73.66)); w((96.52, 73.66), (106.68, 73.66))
    w(q7["E"], (106.68, 73.66))
    q5 = _Q(s, "structures:Q_NPN", "Q5", 104.14, 99.06)
    w((106.68, 73.66), q5["C"]); w(q5["E"], (106.68, GND))
    d4 = s.sym("Device:D_Schottky", "D4", "", 111.76, 83.82, rot=270, ref_at=(113.67, 82.55))
    w((106.68, 73.66), (111.76, 73.66)); w((111.76, 73.66), d4["K"]); w(d4["A"], (111.76, GND))
    w((111.76, 73.66), (121.92, 73.66)); s.label("Y", 121.92, 73.66, side="right")
    # squaring network Q4 / R7 / R8 on the pull-down Q5
    w(q3["E"], (76.2, 99.06)); w((76.2, 99.06), (91.44, 99.06)); w((91.44, 99.06), q5["B"])
    r7 = _R(s, "R7", "", 76.2, 106.68); w((76.2, 99.06), r7["1"])
    r8 = _R(s, "R8", "", 91.44, 105.41); w((91.44, 99.06), r8["1"])
    q4 = _Q(s, "structures:Q_NPN", "Q4", 88.9, 116.84)
    w(r7["2"], (76.2, 116.84)); w((76.2, 116.84), q4["B"]); w(r8["2"], q4["C"]); w(q4["E"], (91.44, GND))
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 25.4, VCC); w(vcc["1"], (101.6, VCC))
    gnd_ = s.sym("power:GND", "#PWR02", "GND", 25.4, GND); w(gnd_["1"], (111.76, GND))
    s.text("74ALS 2-input NAND (one gate of 74ALS00), after NSC AN-476 Fig. 4.\\n"
           "Q1A/Q1B PNP inputs, D1A/D1B clamp transistors, Q2 follower,\\n"
           "Q3 phase splitter, Q6/Q7 Darlington pull-up, Q5 pull-down\\n"
           "with squaring network Q4/R7/R8. No resistor values in the source.", 25.4, 139.7)


def transmission_gate(s):
    # CMOS transmission gate; switch equivalent circuit of TC74HC4066 (Toshiba TC74HC Series 1986, p.591)
    s.autoj = True
    w = s.wire
    p = s.sym("Device:Q_PMOS", "P1", "", 60.96, 45.72, rot=270, ref_at=(64.77, 40.64))
    n = s.sym("Device:Q_NMOS", "N1", "", 60.96, 63.5, rot=90, ref_at=(64.77, 69.85))
    w(p["S"], (50.8, 48.26)); w((50.8, 48.26), (50.8, 54.61)); w((50.8, 54.61), (50.8, 60.96)); w((50.8, 60.96), n["D"])
    w(p["D"], (71.12, 48.26)); w((71.12, 48.26), (71.12, 54.61)); w((71.12, 54.61), (71.12, 60.96)); w((71.12, 60.96), n["S"])
    w((40.64, 54.61), (50.8, 54.61)); s.label("IO1", 40.64, 54.61)
    w((71.12, 54.61), (81.28, 54.61)); s.label("IO2", 81.28, 54.61, side="right")
    w(p["G"], (60.96, 35.56)); s.label("~{C}", 60.96, 35.56, side="right")
    w(n["G"], (60.96, 73.66)); s.label("C", 60.96, 73.66, side="right")
    u = s.sym("structures:NOT", "U1", "", 35.56, 30.48, ref_at=(33.02, 26.67))
    w((25.4, 30.48), u["I"]); s.label("C", 25.4, 30.48)
    w(u["O"], (45.72, 30.48)); s.label("~{C}", 45.72, 30.48, side="right")
    s.text("CMOS transmission gate: P1 and N1 in parallel, gates driven in\\n"
           "antiphase. C = H turns both on (IO1 <-> IO2, either direction).\\n"
           "N1 passes levels near GND well, P1 levels near VCC: together the\\n"
           "on-resistance stays low over the whole 0..VCC range.", 25.4, 88.9)


FIGS = [
    ("families/ttl_ls/nand_gate.kicad_sch", 137.16, 124.46, "74LS NAND gate (74LS00)", ls_nand),
    ("families/ttl_ls/input_pnp.kicad_sch", 106.68, 88.9, "74LS PNP input", ls_input_pnp),
    ("families/ttl_s/nand_gate.kicad_sch", 132.08, 121.92, "74S NAND gate (74S00)", s_nand),
    ("families/ttl_std/schmitt_inverter.kicad_sch", 137.16, 124.46, "Standard TTL Schmitt-trigger inverter (7414)", std_schmitt),
    ("families/ttl_ls/schmitt_inverter.kicad_sch", 157.48, 137.16, "74LS Schmitt-trigger inverter (74LS14)", ls_schmitt),
    ("families/cmos_hcu/unbuffered_inverter.kicad_sch", 106.68, 101.6, "CMOS unbuffered inverter (74HCU04)", hcu_inverter),
    ("families/cmos_hc/buffered_inverter.kicad_sch", 147.32, 101.6, "CMOS buffered inverter (74HC04)", hc_buffered_inverter),
    ("families/cmos_hct/input_stage.kicad_sch", 132.08, 104.14, "HC vs HCT input stage", hct_input_stage),
    ("families/ttl_h/nand_gate.kicad_sch", 132.08, 124.46, "74H NAND gate (74H00)", h_nand),
    ("families/ttl_als/nand_gate.kicad_sch", 142.24, 149.86, "74ALS NAND gate (74ALS00)", als_nand),
    ("families/cmos_hc/transmission_gate.kicad_sch", 106.68, 96.52, "CMOS transmission gate", transmission_gate),
]

NETS = {
    "families/ttl_ls/nand_gate.kicad_sch": [
        "D1.K D3.K", "D2.K D4.K", "D1.A D2.A R1.2 Q1.B R4.1", "R2.2 Q1.C Q2.B D5.K D6.K",
        "Q1.E R4.2 Q4.B R6.1 R7.1", "Q2.E Q3.B D5.A R5.1", "R3.2 Q2.C Q3.C", "Q3.E R5.2 D6.A Q4.C",
        "R6.2 Q5.B", "R7.2 Q5.C", "R1.1 R2.1 R3.1", "D3.A D4.A Q4.E Q5.E"],
    "families/ttl_ls/input_pnp.kicad_sch": ["Q1.B D1.K", "R1.2 Q1.E", "R1.1", "Q1.C D1.A"],
    "families/ttl_s/nand_gate.kicad_sch": [
        "Q1.E2 D1.K", "Q1.E1 D2.K", "R1.2 Q1.B", "Q1.C Q2.B", "R2.2 Q2.C Q3.B", "Q2.E Q5.B R5.1 R6.1",
        "Q3.E Q4.B R4.1", "R3.2 Q3.C Q4.C", "Q4.E Q5.C", "R5.2 Q6.B", "R6.2 Q6.C",
        "R1.1 R2.1 R3.1", "D1.A D2.A R4.2 Q5.E Q6.E"],
    "families/ttl_std/schmitt_inverter.kicad_sch": [
        "D1.K D2.K", "D1.A R1.2 Q1.B", "R2.2 Q1.C Q2.B", "Q1.E Q2.E R3.1", "R4.2 Q2.C D3.A",
        "D3.K R5.1 Q3.B", "R6.2 Q3.C Q4.B", "R7.2 Q4.C", "Q4.E D4.A", "D4.K Q5.C",
        "Q3.E R8.1 Q5.B", "R1.1 R2.1 R4.1 R6.1 R7.1", "D2.A R3.2 R5.2 R8.2 Q5.E"],
    "families/ttl_ls/schmitt_inverter.kicad_sch": [
        "D1.K D2.K", "D1.A R1.2 Q1.B", "R2.2 Q1.C Q2.B", "Q1.E Q2.E R3.1", "R4.2 Q2.C Q3.B",
        "Q3.C Q4.C R5.2", "Q3.E Q4.B R6.1", "R6.2 R7.1 Q4.E Q5.B", "R8.2 Q5.C Q6.B D3.K D4.K",
        "Q6.E Q9.B D3.A R9.1", "Q6.C Q9.C R10.2", "R9.2 D4.A Q9.E Q8.C", "Q5.E Q8.B R11.1 R12.1",
        "R11.2 Q7.B", "R12.2 Q7.C", "R1.1 R2.1 R4.1 R5.1 R8.1 R10.1", "D2.A R3.2 R7.2 Q7.E Q8.E"],
    "families/cmos_hcu/unbuffered_inverter.kicad_sch": [
        "Rs.1", "Rs.2 Du.A Dd.K P1.G N1.G", "P1.D N1.D Dp.A Dn.K", "Du.K P1.S Dp.K", "Dd.A N1.S Dn.A"],
    "families/cmos_hc/buffered_inverter.kicad_sch": [
        "Rs.1", "Rs.2 Du.A Dd.K P1.G N1.G", "P1.D N1.D P2.G N2.G", "P2.D N2.D P3.G N3.G",
        "P3.D N3.D Dp.A Dn.K", "Du.K P1.S P2.S P3.S Dp.K", "Dd.A N1.S N2.S N3.S Dn.A"],
    "families/cmos_hct/input_stage.kicad_sch": [
        "P1.G N1.G", "P1.D N1.D", "P2.G N2.G", "P2.D N2.D", "P1.S P2.S", "N1.S N2.S"],
    "families/ttl_h/nand_gate.kicad_sch": [
        "Q1.E2 D1.K", "Q1.E1 D2.K", "R1.2 Q1.B", "Q1.C Q2.B", "R2.2 Q2.C Q3.B", "Q2.E Q5.B R5.1",
        "Q3.E Q4.B R4.1", "R3.2 Q3.C Q4.C", "Q4.E Q5.C", "R1.1 R2.1 R3.1", "D1.A D2.A R4.2 Q5.E R5.2"],
    "families/ttl_als/nand_gate.kicad_sch": [
        "Q1A.B D1A.C D2A.K", "Q1B.B D1B.C D2B.K", "R1.2 Q1A.E Q1B.E Q2.B", "R2.2 Q2.C D5.K",
        "Q2.E Q3.B D2A.A D2B.A", "R3.2 Q3.C Q6.B D7.K D3.K", "Q6.C R4.2 R5.1", "R5.2 Q7.C",
        "Q6.E Q7.B D7.A D5.A R6.1", "R6.2 D3.A Q7.E Q5.C D4.K", "Q3.E R7.1 R8.1 Q5.B", "R7.2 Q4.B", "R8.2 Q4.C",
        "R1.1 R2.1 R3.1 R4.1", "Q1A.C Q1B.C D1A.B D1A.E D1B.B D1B.E Q4.E Q5.E D4.A"],
    "families/cmos_hc/transmission_gate.kicad_sch": ["P1.S N1.D", "P1.D N1.S", "P1.G U1.O", "N1.G U1.I"],
}
