"""Exact overlap of convex parts in pure Python (shared by the tests)."""
from freecad.dome import framing as fr


def allowed(ta, tb):
    """Pairs that overlap on purpose: a bolt shank passes through the boards
    and the arm of its own edge (the FreeCAD layer drills them), and a strut
    sits in its own hub's socket (the FreeCAD layer cuts the socket)."""
    for a, b in ((ta, tb), (tb, ta)):
        if a and b and a[0] in ("tube", "strap") and b[0] in ("tube", "strap") and a[1] == b[1] \
                and (a[0] == "strap" or b[0] == "strap"):
            return True      # one weldment: tube and straps of a hub, fused in FreeCAD
        if a and b and a[0] in ("tube", "arm") and b[0] == "arm" and b[1] == a[1]:
            return True      # one weldment: a panel hub's tube and its arms, fused in FreeCAD
        if a and b and a[0] == "bolt shank" and isinstance(a[1], tuple) and isinstance(a[1][1], tuple):
            v, e = a[1]                  # strap tube: through its own strut and straps
            if b == ("strut", e) or (b[0] in ("strap", "channel") and b[1:3] == (v, e)):
                return True
        if a and b and a[0] == "bolt shank":
            if b[0] == "board" and b[2] == a[1]:
                return True
            if b[0] == "arm" and b[2] == a[1]:
                return True
        if a and b and a[0] == "bolt shank" and b[0] in ("bolt head", "bolt nut") and b[1:] == a[1:]:
            return True
        if a and b and a[0] in ("header", "trimmer"):
            return True      # checked in FreeCAD, after the opening is cut back
        if a and b and a[0] == "star" and b[0] == "star" and a[1] == b[1] and a[3] == b[3]:
            return True      # pieces of one star plate, fused in FreeCAD
        if a and b and a[0] == "screw":
            v, e = a[1]
            if b == ("strut", e) or (b[0] == "star" and b[1:3] == (v, e) and b[3] == a[2]):
                return True  # a screw through its arm into its strut (drilled in FreeCAD)
        if a and b and a[0] in ("sleeve", "core") and b[0] in ("sleeve", "core") and a[1] == b[1]:
            return True      # pieces of one printed hub, fused in FreeCAD
        if a and b and a[0] == "strut" and b[0] in ("sleeve", "core") and b[1] in a[1]:
            return True
        # Ball hubs (test_ballhub checks each of these is inside its cavity or hole):
        if a and b and a[0] == "hub" and b[0] == "hub" and a[1] == b[1]:
            return True      # core and arms of one moulded hub, fused in FreeCAD
        if a and b and a[0] == "ball" and b[0] == "ball" and a[1:3] == b[1:3]:
            return True      # ball, neck and flange of one connector
        if a and b and a[0] == "ball" and a[3] in ("ball", "neck") and b[0] == "hub" and b[1] == a[1]:
            return True      # in its socket and mouth, cut in FreeCAD
        if a and b and a[0] == "wood screw" and (b == ("strut", a[2]) or (b[0] == "ball" and b[1:3] == a[1:3])
                                                 or (b[0] == "hub" and b[1] == a[1])):
            return True      # from inside its ball (so in the hub's mouth) into its stick
        if a and b and a[0] == "hub screw" and b[0] in ("hub", "locking plate", "wing nut") and b[1] == a[1]:
            return True
        # Sleeve hub (test_sleevehub checks tongues and pins lie in the bore and openings):
        if a and b and a[0] in ("channel", "tongue") and b[0] in ("channel", "tongue") and a[1:3] == b[1:3]:
            return True      # one bent channel with its tongues
        if a and b and a[0] == "pin" and b[0] == "tongue" and b[1:3] == a[1:3]:
            return True      # the pin through its own tongue loops
        if a and b and a[0] == "tube" and b[0] in ("tongue", "pin") and b[1] == a[1]:
            return True      # inside the sleeve's bore and openings, cut in FreeCAD
    return False


def overlaps(parts, tol=1e-3):
    boxes = []
    for p in parts:
        xs, ys, zs = zip(*p.verts)
        boxes.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    order = sorted(range(len(parts)), key=lambda i: boxes[i][0])
    bad = []
    for ii, i in enumerate(order):
        bi = boxes[i]
        for j in order[ii + 1:]:
            bj = boxes[j]
            if bj[0] >= bi[1]:
                break
            if bi[3] <= bj[2] or bj[3] <= bi[2] or bi[5] <= bj[4] or bj[5] <= bi[4]:
                continue
            ta, tb = getattr(parts[i], "tag", None), getattr(parts[j], "tag", None)
            if allowed(ta, tb):
                continue
            c = fr.convex(parts[i].planes + parts[j].planes)
            if c is not None and c.volume > tol:
                bad.append((c.volume, ta, tb))
    return bad
