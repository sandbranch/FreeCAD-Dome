"""Clusters of dome houses: a passage between two domes (pure Python).

Each dome stays a whole geodesic shell. A passage joins two of them as two
half-wings, one from each dome along the line between their axes, meeting
on the plane square to that line halfway across the gap between their
floor outlines. Each half cuts its own opening, with headers, in its own
dome, exactly as a wing does, and is open at the meeting plane. Both halves
take the same profile (the domes' wing width, wall height and pitch), so
they meet flush.

Why halves and not one piece: the opening and its headers belong to each
dome's frame model, and FreeCAD objects must not depend on each other both
ways. The Link domes command writes each half into its dome from the two
placements; moving a dome and running it again updates both.
"""

import math

from .geodesic import build_dome
from .interior import floor_edge


def link(dome_a, place_a, dome_b, place_b, wall=140.0):
    """The two halves of a passage between dome A and dome B.

    dome_*: DomeParams. place_*: (x, y, z, rotation about z in degrees) of
    each dome's floor centre. Returns ((azimuth_a, reach_a), (azimuth_b,
    reach_b), gap, warnings): azimuths in each dome's own frame, in degrees;
    reaches from each axis to the meeting plane; the gap between the floor
    outlines along the line."""
    (xa, ya, za, ra), (xb, yb, zb, rb) = place_a, place_b
    warnings = []
    if abs(za - zb) > 1.0:
        warnings.append(f"the floors differ by {abs(za - zb):.0f} mm: a passage needs both on one level "
                        "(steps or a ramp are not modelled)")
    dx, dy = xb - xa, yb - ya
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        raise ValueError("the two domes stand on one axis")
    phi = math.degrees(math.atan2(dy, dx))
    az_a = (phi - ra) % 360.0
    az_b = (phi + 180.0 - rb) % 360.0
    ea = floor_edge(build_dome(dome_a), math.radians(az_a))
    eb = floor_edge(build_dome(dome_b), math.radians(az_b))
    gap = dist - ea - eb
    if gap < 2 * wall:
        warnings.append(f"the floor outlines are {gap:.0f} mm apart along the line: too close for a "
                        "passage (they need at least two wall thicknesses); move the domes apart")
    reach_a = ea + gap / 2
    return (az_a, reach_a), (az_b, dist - reach_a), gap, warnings
