# Loads in Sweden and Eurocode 5 values (researched 2026-12-09)

Facts gathered for the workbench's load and timber checks. Each has its
source; "not verified" where it could not be checked. Not legal advice.

## Which rules apply

BFS 2024:6 took effect on 1 July 2025 and repealed EKS (BFS 2011:10, last
amended by BFS 2019:1 and 2022:4); older rules could be used until 30 June
2026 (https://rinfo.boverket.se/BFS2024-6/pdf/BFS2024-6.pdf). Its general
advice (2 kap. 1 §) says the Eurocodes with their Swedish national annexes
meet the requirements (SS-EN 1991-1-3, 1991-1-4, 1995-1-1). Where neither
sets a value, the Eurocode's recommended value applies
(https://www.boverket.se/sv/PBL-kunskapsbanken/regler-om-byggande/barformaga-stadga-bestandighet/allmanna-krav/eurokoder/).
Not verified: whether new Swedish national annexes repeat the old EKS choices.

## Snow (BFS 2024:6, 4 kap. 27 to 31 §§)

- Sk = mu * Ct * Ce * S0. Ce at least 1.0 (the Eurocode's windswept 0.8 is
  not allowed). Ct: 1.0 when U <= 1.0 W/m2K (old EKS advice 5.2(8); BFS
  2024:6 sets none).
- S0 zones (Figure 4:2, new map by SMHI from 1961 to 2020 maxima at 1245
  stations): 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.5 kN/m2, valid to 1500
  m above sea level
  (https://www.boverket.se/sv/PBL-kunskapsbanken/regler-om-byggande/barformaga-stadga-bestandighet/laster/snolaster/).
- Boverket's free API: `GET https://api.boverket.se/klimatlast/v2/snolast?x-koord=<N>&y-koord=<E>`
  (SWEREF99 TM; also `/vindlast`); returns "värde"; rate limited; the
  printed map is the legal value. Queried 2026-12-09:

| Town | S0 kN/m2 | vb m/s |
| --- | --- | --- |
| Malmö | 1.0 | 27 |
| Göteborg | 1.5 | 27 |
| Stockholm | 1.5 | 23 |
| Uppsala | 1.5 | 22 |
| Östersund | 2.5 | 24 |
| Umeå | 3.0 | 24 |
| Kiruna | 3.5 | 23 |

- Shape coefficients (EN 1991-1-3:2003, read in a copy:
  https://www.phd.eng.br/wp-content/uploads/2015/12/en.1991.1.3.2003.pdf):
  - Pitched roofs, Table 5.2: mu1 = 0.8 for 0 to 30 degrees, 0.8(60 - a)/30
    for 30 to 60, 0 from 60.
  - Swedish duopitch (EKS 12 a §, Figures C-3a/b): windward 0.8 to 30
    degrees then to 0 at 60; leeward mu5 rises from 0.8 to about 1.1 at
    about 22.5 degrees (read from a graph), then to 0 at 60.
  - Cylindrical roofs, 5.3.5: mu = 0 where the local slope beta > 60
    degrees; else 0.2 + 10 h/b (h rise, b span), capped 2.0 (EKS 14 §: 1.6,
    or 2.0 with snow guards). Case (i): uniform 0.8 where beta <= 60.
    Case (ii), drifted: windward half a triangle peaking at 0.5 mu at ls/4,
    leeward half a triangle peaking at mu at 3 ls/4.
  - Domes: EN 1991-1-3 has no rule. ISO 4355:1998 5.4.5.5
    (https://www.oribco.com/data/doc/standards/ISO-4355.pdf): balanced load =
    the axisymmetric version of the arch load; drift = the arch drift along
    the plan diameter parallel to the wind, times (1 - a/r) (a: distance
    from that diameter, r: plan radius); partial loading "should always be
    considered" for domes (3.3); half of the balanced windward load movable
    for arches. Wind tunnel tests for large domes.
  - Workbench method (from the above): the cylindrical-roof mu with the
    dome's h/b on each section along the wind, drift tapered by (1 - a/r),
    and a half-dome partial case. Not verified: any Swedish dome rule.

## Load combinations (BFS 2024:6, 3 kap. 2, 6, 12 §§, Tables 3:1, 3:6)

- Safety class gamma_d: SK1 0.83, SK2 0.91, SK3 1.00.
- ULS, the worse of LK1: gamma_d 1.2 Gk + gamma_d 1.5 Qk,1 + gamma_d 1.5
  psi0 Qk,i, and LK2: gamma_d 1.35 Gk. Favourable G 1.0, favourable Q 0.
  EQU: 1.1 / 0.9 Gk, gamma_d 1.5 Q.

| | psi0 | psi1 | psi2 |
| --- | --- | --- | --- |
| Snow, zones 1 and 1.5 | 0.6 | 0.3 | 0.1 |
| Snow, zones 2 and 2.5 | 0.7 | 0.4 | 0.2 |
| Snow, zone 3 and up | 0.8 | 0.6 | 0.2 |
| Wind | 0.3 | 0.2 | 0 |

## Wind

- EN 1991-1-4 7.2.8, Figure 7.12: cpe,10 on domes, zones A (windward
  foot), B (crown), C (leeward foot), from f/d and h/d; constant along arcs
  square to the wind, linear between; ze = h + f
  (https://www.phd.eng.br/wp-content/uploads/2015/12/en.1991.1.4.2005.pdf).
  Read the curves from the figure itself before encoding.
- BFS 2024:6 37 to 39 §§: qpk(z) = [1 + 2 kp Iv(z)] [kr ln(z/z0) c0]^2 qb,
  kp = 3.0, kr = 0.19 (z0/0.05)^0.07, qb = 0.5 * 1.25 * vb^2; terrain 0 to IV,
  z0 = 0.003 / 0.01 / 0.05 / 0.3 / 1.0 m; vb 20 to 27 m/s (Figure 4:3).

## Timber, EN 1995-1-1 with EN 338:2016

Checked against Swedish Wood's "Design of timber structures Vol. 2" (2022)
(https://www.universityofgalway.ie/media/timberengineeringresearchgroup/Design-of-timber-structures_Volume2_Rules-and-formulas-according-to-Eurocode-5.pdf).

| MPa, kg/m3 | C24 | C30 |
| --- | --- | --- |
| fm,k | 24 | 30 |
| ft,0,k | 14.5 | 19 |
| fc,0,k | 21 | 24 |
| fc,90,k | 2.5 | 2.7 |
| fv,k | 4.0 | 4.0 |
| E0,mean | 11000 | 12000 |
| E0,05 | 7400 | 8000 |
| Gmean | 690 | 750 |
| rho_k | 350 | 380 |
| rho_mean | 420 | 460 |

(EN 338:2009 had ft,0,k 14 and 18.)

- kmod (solid timber, glulam, plywood): service classes 1 and 2: P 0.60, L
  0.70, M 0.80, S 0.90, I 1.10; class 3: 0.50, 0.55, 0.65, 0.70, 0.90.
- Durations (EKS Table G-2): snow medium term; wind short term as a
  companion, instantaneous when leading; self weight permanent. Not
  verified whether this carries into BFS 2024:6, which has no such table.
- gamma_M (BFS 2024:6 Table 3:14): solid timber 1.3, glulam and CLT 1.25,
  plywood, LVL and OSB 1.2, connections 1.3.
- Column buckling (6.3.2): lambda_rel = (lambda/pi) sqrt(fc,0,k/E0,05); k =
  0.5 [1 + beta_c (lambda_rel - 0.3) + lambda_rel^2], beta_c 0.2 solid, 0.1
  glulam and LVL; kc = 1 / (k + sqrt(k^2 - lambda_rel^2)); sigma_c,0,d / (kc
  fc,0,d) + sigma_m,y,d / fm,y,d + km sigma_m,z,d / fm,z,d <= 1, km 0.7
  rectangular; no reduction when lambda_rel <= 0.3; fd = kmod fk / gamma_M.
- Bolts (8.5.1.1, 8.2.3): My,Rk = 0.3 fu,k d^2.6; fh,0,k = 0.082 (1 - 0.01 d)
  rho_k; fh,alpha,k = fh,0,k / (k90 sin^2 a + cos^2 a), k90 = 1.35 + 0.015 d
  softwood. Thick plate: t >= d and hole tolerance < 0.1 d; thin: <= 0.5 d.
  Steel plate in the middle, double shear (8.11), per shear plane: min of
  fh,1,k t1 d; fh,1,k t1 d [sqrt(2 + 4 My,Rk / (fh,1,k d t1^2)) - 1] + Fax/4;
  2.3 sqrt(My,Rk fh,1,k d) + Fax/4. Thick steel plates outside (8.13): min
  of 0.5 fh,2,k t2 d; 2.3 sqrt(My,Rk fh,2,k d) + Fax/4. Rope effect at most
  25 % of the Johansen part for bolts. Row of n along the grain: nef =
  min(n, n^0.9 (a1/13d)^0.25).

## The Roskilde Domes (the hexagon pattern's built example)

H. Almegaard, "The Roskilde Domes 2011 and 2012", IASS 2013, read in full
(https://orbit.dtu.dk/files/102161881/IASS_2013_WG15_Almegaard_full_paper_1.pdf):

| | 2011 | 2012 |
| --- | --- | --- |
| Base diameter, inner / outer | 17.1 / 18.5 m | 21.2 / 22.4 m |
| Sphere radius, inner / outer | 11.3 / 11.9 m | 11.3 / 11.9 m |
| Height, inner / outer | 3.8 / 4.4 m | 7.2 / 7.8 m |

- Frequency 4 class II "hexagonation", a spherical cap; hexagonal and
  pentagonal openings.
- The edges carry the load: curved plywood box girders along the grid
  edges, CNC-cut 24 mm webs, flanges curved concentric with the sphere,
  ribs at most about 600 mm apart. Each ring of elements round an opening
  is a planar frame ("plate shell"); elements and joints need bending
  capacity about both axes. Lap joints, connection plates inside the
  flanges, one row of screws. Side panels non-structural. Elements sized to
  2440 x 1220 mm sheets.
- Supports: 2011 a ring beam acting as a chain; 2012 foot plates pinned to
  levelled gravel with tent stakes.
- Loads: self weight and wind (70 % seasonal factor), no snow (a summer
  structure). Buckling by proxies (a tripod of three elements; a hexagon
  frame under full load). No stress numbers given.
- designboom: 2012, 299 m2, 128 modules, 240 nodes, 24,000 screws.

The workbench's hexagon pattern (4V class II, radius 11.6 m, cut flat at
ring 4, the cut moved clear of the nodes) gives a 22.6 m base and 8.2 m height,
against 22.4 and 7.8 m outer.
