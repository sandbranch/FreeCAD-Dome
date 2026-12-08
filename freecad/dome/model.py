"""Everything a dome is made of, as convex solids, from one parameter set (pure Python).

``build(spec)`` returns a ``Model``: the dome geometry, the panel planes and
lists of convex parts by kind. The FreeCAD layer turns these into Part solids
and only adds the boolean work of the extension wings.
"""

import math
from dataclasses import dataclass, field

from . import vec as V
from .framing import FrameParams, Panels
from .geodesic import DomeParams, build_dome
from .interior import (CupolaParams, FoundationParams, LoftParams, WingParams,
                       cupola_parts, foundation_parts, loft_parts)

KINDS = ["Frame", "Sheathing", "Glazing", "Connectors", "Cupola", "Loft",
         "Foundation", "Extensions"]


@dataclass
class Spec:
    dome: DomeParams = field(default_factory=DomeParams)
    frame: FrameParams = field(default_factory=FrameParams)
    loft: LoftParams = field(default_factory=LoftParams)
    cupola: CupolaParams = field(default_factory=CupolaParams)
    wings: WingParams = field(default_factory=WingParams)
    foundation: FoundationParams = field(default_factory=FoundationParams)
    glazed: list = None          # face ids; None = the default pattern
    connectors: bool = True

    def key(self):
        def flat(o):
            return tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in sorted(vars(o).items()))
        return (flat(self.dome), flat(self.frame), flat(self.loft), flat(self.cupola),
                flat(self.wings), flat(self.foundation),
                None if self.glazed is None else tuple(self.glazed), self.connectors)


@dataclass
class Model:
    spec: Spec
    dome: object
    panels: object
    parts: dict                  # kind -> [Poly]
    glazed: list
    warnings: list


def default_glazing(dome, wings):
    """One tall window in the wall band and one in the band above, centred in
    each fifth between the wing positions: ten triangles in all."""
    out = []
    rings = dome.ring
    base = dome.params.base_ring
    for k in range(5):
        target = math.radians(wings.azimuth + 72.0 * k + 36.0)
        for band in (base, base - 1):
            best, bd = None, math.inf
            for f, t in enumerate(dome.faces):
                if max(rings[i] for i in t) != band:
                    continue
                # Prefer triangles standing on their base (two hubs in the lower ring).
                if sum(1 for i in t if rings[i] == band) != 2:
                    continue
                a = V.azimuth(dome.face_centroid(f))
                dd = abs((a - target + math.pi) % (2 * math.pi) - math.pi)
                if dd < bd:
                    best, bd = f, dd
            if best is not None:
                out.append(best)
    return sorted(set(out))


def build(spec=None):
    spec = spec or Spec()
    dome = build_dome(spec.dome)
    panels = Panels(dome, spec.frame)
    warnings = []
    nf = len(dome.faces)
    glazed = default_glazing(dome, spec.wings) if spec.glazed is None else \
        sorted({int(f) for f in spec.glazed if 0 <= int(f) < nf})
    gl = set(glazed)
    parts = {k: [] for k in KINDS}
    for f in range(nf):
        for e in panels.face_edges(f):
            b = panels.board(f, e)
            if b is None:
                warnings.append(f"panel {f}: board on edge {e} is empty (boards too thick?)")
            else:
                parts["Frame"].append(b)
        if f in gl:
            g = panels.glass(f)
            if g is None:
                warnings.append(f"panel {f}: too small to glaze inside its frame")
            else:
                parts["Glazing"].append(g)
        else:
            s = panels.sheathing(f)
            if s is not None:
                parts["Sheathing"].append(s)
    if spec.connectors:
        for v in range(len(dome.verts)):
            h = panels.hub(v)
            if h is not None:
                parts["Connectors"].append(h)
    try:
        parts["Cupola"] = cupola_parts(dome, panels, spec.cupola)
    except ValueError as e:
        warnings.append(str(e))
    lp = spec.loft
    if lp.enabled:
        zl = dome.z_floor + lp.height
        if zl + 1800 > dome.apex_z - spec.frame.depth:
            warnings.append(f"loft at {lp.height:.0f} mm leaves under 1.8 m to the apex")
    parts["Loft"] = loft_parts(dome, panels.inner_planes(), lp)
    parts["Foundation"] = foundation_parts(dome, spec.foundation)
    return Model(spec, dome, panels, parts, glazed, warnings)
