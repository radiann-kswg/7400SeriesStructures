#!/usr/bin/env python3
"""Generate the structure schematics (.kicad_sch) from the figure definitions below.

Usage: python scripts/gen_sch.py [path-filter ...]      then  python scripts/export_svg.py
The .kicad_sch files are generated, not hand-edited: change a figure here and re-run.
Symbols come from KiCAD's own Device / power libraries ($KICAD_SYMBOL_DIR, or the
default KiCAD 10 install path) plus lib/structures.kicad_sym for the custom ones
(regenerate that file with scripts/gen_lib.py).

Figure definitions live in three places:
  this file            the original transistor-level and latch figures (absolute mm coordinates)
  figures_ttl.py       further transistor-level figures (families/)
  figures_gates.py     gate-level figures (patterns/), drawn on a 2.54 mm unit grid, with logic specs
scripts/verify_logic.py checks the generated files against those specs.
"""
import functools, math, os, re, sys, textwrap, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = 2.54


def U(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "7400SeriesStructures/" + seed))


def extract(text, name):
    m = re.search(r'\(symbol "%s"' % re.escape(name), text)
    assert m, name
    i = m.start(); d = 0
    for j in range(i, len(text)):
        if text[j] == '(': d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0: return text[i:j + 1]
    raise ValueError(name)


def symbol_dir():
    for c in (os.environ.get("KICAD_SYMBOL_DIR"), r"C:\Program Files\KiCad\10.0\share\kicad\symbols",
              "/usr/share/kicad/symbols", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"):
        if c and os.path.isdir(c):
            return c
    sys.exit("KiCAD symbol library not found; set KICAD_SYMBOL_DIR")


_LIBS = {}
def lib_text(lib):
    if lib not in _LIBS:
        path = os.path.join(ROOT, "lib", "structures.kicad_sym") if lib == "structures" else os.path.join(symbol_dir(), lib + ".kicad_sym")
        _LIBS[lib] = open(path, encoding="utf-8").read()
    return _LIBS[lib]

@functools.cache
def pins_of(lib_id):
    """(positions, numbers) of a symbol's pins, read from its library: {key: (x, y)} in library
    coords (y up, tip of pin) and the pin numbers in file order. The key is the pin number, except
    for Device parts with named pins (diodes: K / A), which are keyed by name."""
    lib, name = lib_id.split(":")
    found = re.findall(r'\(pin\s+\w+\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+).*?\(name\s+"([^"]*)".*?\(number\s+"([^"]*)"',
                       extract(lib_text(lib), name), re.S)
    assert found, lib_id
    return ({(n if lib == "Device" and n not in ("", "~") else num): (float(x), float(y)) for x, y, n, num in found},
            [num for *_, num in found])

def libsym_text(lib_id):
    lib, name = lib_id.split(":")
    body = extract(lib_text(lib), name)
    # rename to fully qualified id (KiCAD stores "lib:name" in lib_symbols)
    body = body.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    return body

def r2(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"

class Sch:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.items, self.libs, self.n = [], {}, 0
        self.pin_pts = []   # (x, y, ref, pin)
        self.wire_pts = []
        self.refcount = {}
        self.nc_pts = set()
        self.autoj = False   # figures that set this get their junctions placed automatically

    def _pos(self, lib_id, pin, x, y, rot, mirror):
        px, py = pins_of(lib_id)[0][pin]
        sx, sy = px, -py                 # lib y-up -> schematic y-down
        if mirror == "x": sy = -sy
        if mirror == "y": sx = -sx
        t = math.radians(rot)
        rx = sx * math.cos(t) + sy * math.sin(t)
        ry = -sx * math.sin(t) + sy * math.cos(t)
        return round(x + rx, 2), round(y + ry, 2)

    def sym(self, lib_id, ref, value, x, y, rot=0, mirror=None, ref_at=None, val_at=None, hide_ref=False):
        self.libs.setdefault(lib_id, libsym_text(lib_id))
        self.n += 1
        uid = U("%s/%s/%d" % (self.name, ref, self.n))
        pins = {p: self._pos(lib_id, p, x, y, rot, mirror) for p in pins_of(lib_id)[0]}
        for p, (px, py) in pins.items():
            self.pin_pts.append((px, py, ref, p))
        rx, ry = ref_at or (x + 3.81, y - 2.54)
        vx, vy = val_at or (x + 3.81, y)
        mir = " (mirror %s)" % mirror if mirror else ""
        pa = (360 - rot) % 360   # keep property text horizontal and left-anchored on rotated symbols
        props = [
            '    (property "Reference" "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify left)%s))' % (ref, r2(rx), r2(ry), pa, " (hide yes)" if hide_ref or ref.startswith("#") else ""),
            '    (property "Value" "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify left)%s))' % (value, r2(vx), r2(vy), pa, " (hide yes)" if ref.startswith("#") else ""),
            '    (property "Footprint" "" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (r2(x), r2(y)),
            '    (property "Datasheet" "" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (r2(x), r2(y)),
        ]
        pinlines = ['    (pin "%s" (uuid "%s"))' % (p, U(uid + "/" + p)) for p in pins_of(lib_id)[1]]
        self.items.append(
            '  (symbol (lib_id "%s") (at %s %s %d)%s (unit 1)\n'
            '    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)\n'
            '    (uuid "%s")\n%s\n%s\n'
            '    (instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n  )'
            % (lib_id, r2(x), r2(y), rot, mir, uid, "\n".join(props), "\n".join(pinlines), self.name, U(self.name + "/root"), ref))
        return pins

    def wire(self, *pts):
        # round to the 0.01 mm the file stores, so that sums like 55.88 + 2.54 compare equal
        pts = [(round(x, 2), round(y, 2)) for x, y in pts]
        for a, b in zip(pts, pts[1:]):
            assert a != b, "zero-length wire at %s in %s" % (a, self.name)
            self.n += 1
            self.wire_pts += [a, b]
            self.items.append('  (wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'
                              % (r2(a[0]), r2(a[1]), r2(b[0]), r2(b[1]), U("%s/w%d" % (self.name, self.n))))

    def junction(self, x, y):
        self.n += 1
        self.items.append('  (junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (r2(x), r2(y), U("%s/j%d" % (self.name, self.n))))

    def label(self, text, x, y, side="left", rot=0):
        # side: which side of the anchor the text sits on
        self.n += 1
        just = "right" if side == "left" else "left"
        self.items.append('  (label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
                          % (text, r2(x), r2(y), rot, just, U("%s/l%d" % (self.name, self.n))))

    def text(self, text, x, y, size=1.27):
        self.n += 1
        text = "\\n".join(l for para in text.split("\\n") for l in textwrap.wrap(para, 68))
        self.items.append('  (text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)) (justify left bottom)) (uuid "%s"))'
                          % (text.replace('"', '\\"'), r2(x), r2(y), size, size, U("%s/t%d" % (self.name, self.n))))

    def nc(self, x, y):
        self.n += 1
        self.nc_pts.add((x, y))
        self.items.append('  (no_connect (at %s %s) (uuid "%s"))' % (r2(x), r2(y), U("%s/nc%d" % (self.name, self.n))))

    # --- helpers for figures drawn on the unit grid (1 unit = 2.54 mm) ---
    @staticmethod
    def P(ux, uy):
        return (round(ux * G, 2), round(uy * G, 2))

    def g(self, kind, ref, ux, uy):
        """Place a structures:<kind> gate / buffer / flip-flop box centred on unit coordinates."""
        x, y = self.P(ux, uy)
        if kind in ("DFF", "DFF_R", "TFF", "DLATCH", "DEC24"): ra = (x - 5.08, y - 6.35)
        elif kind in ("TRI", "TRI_N"): ra = (x - 2.54, y + 4.45)
        elif kind == "NOT": ra = (x - 2.54, y - 3.3)
        else: ra = (x - 2.54, y - (6.35 if kind[-1] == "4" else 5.08))
        return self.sym("structures:" + kind, ref, "", x, y, ref_at=ra)

    def tin(self, pin, name, d=2):
        """Labelled stub entering a pin from the left."""
        a = (round(pin[0] - d * G, 2), pin[1])
        self.wire(a, pin); self.label(name, a[0], a[1])

    def tout(self, pin, name, d=2):
        """Labelled stub leaving a pin to the right."""
        b = (round(pin[0] + d * G, 2), pin[1])
        self.wire(pin, b); self.label(name, b[0], b[1], side="right")

    def _auto_junctions(self):
        segs = list(zip(self.wire_pts[0::2], self.wire_pts[1::2]))
        assert all(a[0] == b[0] or a[1] == b[1] for a, b in segs), "diagonal wire in %s" % self.name
        ends = {}
        for a, b in segs:
            for p in (a, b): ends[p] = ends.get(p, 0) + 1
        pins = {(x, y) for (x, y, _, _) in self.pin_pts}
        def inside(p, a, b):
            if a[0] == b[0] == p[0]: return min(a[1], b[1]) < p[1] < max(a[1], b[1])
            if a[1] == b[1] == p[1]: return min(a[0], b[0]) < p[0] < max(a[0], b[0])
            return False
        for p, n in sorted(ends.items()):
            if n >= 3 or (n >= 2 and p in pins) or any(inside(p, a, b) for a, b in segs):
                self.junction(*p)

    def check(self):
        # every pin tip must touch a wire end or carry a label; crude but catches misplaced wires
        ends = set(self.wire_pts)
        labels = set()
        for it in self.items:
            m = re.match(r'  \(label "[^"]*" \(at ([-\d.]+) ([-\d.]+)', it)
            if m: labels.add((float(m.group(1)), float(m.group(2))))
        bad = [(r, p, x, y) for (x, y, r, p) in self.pin_pts if (x, y) not in ends and (x, y) not in labels and (x, y) not in self.nc_pts]
        assert not bad, "unconnected pins in %s: %s" % (self.name, bad)

    def write(self, path):
        if self.autoj: self._auto_junctions()
        self.check()
        out = ['(kicad_sch', '  (version 20231120)', '  (generator "7400SeriesStructures")', '  (generator_version "0.1")',
               '  (uuid "%s")' % U(self.name + "/root"),
               '  (paper "User" %s %s)' % (r2(self.w), r2(self.h)),
               '  (title_block (title "%s") (rev "0.1") (company "7400SeriesStructures"))' % self.title,
               '  (lib_symbols']
        for k in sorted(self.libs):
            out.append("    " + self.libs[k].replace("\n", "\n    "))
        out.append('  )')
        out += self.items
        out.append('  (sheet_instances (path "/" (page "1")))')
        out.append(')')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")
        print("wrote", os.path.relpath(path, ROOT), len(self.items), "items")

# ---------------------------------------------------------------- figures
def ttl_nand(s, three_state=False):
    VCC_Y, GND_Y = 30.48, 83.82
    # inputs & Q1 (emitters left, collector right, base up)
    q1 = s.sym("structures:Q_NPN_2E", "Q1", "", 55.88, 50.8, rot=270, ref_at=(49.53, 44.45), val_at=None, hide_ref=False)
    upper, lower = q1["E2"], q1["E1"]           # (48.26,53.34) / (48.26,55.88)
    names = ("~{OE}", "A") if three_state else ("A", "B")
    s.label(names[0], 25.4, upper[1]); s.wire((25.4, upper[1]), upper)
    s.label(names[1], 30.48, lower[1]); s.wire((30.48, lower[1]), lower)
    # input clamp diodes
    for x, line_y, ref in ((27.94, upper[1], "D2"), (33.02, lower[1], "D3")):
        d = s.sym("Device:D", ref, "", x, 63.5, rot=270, ref_at=(x + 1.9, 61.0), val_at=(x + 1.9, 64.5))
        s.wire((x, line_y), d["K"]); s.wire(d["A"], (x, GND_Y)); s.junction(x, line_y); s.junction(x, GND_Y)
    # R1 and Q1 base
    r1 = s.sym("Device:R", "R1", "4k", 55.88, 38.1, ref_at=(57.8, 36.8), val_at=(57.8, 39.4))
    s.wire(r1["1"], (55.88, VCC_Y)); s.wire(r1["2"], q1["B"]); s.junction(55.88, VCC_Y)
    # Q2 phase splitter
    q2 = s.sym("structures:Q_NPN", "Q2", "", 73.66, 58.42, ref_at=(78.74, 56.5), val_at=None)
    s.wire(q1["C"], (60.96, 58.42), q2["B"])
    r2_ = s.sym("Device:R", "R2", "1.6k", 76.2, 45.72, ref_at=(78.1, 44.4), val_at=(78.1, 47.0))
    s.wire(r2_["1"], (76.2, VCC_Y)); s.junction(76.2, VCC_Y)
    s.wire(r2_["2"], (76.2, 50.8), q2["C"]); s.junction(76.2, 50.8)
    r3 = s.sym("Device:R", "R3", "1k", 76.2, 73.66, ref_at=(78.1, 72.4), val_at=(78.1, 75.0))
    s.wire(q2["E"], (76.2, 68.58), r3["1"]); s.junction(76.2, 68.58)
    s.wire(r3["2"], (76.2, GND_Y)); s.junction(76.2, GND_Y)
    # Q3 upper output transistor + R4 + D1
    q3 = s.sym("structures:Q_NPN", "Q3", "", 93.98, 45.72, ref_at=(99.06, 43.8), val_at=None)
    s.wire((76.2, 50.8), (83.82, 50.8), (83.82, 45.72), q3["B"])
    r4 = s.sym("Device:R", "R4", "130", 96.52, 35.56, ref_at=(98.4, 34.3), val_at=(98.4, 36.8))
    s.wire(r4["2"], q3["C"])
    d1 = s.sym("Device:D", "D1", "", 96.52, 55.88, rot=90, ref_at=(98.4, 54.6), val_at=(98.4, 57.2))
    s.wire(q3["E"], d1["A"])
    # Q4 lower output transistor, output node
    q4 = s.sym("structures:Q_NPN", "Q4", "", 93.98, 68.58, ref_at=(99.06, 66.7), val_at=None)
    s.wire(d1["K"], q4["C"]); s.junction(96.52, 63.5)
    s.wire((96.52, 63.5), (106.68, 63.5)); s.label("Y", 106.68, 63.5, side="right")
    s.wire((76.2, 68.58), q4["B"])
    s.wire(q4["E"], (96.52, GND_Y))
    # rails
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 25.4, VCC_Y)
    gnd = s.sym("power:GND", "#PWR02", "GND", 25.4, GND_Y)
    s.wire(gnd["1"], (96.52, GND_Y))
    if three_state:
        s.wire(vcc["1"], (76.2, VCC_Y))
        vcc2 = s.sym("power:VCC", "#PWR03", "VCC", 96.52, VCC_Y)
        s.wire(vcc2["1"], r4["1"])
        d5 = s.sym("Device:D", "D5", "", 83.82, 38.1, rot=270, ref_at=(85.7, 36.8), val_at=(85.7, 39.4))
        s.wire(d5["A"], (83.82, 45.72)); s.junction(83.82, 45.72)
        s.label("~{OE}", d5["K"][0], d5["K"][1], side="right")
        s.text("Three-state output (simplified): OE low turns Q1 on -> Q2/Q4 off,\\nand pulls Q3 base low through D5 -> Q3 off. Y floats (Hi-Z).", 25.4, 95.25)
    else:
        s.wire(vcc["1"], (96.52, VCC_Y)); s.wire((96.52, VCC_Y), r4["1"])
        s.text("Standard TTL 2-input NAND, one gate of 74x00 (simplified).\\nQ1 multi-emitter input, Q2 phase splitter, Q3/D1/Q4 totem-pole output. Values are typical.", 25.4, 95.25)

def ttl_totem_pole(s):
    q3 = s.sym("structures:Q_NPN", "Q3", "", 55.88, 40.64, ref_at=(60.96, 38.7))
    r4 = s.sym("Device:R", "R4", "130", 58.42, 30.48, ref_at=(60.3, 29.2), val_at=(60.3, 31.8))
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 58.42, 25.4)
    s.wire(vcc["1"], r4["1"]); s.wire(r4["2"], q3["C"])
    d1 = s.sym("Device:D", "D1", "", 58.42, 50.8, rot=90, ref_at=(60.3, 49.5), val_at=(60.3, 52.1))
    s.wire(q3["E"], d1["A"])
    q4 = s.sym("structures:Q_NPN", "Q4", "", 55.88, 63.5, ref_at=(60.96, 61.6))
    s.wire(d1["K"], q4["C"]); s.junction(58.42, 58.42)
    s.wire((58.42, 58.42), (71.12, 58.42)); s.label("Y", 71.12, 58.42, side="right")
    gnd = s.sym("power:GND", "#PWR02", "GND", 58.42, 73.66)
    s.wire(q4["E"], gnd["1"])
    s.wire((38.1, 40.64), q3["B"]); s.label("from Q2 collector", 38.1, 40.64)
    s.wire((38.1, 63.5), q4["B"]); s.label("from Q2 emitter", 38.1, 63.5)
    s.text("Totem-pole output: Q3 sources (via D1), Q4 sinks. D1 keeps Q3 off while Q4 is on.", 25.4, 83.82)

def ttl_open_collector(s):
    q4 = s.sym("structures:Q_NPN", "Q4", "", 55.88, 58.42, ref_at=(60.96, 56.5))
    s.wire((38.1, 58.42), q4["B"]); s.label("from phase splitter", 38.1, 58.42)
    gnd = s.sym("power:GND", "#PWR02", "GND", 58.42, 68.58)
    s.wire(q4["E"], gnd["1"])
    s.wire(q4["C"], (58.42, 45.72), (78.74, 45.72)); s.label("Y", 78.74, 45.72, side="right")
    s.junction(68.58, 45.72)
    rp = s.sym("Device:R", "Rp", "ext. pull-up", 68.58, 38.1, ref_at=(70.5, 36.8), val_at=(70.5, 39.4))
    s.wire(rp["2"], (68.58, 45.72))
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 68.58, 33.02)
    s.wire(vcc["1"], rp["1"])
    s.text("Open-collector output: only the sink transistor exists. Needs an external pull-up (wired-AND, level shifting).", 25.4, 78.74)

def cmos_nand(s):
    p1 = s.sym("Device:Q_PMOS", "P1", "", 50.8, 45.72, mirror="x", ref_at=(55.9, 43.2))
    p2 = s.sym("Device:Q_PMOS", "P2", "", 73.66, 45.72, mirror="x", ref_at=(78.7, 43.2))
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 60.96, 33.02)
    s.wire(vcc["1"], (60.96, 35.56)); s.wire(p1["S"], (53.34, 35.56), (76.2, 35.56), p2["S"]); s.junction(60.96, 35.56)
    s.wire(p1["D"], (53.34, 55.88), (76.2, 55.88), p2["D"]); s.junction(60.96, 55.88); s.junction(76.2, 55.88)
    s.wire((76.2, 55.88), (86.36, 55.88)); s.label("Y", 86.36, 55.88, side="right")
    n1 = s.sym("Device:Q_NMOS", "N1", "", 58.42, 63.5, ref_at=(63.5, 61.6))
    n2 = s.sym("Device:Q_NMOS", "N2", "", 58.42, 76.2, ref_at=(63.5, 74.3))
    s.wire((60.96, 55.88), n1["D"]); s.wire(n1["S"], n2["D"])
    gnd = s.sym("power:GND", "#PWR02", "GND", 60.96, 86.36)
    s.wire(n2["S"], gnd["1"])
    for pin, name in ((p1["G"], "A"), (p2["G"], "B"), (n1["G"], "A"), (n2["G"], "B")):
        s.wire((pin[0] - 5.08, pin[1]), pin); s.label(name, pin[0] - 5.08, pin[1])
    s.text("CMOS (74HC) 2-input NAND: P1||P2 pull-up network, N1-N2 series pull-down network.", 25.4, 93.98)

def cmos_input_protection(s):
    s.label("IN", 30.48, 50.8); rs = s.sym("Device:R", "Rs", "~100R", 40.64, 50.8, rot=90, ref_at=(37.5, 47.0), val_at=(37.5, 55.9))
    s.wire((30.48, 50.8), rs["1"]); s.wire(rs["2"], (50.8, 50.8), (55.88, 50.8)); s.junction(50.8, 50.8); s.junction(55.88, 50.8)
    du = s.sym("Device:D", "Du", "", 50.8, 43.18, rot=270, ref_at=(46.0, 41.9), val_at=(46.0, 44.5))
    dd = s.sym("Device:D", "Dd", "", 50.8, 58.42, rot=270, ref_at=(46.0, 57.2), val_at=(46.0, 59.7))
    s.wire(du["A"], (50.8, 50.8)); s.wire(dd["K"], (50.8, 50.8))
    pm = s.sym("Device:Q_PMOS", "P1", "", 66.04, 40.64, mirror="x", ref_at=(71.1, 38.1))
    nm = s.sym("Device:Q_NMOS", "N1", "", 66.04, 60.96, mirror=None, ref_at=(71.1, 58.4))
    s.wire((55.88, 50.8), (55.88, 40.64), pm["G"]); s.wire((55.88, 50.8), (55.88, 60.96), nm["G"])
    s.wire(pm["D"], nm["D"]); s.junction(68.58, 50.8); s.wire((68.58, 50.8), (78.74, 50.8)); s.label("to logic", 78.74, 50.8, side="right")
    vcc = s.sym("power:VCC", "#PWR01", "VCC", 50.8, 35.56)
    s.wire(du["K"], vcc["1"]); s.wire(vcc["1"], pm["S"]); s.junction(50.8, 35.56)
    gnd = s.sym("power:GND", "#PWR02", "GND", 60.96, 66.04)
    s.wire(dd["A"], (50.8, 66.04), gnd["1"]); s.wire(gnd["1"], nm["S"]); s.junction(60.96, 66.04)
    s.text("Input protection (typical CMOS): series resistor + clamp diodes to VCC/GND, then the first inverter stage.\\nThis is why an unused CMOS input must not float and why input voltage must stay within VCC/GND.", 25.4, 78.74)

def nand2(s, ref, x, y):
    return s.sym("structures:NAND2", ref, "", x, y, ref_at=(x - 2.54, y - 5.08))

def sr_latch(s):
    g1 = nand2(s, "G1", 55.88, 45.72); g2 = nand2(s, "G2", 55.88, 66.04)
    s.label("~{S}", 38.1, g1["A"][1]); s.wire((38.1, g1["A"][1]), g1["A"])
    s.label("~{R}", 38.1, g2["B"][1]); s.wire((38.1, g2["B"][1]), g2["B"])
    s.wire(g1["Y"], (71.12, 45.72)); s.label("Q", 71.12, 45.72, side="right"); s.junction(66.04, 45.72)
    s.wire((66.04, 45.72), (66.04, 55.88), (43.18, 55.88), (43.18, 63.5), g2["A"])
    s.wire(g2["Y"], (71.12, 66.04)); s.label("~{Q}", 71.12, 66.04, side="right"); s.junction(68.58, 66.04)
    s.wire((68.58, 66.04), (68.58, 73.66), (35.56, 73.66), (35.56, 48.26), g1["B"])
    s.text("~{S}~{R} latch from two cross-coupled NAND gates (active-low set/reset). ~{S}=~{R}=0 is the forbidden input.", 25.4, 83.82)

def d_latch(s):
    g1 = nand2(s, "G1", 55.88, 45.72); g2 = nand2(s, "G2", 55.88, 66.04)
    g3 = nand2(s, "G3", 81.28, 45.72); g4 = nand2(s, "G4", 81.28, 66.04)
    inv = s.sym("structures:NOT", "U1", "", 40.64, 68.58, ref_at=(38.1, 64.0))
    s.label("D", 30.48, g1["A"][1]); s.wire((30.48, g1["A"][1]), g1["A"]); s.junction(33.02, g1["A"][1])
    s.wire((33.02, g1["A"][1]), (33.02, 68.58), inv["I"]); s.wire(inv["O"], g2["B"])
    s.label("EN", 38.1, 55.88); s.wire((38.1, 55.88), (45.72, 55.88)); s.junction(45.72, 55.88)
    s.wire((45.72, 55.88), (45.72, g1["B"][1]), g1["B"]); s.wire((45.72, 55.88), (45.72, g2["A"][1]), g2["A"])
    s.wire(g1["Y"], (68.58, 45.72), (68.58, g3["B"][1]), g3["B"])
    s.wire(g2["Y"], (68.58, 66.04), (68.58, g4["B"][1]), g4["B"])
    s.wire(g3["Y"], (96.52, 45.72)); s.label("Q", 96.52, 45.72, side="right"); s.junction(91.44, 45.72)
    s.wire((91.44, 45.72), (91.44, 55.88), (71.12, 55.88), (71.12, g4["A"][1]), g4["A"])
    s.wire(g4["Y"], (106.68, 66.04)); s.label("~{Q}", 106.68, 66.04, side="right"); s.junction(101.6, 66.04)
    s.wire((101.6, 66.04), (101.6, 38.1), (71.12, 38.1), (71.12, g3["A"][1]), g3["A"])
    s.text("Gated D latch: while EN=1, Q follows D (transparent); EN=0 holds. G3/G4 are the ~{S}~{R} latch of the previous figure.", 25.4, 83.82)

def d_flipflop(s):
    # classic 6-NAND positive-edge-triggered D flip-flop (74x74 core without preset/clear)
    g1 = nand2(s, "G1", 50.8, 40.64); g2 = nand2(s, "G2", 50.8, 55.88)
    g3 = nand2(s, "G3", 50.8, 71.12); g4 = nand2(s, "G4", 50.8, 86.36)
    g5 = nand2(s, "G5", 86.36, 55.88); g6 = nand2(s, "G6", 86.36, 71.12)
    # labels carry the cross connections; wires only for short local runs
    def lab(pin, name, side="left"):
        dx = -5.08 if side == "left" else 5.08
        s.wire(pin, (pin[0] + dx, pin[1])); s.label(name, pin[0] + dx, pin[1], side=side)
    lab(g1["A"], "n2"); lab(g1["B"], "n4"); lab(g1["Y"], "n1", "right")
    lab(g2["A"], "n1"); lab(g2["B"], "CLK"); lab(g2["Y"], "n2", "right")
    lab(g3["A"], "n2"); lab(g3["B"], "CLK"); lab(g3["Y"], "n3", "right")
    lab(g4["A"], "n3"); lab(g4["B"], "D"); lab(g4["Y"], "n4", "right")
    lab(g5["A"], "n2"); lab(g5["B"], "~{Q}"); lab(g5["Y"], "Q", "right")
    lab(g6["A"], "Q"); lab(g6["B"], "n3"); lab(g6["Y"], "~{Q}", "right")
    s.text("Positive-edge-triggered D flip-flop, 6-NAND form (core of 74x74; ~{PRE}/~{CLR} omitted).\\nG1-G4 sample D on the rising edge of CLK; G5/G6 are the output ~{S}~{R} latch. Net labels replace long wires.", 25.4, 99.06)

FIGS = [
    ("families/ttl_std/nand_gate.kicad_sch", 127, 101.6, "Standard TTL NAND gate (74x00)", ttl_nand),
    ("families/ttl_std/output_three_state.kicad_sch", 127, 101.6, "TTL three-state output", lambda s: ttl_nand(s, True)),
    ("families/ttl_std/output_totem_pole.kicad_sch", 101.6, 88.9, "TTL totem-pole output", ttl_totem_pole),
    ("families/ttl_std/output_open_collector.kicad_sch", 101.6, 83.82, "TTL open-collector output", ttl_open_collector),
    ("families/cmos_hc/nand_gate.kicad_sch", 101.6, 101.6, "CMOS NAND gate (74HC00)", cmos_nand),
    ("families/cmos_hc/input_protection.kicad_sch", 101.6, 83.82, "CMOS input protection", cmos_input_protection),
    ("patterns/05_flipflops_latches/sr_latch_nand.kicad_sch", 101.6, 88.9, "SR latch (NAND)", sr_latch),
    ("patterns/05_flipflops_latches/d_latch.kicad_sch", 127, 88.9, "Gated D latch", d_latch),
    ("patterns/05_flipflops_latches/d_flipflop_edge.kicad_sch", 127, 106.68, "Edge-triggered D flip-flop", d_flipflop),
]

import figures_ttl, figures_gates
FIGS += figures_ttl.FIGS + figures_gates.FIGS

if __name__ == "__main__":
    only = sys.argv[1:]
    for rel, w, h, title, fn in FIGS:
        if only and not any(o in rel for o in only): continue
        s = Sch(os.path.splitext(os.path.basename(rel))[0], w, h, title)
        fn(s)
        s.write(os.path.join(ROOT, rel))
