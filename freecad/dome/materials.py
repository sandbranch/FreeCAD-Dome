"""Timber materials for Eurocode 5 checks: solid timber, glulam, CLT, LVL,
plywood and OSB, with kmod, kdef and gamma_M as Sweden uses them.

Every table is in docs/timber-materials.md with its source (researched
2026-12-09). Characteristic values in MPa, densities in kg/m3. Where a
value came only from a secondary source the entry says so ("source"). The
module has no FreeCAD dependency; `fcmat()` writes a FreeCAD 1.x material
card (orthotropic) for FEM and GridForge.
"""

import uuid

KEYS = ("fm", "ft0", "ft90", "fc0", "fc90", "fv", "E0mean", "E005", "E90mean", "Gmean", "rhok", "rhomean")


def _rows(table, kind, source):
    out = {}
    for line in table.strip().splitlines():
        name, *vals = line.split()
        out[name] = dict(zip(KEYS, (float(x) for x in vals)), kind=kind, source=source)
    return out


# EN 338:2016 softwood, Svenskt Trä Dimensionering Del 2 (2019) Table 3.3;
# C45 and C50 from the Blueprints library only (secondary).
SOLID = _rows("""
C14 14 7.2 0.4 16 2.0 3.0 7000 4700 230 440 290 350
C16 16 8.5 0.4 17 2.2 3.2 8000 5400 270 500 310 370
C18 18 10 0.4 18 2.2 3.4 9000 6000 300 560 320 380
C20 20 11.5 0.4 19 2.3 3.6 9500 6400 320 590 330 400
C22 22 13 0.4 20 2.4 3.8 10000 6700 330 630 340 410
C24 24 14.5 0.4 21 2.5 4.0 11000 7400 370 690 350 420
C27 27 16.5 0.4 22 2.5 4.0 11500 7700 380 720 360 430
C30 30 19 0.4 24 2.7 4.0 12000 8000 400 750 380 460
C35 35 22.5 0.4 25 2.7 4.0 13000 8700 430 810 390 470
C40 40 26 0.4 27 2.8 4.0 14000 9400 470 880 400 480
""", "solid", "EN 338:2016 via Svenskt Trä 2019")
SOLID.update(_rows("""
C45 45 30 0.4 29 2.9 4.0 15000 10100 500 940 410 490
C50 50 33.5 0.4 30 3.0 4.0 16000 10700 530 1000 430 520
D18 18 11 0.6 18 4.8 3.5 9500 8000 630 590 475 570
D24 24 14 0.6 21 4.9 3.7 10000 8400 670 630 485 580
D30 30 18 0.6 24 5.3 3.9 11000 9200 730 690 530 640
D40 40 24 0.6 27 5.5 4.2 13000 10900 870 810 550 660
D50 50 30 0.6 30 6.2 4.5 14000 11800 930 880 620 740
D60 60 36 0.6 33 10.5 4.8 17000 14300 1130 1060 700 840
D70 70 42 0.6 36 12.0 5.0 20000 16800 1330 1250 800 960
""", "solid", "EN 338:2016 via the Blueprints library (secondary)"))

# EN 14080:2013 glulam, Svenskt Trä Limträhandbok Del 2 (2018) Tables 1.1, 1.2.
# Every class: ft90 0.5, fc90 2.5, fv 3.5, fr 1.2, E90 300, G 650, Gr 65.
GLULAM = {}
for line in """
GL20c 20 15.0 18.5 10400 8600 355 390
GL22c 22 16.0 20.0 10400 8600 355 390
GL24c 24 17.0 21.5 11000 9100 365 400
GL26c 26 19.0 23.5 12000 10000 385 420
GL28c 28 19.5 24.0 12500 10400 390 420
GL30c 30 19.5 24.5 13000 10800 390 430
GL32c 32 19.5 24.5 13500 11200 400 440
GL20h 20 16.0 20 8400 7000 340 370
GL22h 22 17.6 22 10500 8800 370 410
GL24h 24 19.2 24 11500 9600 385 420
GL26h 26 20.8 26 12100 10100 405 445
GL28h 28 22.4 28 12600 10500 425 460
GL30h 30 24.0 30 13600 11300 430 480
GL32h 32 25.6 32 14200 11800 440 490
GL28cs 28 19.5 24.0 12500 10400 390 430
GL28hs 28 22.4 28.0 13100 10500 430 480
""".strip().splitlines():
    n, fm, ft0, fc0, e0, e05, rk, rm = line.split()
    GLULAM[n] = dict(fm=float(fm), ft0=float(ft0), ft90=0.5, fc0=float(fc0), fc90=2.5, fv=3.5, fr=1.2,
                     E0mean=float(e0), E005=float(e05), E90mean=300.0, Gmean=650.0, Grmean=65.0,
                     rhok=float(rk), rhomean=float(rm), kind="glulam",
                     source="EN 14080:2013 via Svenskt Trä Limträhandbok 2018")

# CLT: no strength classes (EN 16351); each maker's ETA. Values as published.
CLT = {
    "KLH (ETA-06/0138)": dict(fm=24.0, ft0=16.5, fc0=24.0, fc90=2.7, fv=2.7, fr=1.2, ft90=0.12,
                              E0mean=12000.0, E90mean=450.0, Gmean=690.0, Grmean=50.0, rhok=385.0,
                              kind="clt", source="KLH ETA-06/0138, 2021"),
    "Stora Enso C24 (ETA-14/0349)": dict(fm=24.0, ft0=14.5, fc0=21.0, fc90=2.5, fv=3.9, ft90=0.12,
                                        E0mean=12000.0, E90mean=370.0, Gmean=690.0, Grmean=50.0,
                                        rhok=350.0, kind="clt",
                                        source="Stora Enso ETA-14/0349, 2020 (in-plane values; "
                                               "rolling shear strength by formula, see the ETA)"),
    "Binderholz (ETA-06/0009)": dict(fm=24.0, ft0=14.5, fc0=21.0, fc90=2.5, fv=4.0, fr=1.0, ft90=0.4,
                                     E0mean=12000.0, E90mean=370.0, Gmean=690.0, Grmean=50.0,
                                     rhok=350.0, kind="clt",
                                     source="Binderholz ETA-06/0009, 2022 (C24 layers per EN 338)"),
    "Generic C24 (Svenskt Trä)": dict(fm=24.0, ft0=14.5, fc0=21.0, fc90=2.5, fv=4.0, fr=0.7, ft90=0.4,
                                      E0mean=11000.0, E90mean=0.0, Gmean=690.0, Grmean=50.0,
                                      rhok=350.0, rhomean=420.0, kind="clt",
                                      source="Svenskt Trä KL-trähandbok 2017 Tables 3.6 to 3.8 (fr 1.1 "
                                             "if edge-glued or thin lamellae)"),
}
CLT_LAYUPS = {   # Svenskt Trä KL-trähandbok 2017, Tables 3.11, 3.12 (mm per layer)
    "3s 60": (20, 20, 20), "3s 80": (20, 40, 20), "3s 90": (30, 30, 30), "3s 100": (30, 40, 30),
    "3s 120": (40, 40, 40), "5s 100": (20,) * 5, "5s 140": (20, 40, 20, 40, 20),
    "5s 150": (30,) * 5, "5s 200": (40,) * 5,
}

# LVL (Metsä Kerto, mechanical properties 4/2024), plywood (Handbook of
# Finnish Plywood 2002, 18 mm sanded), OSB/3 (EN 12369-1, 10 to 18 mm).
PANEL = {
    "Kerto-S": dict(fm=44.0, ft0=35.0, fc0=35.0, fc90=6.0, fv=4.2, E0mean=13800.0, E005=11600.0,
                    Gmean=600.0, rhok=480.0, rhomean=510.0, kind="lvl", source="Metsä Kerto 4/2024"),
    "Kerto-Q 27-75": dict(fm=32.0, ft0=26.0, fc0=26.0, fc90=9.0, fv=4.5, E0mean=10500.0, E005=8800.0,
                          Gmean=600.0, rhok=480.0, rhomean=510.0, kind="lvl", source="Metsä Kerto 4/2024"),
    "Birch plywood 18": dict(fm=40.2, ft0=39.2, fc0=27.2, fv=9.5, fr=2.67, E0mean=10048.0, Gmean=620.0,
                             rhok=630.0, rhomean=680.0, kind="plywood",
                             source="Handbook of Finnish Plywood 2002"),
    "Conifer plywood 18": dict(fm=23.0, ft0=14.6, fc0=18.8, fv=7.0, fr=1.71, E0mean=7464.0, Gmean=530.0,
                               rhok=460.0, rhomean=520.0, kind="plywood",
                               source="Handbook of Finnish Plywood 2002"),
    "OSB/3 10-18": dict(fm=16.4, ft0=9.4, fc0=15.4, fv=6.8, fr=1.0, E0mean=4930.0, Gmean=1080.0,
                        rhok=550.0, kind="osb", source="EN 12369-1 via Svenskt Trä 2019"),
}

ALL = {}
for t in (SOLID, GLULAM, CLT, PANEL):
    ALL.update(t)

# EN 1995-1-1 Table 3.1 (Svenskt Trä 2019 Table 3.2): kmod by kind, service class, duration.
_K = dict(P=0.60, L=0.70, M=0.80, S=0.90, I=1.10)
_K3 = dict(P=0.50, L=0.55, M=0.65, S=0.70, I=0.90)
KMOD = {
    "solid": {1: _K, 2: _K, 3: _K3}, "glulam": {1: _K, 2: _K, 3: _K3},
    "lvl": {1: _K, 2: _K, 3: _K3}, "plywood": {1: _K, 2: _K, 3: _K3},
    "clt": {1: _K, 2: _K},                          # not in service class 3 (KL-trähandbok)
    "osb": {1: dict(P=0.40, L=0.50, M=0.70, S=0.90, I=1.10), 2: dict(P=0.30, L=0.40, M=0.55, S=0.70, I=0.90)},
}
KDEF = {"solid": (0.60, 0.80, 2.00), "glulam": (0.60, 0.80, 2.00), "lvl": (0.60, 0.80, 2.00),
        "plywood": (0.80, 1.00, 2.50), "osb": (1.50, 2.25, None), "clt": (0.85, 1.10, None)}
# BFS 2024:6 Table 3:14.
GAMMA_M = {"solid": 1.3, "glulam": 1.25, "clt": 1.25, "lvl": 1.2, "plywood": 1.2, "osb": 1.2,
           "connection": 1.3}
BETA_C = {"solid": 0.2, "glulam": 0.1, "lvl": 0.1, "clt": 0.1}


def get(name):
    return ALL[name]


def kmod(name, service_class, duration):
    kind = ALL[name]["kind"]
    table = KMOD[kind]
    if service_class not in table:
        raise ValueError(f"{name} ({kind}) is not for service class {service_class}")
    return table[service_class][duration]


def design(name, key, service_class, duration):
    """A design strength: kmod * f_k / gamma_M."""
    m = ALL[name]
    return kmod(name, service_class, duration) * m[key] / GAMMA_M[m["kind"]]


def fcmat(name, author="Dome workbench"):
    """A FreeCAD 1.x material card (YAML) for the material, orthotropic: X
    along the grain. The standards give no Poisson ratios; the card leaves
    them out rather than invent them."""
    m = ALL[name]
    e90 = m.get("E90mean") or 0.0
    g = m.get("Gmean", 0.0)
    gr = m.get("Grmean", g)
    lines = ["---", "General:", f'  UUID: "{uuid.uuid5(uuid.NAMESPACE_URL, "dome-material/" + name)}"',
             f'  Name: "{name}"', f'  Author: "{author}"',
             f'  Description: "{m["source"]}"',
             "Models:",
             "  Density:", "    UUID: '454661e5-265b-4320-8e6f-fcf6223ac3af'",
             f'    Density: "{m.get("rhomean", m["rhok"]):.0f} kg/m^3"',
             "  OrthotropicLinearElastic:", "    UUID: 'b19ccc6b-a431-418e-91c2-0ac8c649d146'",
             f'    YoungsModulusX: "{m["E0mean"]:.0f} MPa"',
             f'    YoungsModulusY: "{e90:.0f} MPa"', f'    YoungsModulusZ: "{e90:.0f} MPa"',
             f'    ShearModulusXY: "{g:.0f} MPa"', f'    ShearModulusXZ: "{g:.0f} MPa"',
             f'    ShearModulusYZ: "{gr:.0f} MPa"']
    return "\n".join(lines) + "\n"
