# New Zealand loads, and earthquakes elsewhere (researched 2026-12-09)

David asked: "What about NZ building code and earthquakes." Facts gathered so
the load module can offer New Zealand next to the Swedish rules in
`loads-and-eurocode5.md`, and an equivalent static earthquake check on the
dome truss. Each value has its source. Everything under "Not verified" at the
end could not be checked against a primary or official text. Not legal
advice; the building consent authority decides.

## New Zealand

### Which rules apply

- Building Code clause B1 Structure is met by an Acceptable Solution (B1/AS1),
  a Verification Method (B1/VM1), or an alternative solution.
- **B1/VM1 Second Edition**, effective 28 July 2025. The First Edition (as
  amended) can be used for consent applications submitted before 1 August
  2026 (Preface). Read in full:
  https://www.building.govt.nz/assets/Uploads/building-code-compliance/b-stability/b1-structure/asvm/b1-structure-vm1-second-edition.pdf
  (change table: .../building-code-updates/information-on-b1vm1-second-edition.pdf).
  B1/VM1 2.1.1.1 cites:
  - AS/NZS 1170.0:2002 with Amendments 1 to 5 (general principles);
  - AS/NZS 1170.1:2002 with Amendments 1 and 2 (permanent, imposed);
  - AS/NZS 1170.2:2011 with Amendments 1 to 5 (wind);
  - AS/NZS 1170.3:2003 with Amendment 1 (snow and ice);
  - NZS 1170.5:2004 (earthquake). CodeHub lists the cited document as
    "NZS 1170.5:2004 (Excl. A1)", cited by B1/VM1 Second Edition: the 2016
    Amendment 1 is not cited
    (https://codehub.building.govt.nz/resources/nzs-1170-52004-excl-a1).
- **Timber:** B1/VM1 3.3.1.1 still cites **NZS 3603:1993**, with actions from
  AS/NZS 1170 as modified, and machine stress grading to AS/NZS 1748 as
  modified by NZS 3622. NZS AS 1720.1:2022 is not cited by B1/VM1; using it
  is an alternative solution (B1/VM1 2.1.1.2: standards not referenced there
  "must be treated as an alternative solution").
- **B1/AS1 Second Edition** (effective 28 July 2025) cites NZS 3604:2011
  Timber-framed buildings (CodeHub listing,
  https://codehub.building.govt.nz/resources/b1as1-second-edition).
- B1/VM1 does not cover foundations (1.1.2.1: see B1/VM2).

**B1/VM1 modifications that matter for a dome** (Second Edition clause):

- 2.3.1.1: AS/NZS 1170.1 Table 3.2, "R2 Other roofs (i) Structural
  elements" becomes 0.25 kPa distributed, 1.1 kN concentrated.
- 2.4.1.1 and 2.5.1.1: local wind or snow information published by a
  territorial authority governs where it is more onerous.
- 2.5.2.1: regions N4 and N5, minimum ULS ground snow sg = 0.9 kPa.
- 2.6.1.1: where a special study gives a 500-year spectrum equivalent to
  Z under 0.08, a spectrum equivalent to at least Z = 0.10 may be used.
- 2.6.2.1: Canterbury earthquake region: minimum Z = 0.3; Christchurch
  0.22 becomes 0.3, Akaroa 0.16 becomes 0.3.
- 2.6.3.1: psi_E = 0.0 for roofs in the seismic weight.
- 2.6.4.1: time history analysis is not part of B1/VM1.
- 2.6.5.1: in NZS 1170.5 Clause 5.2.2.3 (modal method, SLS), equation 5.2(4)
  becomes Cd(T) = C(T) Sp / k_mu.

### Which standards are free to read (terms read, not guessed)

- MBIE funds free download of building standards cited in the Acceptable
  Solutions and Verification Methods. Standards NZ's page: "Sponsored
  standards do not include any standards for which copyrighted content
  prevents Standards New Zealand entering a sponsorship agreement, including
  joint Australian/New Zealand standards (AS/NZS)."
  (https://www.standards.govt.nz/get-standards/sponsored-standards/building-related-standards)
- The sponsored list (126 standards,
  https://www.standards.govt.nz/assets/documents/get-standards/list-of-building-related-sponsored-standards.pdf)
  includes **NZS 1170.5:2004** and **NZS 3604:2011** (also NZS 3602, 3605,
  3622, 3631, 3640). **NZS 3603 is not on it.** AS/NZS 1170.0 to 1170.3 are
  joint standards, so not sponsored.
- The sponsored PDF's own licence (printed in NZS 1170.5 as downloaded,
  "copyright license LN001498"): a single-user licence to read the PDF and
  print one copy; no saving, copying, transfer, derivative works or placing
  on a network. So: read it, cite clause numbers and the values below, but
  do not ship its text or tables in the repository. (The copy downloaded for
  this note was read and then deleted.)
- Public.Resource.Org has posted AS/NZS 1170.0:2002 (incorporating
  Amendments 1 to 5), AS/NZS 1170.2:2011 and the NZS 1170.5 commentary
  (Supp 1:2004) on archive.org, marked "By Authority of New Zealand
  Structure Verification Method B1/VM1":
  https://archive.org/details/as-nzs.1170.0.2002,
  https://archive.org/details/as-nzs.1170.2.2011,
  https://archive.org/details/nzs.1170.5.s1.2004. Read for this note. The
  1170.2 copy is the 2011 base text; Amendments 1 to 5 are not in it.
  AS/NZS 1170.3 was not found there.

### Importance levels and return periods (AS/NZS 1170.0, read)

Table 3.2 (NZ): IL1 low hazard (under 30 m2, farm buildings, fences); IL2
normal, including single family dwellings; IL3 crowds; IL4 post-disaster.

Table 3.3, design working life 50 years, annual probability of exceedance:

| IL | Wind ULS | Snow ULS | Earthquake ULS | SLS1 | SLS2 (IL4 only) |
| --- | --- | --- | --- | --- | --- |
| 1 | 1/100 | 1/50 | 1/100 | none | none |
| 2 | 1/500 | 1/150 | 1/500 | 1/25 | none |
| 3 | 1/1000 | 1/250 | 1/1000 | 1/25 | none |
| 4 | 1/2500 | 1/500 | 1/2500 | 1/25 | 1/500 |

(The table has rows for other working lives too: 6 months, 5, 25, 100
years. 3.4.2: SLS applies to IL2 to IL4.) A dome house is IL2.

### Earthquake: NZS 1170.5:2004, equivalent static method (read)

Clause numbers are NZS 1170.5:2004 without Amendment 1, the edition
B1/VM1 cites.

**Elastic site spectrum** (3.1.1):

    C(T) = Ch(T) Z R N(T,D),   with Z Ru not more than 0.7

**Spectral shape Ch(T)** (Table 3.1): the plateau, which covers a light
dome's short period (up to 0.4 s), is 1.89 on rock (A, B), 2.36 on shallow
soil (C) and 3.00 on deep or soft soil (D) and very soft soil (E); the
values fall beyond it. The table itself is not reproduced here: NZS 1170.5
is read under a licence that forbids copying it (below), so take the rest
from the standard (free from MBIE) or from its equations.

**Site subsoil class** (3.1.3): A strong rock (UCS over 50 MPa, Vs30 over
1500 m/s); B rock (1 to 50 MPa, Vs30 over 360 m/s); C shallow soil (low
amplitude site period up to 0.6 s, or soil depths within Table 3.2); D deep
or soft soil (period over 0.6 s, or deeper than Table 3.2); E very soft
(more than 10 m of soil with su under 12.5 kPa, SPT N under 6, or Vs 150 m/s
or less).

**Hazard factor Z** (3.1.4, Table 3.3): not less than 0.13. Values:

| Place | Z | Note |
| --- | --- | --- |
| Auckland | 0.13 | |
| Hamilton | 0.16 | |
| Wellington | 0.40 | D = 0 to 8 km from the Wellington fault |
| Christchurch | 0.30 | 0.22 in the standard; 0.30 by B1/VM1 2.6.2.1 |
| Dunedin | 0.13 | |
| Queenstown | 0.32 | |
| Wanaka | 0.30 | |
| Invercargill | 0.17 | |
| Napier | 0.38 | |
| Nelson | 0.27 | |
| Otira, Arthurs Pass | 0.60 | the highest listed |

Read in NZS 1170.5 Table 3.3; MBIE's table
(https://www.building.govt.nz/managing-buildings/managing-earthquake-prone-buildings/how-the-earthquake-prone-building-system-works/z-values-seismic-risk,
read through the Wayback Machine because the site refuses scripts) gives
the same values "incorporating Amendment No 1", with Christchurch 0.30 and
Kaitaia and Whangarei 0.10 (0.13 in the 2004 text: Amendment 1 lowered the
northern values; B1/VM1 does not cite it).

**Return period factor R** (3.1.5, Table 3.5): 1/2500: 1.8; 1/2000: 1.7;
1/1000: 1.3; 1/500: 1.0; 1/250: 0.75; 1/100: 0.5; 1/50: 0.35; 1/25: 0.25;
1/20: 0.20. So IL2: Ru = 1.0, Rs = 0.25.

**Near-fault factor N(T,D)** (3.1.6): 1.0 for annual probability 1/250 or
more, and for D over 20 km. Nmax(T) is 1.0 up to T = 1.5 s (Table 3.7: 2 s
1.12, 3 s 1.36, 4 s 1.60, 5 s 1.72). A stiff dome has T1 well under 1.5 s, so
N = 1 everywhere for it.

**Period** (4.1.2): Rayleigh, T1 = 2 pi sqrt( sum(Wi di^2) / (g sum(Fi di)) ),
or an equivalent method. The 2004 standard gives no empirical formula;
the commentary (C4.1.2.2, from EC8) suggests T1 = 1.25 kt hn^0.75 for ULS
(kt 0.075 concrete frames, 0.11 steel frames, 0.06 eccentrically braced; the
"all other" value is illegible in the scanned commentary).

**Seismic weight** (4.2): Wi = Gi + sum psi_E Qi; psi_E = 0.6 storage, 0.3
all other; B1/VM1 adds psi_E = 0.0 for roofs. Roof Qi includes 1.0 kPa ice
where AS/NZS 1170.3 requires it. Snow is not in the seismic weight.

**Ductility mu** (2.2, 4.3): brittle mu = 1.0; nominally ductile
1.0 < mu <= 1.25; limited ductility 1.25 < mu < 3.0; ductile up to 6.0. mu
must come from the material standard (2.3.2); without one, by special
study. SLS1: 1.0 <= mu <= 1.25.

**Structural performance factor Sp** (4.4.2): 0.7, except Sp = 1.3 - 0.3 mu
when 1.0 < mu < 2.0 (so 0.925 at mu = 1.25). 4.4.1: Sp = 1.0 for sliding
and toppling. 4.4.4: SLS Sp = 0.7. (Read literally the 2004 text gives 0.7
at mu = 1.0 exactly; TS 1170.5's draft says 1.0 <= mu, and the timber
guide below tabulates Sp = 1.00 at mu = 1. Use 1.0 at mu = 1.)

**Design action coefficient, ULS** (5.2.1.1):

    Cd(T1) = C(T1) Sp / k_mu,  not less than (Z/20 + 0.02) Ru and not less than 0.03 Ru
    soils A to D:  k_mu = mu for T1 >= 0.7 s;  (mu - 1) T1/0.7 + 1 for T1 < 0.7 s
    soil E:        k_mu = mu for T1 >= 1 s or mu < 1.5;  (mu - 1.5) T1 + 1.5 otherwise
    T1 not taken less than 0.4 s when computing k_mu.

SLS (5.2.1.2): same with Rs, Sp = 0.7, mu per 4.3.2.

**When the method may be used** (6.1.3.1): height under 10 m, or T1 under
0.4 s, or regular and T1 under 2.0 s. A dome house meets the first two.

**Base shear and distribution** (6.2.1):

    V  = Cd(T1) Wt
    Fi = Ft + 0.92 V Wi hi / sum(Wi hi),   Ft = 0.08 V at the top level, 0 elsewhere

Accidental eccentricity (5.3.2): plus or minus 0.1 times the plan dimension
at right angles to the load.

**Direction** (5.3.1): nominally ductile and brittle structures (mu up to
1.25): 100 % in one direction plus 30 % at right angles; resisting systems
not on two perpendicular axes (a dome): apply the set in enough directions
to find the worst member. Ductile: each direction separately.

**Vertical** (3.2, 5.4): Cv(T) = 0.7 C(T) using the modal Ch values;
Cvd = Cv(Tv) Sp with Tv = 0 for the structure as a whole, required only
where 6.4.1 (time history) calls for it; elements and parts via 8.4.2. So
the equivalent static method has no whole-structure vertical case.

**Worked coefficients** (IL2, Ru = 1, T1 < 0.4 s, Cd before the minimum,
which is 0.03 to 0.04 here; computed for this note):

| Site | C(T1) | mu 1.0 | mu 1.25 | mu 2.0 | mu 3.0 |
| --- | --- | --- | --- | --- | --- |
| Auckland, class C | 0.307 | 0.307 | 0.248 | 0.137 | 0.100 |
| Dunedin, class C | 0.307 | 0.307 | 0.248 | 0.137 | 0.100 |
| Queenstown, class C | 0.755 | 0.755 | 0.611 | 0.336 | 0.247 |
| Christchurch, class D | 0.900 | 0.900 | 0.728 | 0.401 | 0.294 |
| Wellington, class D | 1.200 | 1.200 | 0.971 | 0.535 | 0.392 |

(k_mu at T1 = 0.4: 1.143 for mu 1.25, 1.571 for mu 2, 2.143 for mu 3.)
A nominally ductile timber dome in Wellington on soft soil is designed for
about its own weight sideways. Swedish snow of 2 kPa on a dome is a vertical
load of the same order; the earthquake is horizontal, so the struts it
loads are different ones.

**Timber mu and Sp.** NZS 1170.5 leaves mu to the material standard.
Timber Unlimited's note on NZS AS 1720.1:2022
(https://cms.timberunlimited.co.nz/assets/Resources/Capacity_Tech-Note_final.pdf)
tabulates Sp and k_mu for mu 1 to 3 from NZS 1170.5 4.4 and says NZS AS
1720.1 leaves Sp unchanged; it treats "elastic, nominally and limited
ductile" timber structures and capacity design with an overstrength factor
of 1.6 on ductile connections. The mu values NZS 3603 assigns to timber
systems were not found (NZS 3603 is not free; see Not verified). The
commentary (C2.2.4) names "glue laminated timber structures without nailed
joints" as an example of brittle (mu = 1).

### The NSHM 2022 and TS 1170.5:2025

- The 2022 National Seismic Hazard Model raised the hazard in much of the
  country. Standards NZ published **TS 1170.5:2025** on 11 December 2025
  (Engineering NZ,
  https://www.engineeringnz.org/news-insights/new-technical-specifications-for-seismic-design/):
  "available for use now as an Alternative Solution pathway"; NZS 1170.5:2004
  stays the cited standard; no date for citing it was given.
- What changes (read in the public draft DZ TS 1170.5:2024,
  https://consultations.standards.govt.nz/draft-standards/ts1170-5-public-consultation/user_uploads/20240215-ts-1170.5---public-comment-draft_v2.pdf,
  and the NZSEE overview, Bulletin of NZSEE, article 1695,
  https://bulletin.nzsee.org.nz/article/view/1695):
  C(T) = Sa(T) N(T,D), Sa from a site-and-location table (PGA, Sa,s, Tc, Td
  = 3 s) instead of Ch(T) Z R; site classes I to VII by Vs30 instead of A to
  E; k_mu = mu for all site classes (draft 5.2.1.1); Sa(T) = Sa,s from 0 to
  0.1 s for the equivalent static method. Seismic weight, Sp, and the
  0.08 V / 0.92 V distribution are as in 2004 (draft 4.2, 4.4, 6.2.1.3).
- For the workbench: offer the 2004 method (cited) first; TS 1170.5 later as
  an option, with its location table.

### NZS 3604 and a dome

- NZS 3604:2011 (cited by B1/AS1) is for light timber frame buildings not
  needing specific design. Scope as reported by MBIE and the search
  summaries: up to 10 m high, two storeys plus one in the roof space, roof
  planes not steeper than 60 degrees, on good ground (not read in the
  standard itself; see Not verified).
- Bracing: demand from tables per m2 of floor for earthquake and per m of
  wall for wind, against wall bracing elements rated in bracing units.
  BRANZ SR168 (Shelton 2007, The Engineering Basis of NZS 3604,
  https://d39d3mj7qio96p.cloudfront.net/media/documents/SR168_Engineering_basis_of_NZS3604.pdf):
  100 BU is a 2.4 m square plasterboard, weatherboard, diagonally braced wall
  (about 5 kN), so **1 kN = 20 BU**; the earthquake demand of the 1999
  edition came from a base shear coefficient of 0.3 (NZS 4203, mu 3.5,
  T1 < 0.45 s, intermediate soil, Sp 0.67) times the zone factor.
- **A dome does not fit NZS 3604.** It assumes stud walls, rafters and
  floor diaphragms with bracing lines; a geodesic shell has no wall lines,
  its roof planes run past 60 degrees near the base, and its members and
  joints are not in its tables. A dome is "specific design" under B1/VM1
  (or an alternative solution); NZS 3604 can still serve the parts that are
  ordinary (a timber floor, a conventional wing).

### Snow: AS/NZS 1170.3 (in brief)

- B1/VM1 cites AS/NZS 1170.3:2003 with Amendment 1. The text was not
  obtained (joint standard, not sponsored, not on archive.org).
- Verified pieces only:
  - MBIE (https://www.building.govt.nz/building-code-compliance/b-stability/b1-structure/minimum-ground-snow-loads-clarified,
    via the Wayback Machine): sub-alpine ground snow sg is calculated from
    Clause 5.4.3 with a probability factor kp; for IL2 ULS (1/150) kp =
    1.25; for SLS (1/25) kp = 0.84, interpolated between 1/20 and 1/50.
  - B1/VM1 2.5.2.1: N4 and N5 ULS minimum sg 0.9 kPa (introduced after the
    June 2006 snow storm exceeded design loads at low altitude).
  - AS/NZS 1170.0 4.2.3(a): in combinations, Su = the ULS snow action from
    AS/NZS 1170.3 (the probability factor carries the safety, no 1.5).
- NZ snow regions are N1 to N5 plus alpine; formulas seen only in
  search-result fragments (see Not verified).

### Wind: AS/NZS 1170.2:2011 (in brief, read in the base 2011 text)

- Site wind speed (2.2): V_sit,beta = V_R Md (Mz,cat Ms Mt). Design pressure
  (2.4.1): p = 0.5 rho_air (V_des,theta)^2 C_fig C_dyn, rho_air = 1.2 kg/m3.
- NZ regions (Figure 3.1(B)): A6 (north of about 37 S, Auckland), A7 (rest),
  W (around Wellington). Regional speeds (Table 3.1), m/s:

| R (years) | 25 | 50 | 100 | 500 | 1000 | 2500 |
| --- | --- | --- | --- | --- | --- | --- |
| Region A | 37 | 39 | 41 | 45 | 46 | 48 |
| Region W | 43 | 45 | 47 | 51 | 53 | 55 |

  Formula for R >= 5 years: A: V_R = 67 - 41 R^-0.1; W: V_R = 104 - 70
  R^-0.045 (checked: R = 500 gives 45.0 and 51.1).
- Direction multipliers Md for A6, A7 and W are in Table 3.2 (0.80 to
  1.00).
- NZ sites over 500 m (4.4.1(a)): Mt = Mh Mlee (1 + 0.00015 E), E the
  elevation in m; Mlee for NZ lee zones (4.4.3).
- **Curved roofs and domes, Appendix C3 (informative):** "For external
  pressure coefficients (Cp,e) of curved, arched or domed roofs with profiles
  approximating a circular arc, wind directions normal to the axis of the
  roof shall be obtained from Table C3." Table C3 (h average roof height, r
  rise, d span; windward quarter U, centre half T, leeward quarter D):

| r/d | U | T | D |
| --- | --- | --- | --- |
| 0.18 | (0.3 - 0.4 h/r) or 0.0 | -(0.55 + 0.2 h/r) | -(0.25 + 0.2 h/r) or 0.0 |
| 0.5 | (0.5 - 0.4 h/r) or 0.0 | -(0.55 + 0.2 h/r) | -(0.1 + 0.2 h/r) or 0.0 |

  Interpolate on r/d; for h/r > 2 use h/r = 2; for r/d < 0.18 use Table
  5.3(A). For arched roofs multiply by (b/d)^0.25, at least 1. These are for
  arches (a 2D profile); for a dome they are a strip-wise approximation, not
  a dome table. Appendix C5 (bins, silos, tanks) gives roof Cp,e of -0.8
  (zone A) and -0.5 (zone B) for conical and "domed" roofs of circular bins
  (Figure C7: domed means average slope up to 10 degrees, too flat for a
  dome house). AS/NZS 1170.2 has no proper sphere or dome table.

### Load combinations (AS/NZS 1170.0, read)

4.2.2 Strength (ULS):

    1.35G
    1.2G + 1.5Q
    1.2G + 1.5 psi_l Q
    1.2G + Wu + psi_c Q
    0.9G + Wu
    G + Eu + psi_E Q
    1.2G + Su + psi_c Q        (Su: snow per AS/NZS 1170.3, 4.2.3)

Table 4.1, distributed Q: residential floors psi_s 0.7, psi_l 0.4, psi_c
0.4, psi_E 0.3; roofs not used as floors psi_s 0.7, psi_l 0.0, psi_c 0.0,
psi_E 0.0. Stability (4.2.1): stabilising 0.9G. B1/VM1 2.2.1.1 adds that
these factors assume a coefficient of variation of G of about 10 %.

### Timber capacity: phi and k1

- B1/VM1 cites NZS 3603:1993 (not sponsored, not read). BRANZ SR168 (above)
  used, for NZS 3604 member derivations to NZS 3603: phi = 0.8 for member
  capacity; k1 = 0.6 for 1.4G, 0.8 for 1.2G + 1.6Q, 1.0 for the wind cases
  (1.2G + Qu + Wu, 0.9G + Wu). Those are the NZS 4203 era combinations.
- The k1 for earthquake and for snow in NZS 3603, and phi and k1 in NZS AS
  1720.1:2022, were not read (Not verified).

## Earthquake elsewhere, briefly

### Japan: Building Standard Law

- Enforcement Order Article 88 (read on e-Gov,
  https://laws.e-gov.go.jp/api/1/lawdata/325CO0000000338): storey shear
  coefficient

      Ci = Z Rt Ai C0

  applied to the weight above that height (G + live, plus snow in
  designated heavy-snow regions). C0 at least 0.2 (88-2); at least 0.3 for
  wooden buildings on very soft ground designated by the authority (unless
  they meet 46-2-1); at least 1.0 when checking the required ultimate
  horizontal strength (88-3, Art. 82-3).
- MLIT Notice S55 No. 1793 (as amended to 2007; MLIT PDF
  https://www.mlit.go.jp/notice/noticedata/pdf/201703/00006623.pdf, read):
  - Z = 1.0 in most of Japan; 0.9 and 0.8 in listed regions (much of
    Hokkaido, the Japan Sea side, Shikoku, Kyushu); 0.7 in Okinawa.
  - Rt: T < Tc: 1; Tc <= T < 2Tc: 1 - 0.2 (T/Tc - 1)^2; 2Tc <= T: 1.6 Tc/T.
    T = h (0.02 + 0.01 alpha), h the height in m, alpha the share of the
    height in wood or steel storeys. Tc = 0.4 s (ground type 1, rock), 0.6 s
    (type 2), 0.8 s (type 3, soft alluvium).
  - Ai = 1 + (1/sqrt(alpha_i) - alpha_i) 2T/(1 + 3T), alpha_i the weight
    above level i over the total.
  - For a dome house: h about 8 m, alpha = 1, T = 0.24 s, so Rt = 1, and
    Ai = 1 at the base: base shear 0.2 W at allowable stress (Z = 1).
- **Which route** (Building Standard Law Art. 20, current text on e-Gov,
  https://laws.e-gov.go.jp/api/1/lawdata/325AC0000000201): wooden buildings
  of 3 or more storeys or over 300 m2 need structural calculation
  (allowable stress at least); 4 storeys or over 16 m need more. Smaller
  wooden buildings may follow the prescriptive rules, including the wall
  quantity rule (kabe-ryo, Enforcement Order Art. 46). Art. 46-1 is for
  buildings whose walls, columns and beams are wooden frames; 46-4 now
  refers to MLIT-set methods. MLIT revised the wall quantity rule from 1
  April 2025: required wall length per floor area by formula from the
  actual loads instead of the old light-roof and heavy-roof table, and the
  review exemption (yon-go tokurei) narrowed: wooden buildings of two
  storeys or over 200 m2 now get their structure reviewed (MLIT summary,
  https://www.mlit.go.jp/jutakukentiku/build/jutakukentiku_house_tk_000166.html;
  formula values not read).
- **How the dome house type was approved** (maker's history page,
  https://www.bess-dome.com/history.html, read): the dome method "did not
  fit any item of the law as it was"; Minister's approval under Building
  Standard Law Art. 38 in 1990; in 1993 the only "general approval" for a
  dome method in Japan; Art. 38 was abolished in 2000 and the law changed
  again in 2007; the current dome was developed with Arup and its seismic
  structure verified by the **ultimate horizontal strength calculation**
  (hoyu suihei tairyoku keisan, the route used for buildings), eight
  patents filed. So it does not go through kabe-ryo.

### Canada: NBC 2020, 4.1.8.11 (read in Ontario's 2024 Part 4, which is the NBC 2020 text)

    V = S(Ta) Mv IE W / (Rd Ro)

with lower limits S(4.0) (walls) or S(2.0) (frames and other) and, for Rd >=
1.5 on sites other than XF, an upper limit of the larger of (2/3) S(0.2) IE W
/ (Rd Ro) and S(0.5) IE W / (Rd Ro). Ta = 0.05 hn^(3/4) for shear walls and
other structures. Ft = 0.07 Ta V (zero when Ta <= 0.7 s); Fx = (V - Ft) Wx
hx / sum(Wi hi). IE: low 0.8, normal 1.0, high 1.3, post-disaster 1.5.
Table 4.1.8.9, timber (CSA O86):

| SFRS | Rd | Ro |
| --- | --- | --- |
| Nailed shear walls, wood-based panel | 3.0 | 1.7 |
| Wood-based and gypsum panels in combination | 2.0 | 1.7 |
| CLT shear walls, moderately ductile | 2.0 | 1.5 |
| CLT shear walls, limited ductility | 1.0 | 1.3 |
| Braced or moment frames, ductile connections, moderately ductile | 2.0 | 1.5 |
| Same, limited ductility | 1.5 | 1.5 |
| Other wood or gypsum SFRS | 1.0 | 1.0 (15 m limit in SC1 and SC2, not permitted in SC3 and SC4) |

A geodesic shell is not a listed system; "other" (Rd Ro = 1.0) applies
unless equivalence is shown (4.1.8.9.(5)). Reference value: NBC 2020 Table
C-3 (Part 9 use, same as NBC 2015): Vancouver (City Hall) Sa(0.2) = 0.848
(read in the NBC 2020 PDF). Part 4 values come from NRC's online seismic
hazard tool (not queried).

### USA, Alaska: ASCE 7

- Cs = SDS / (R / Ie), V = Cs W (ASCE 7 12.8.1; the upper and lower
  bounds on Cs and the equation numbers were not read).
- Light-frame (wood) walls sheathed with wood structural panels, bearing
  wall system: R = 6.5, Omega0 = 3.0 (2.5 with flexible diaphragms), height
  limit 65 ft in SDC D (WoodWorks design example to ASCE 7-22,
  https://www.woodworks.org/wp-content/uploads/design_example_Five_Story_Light-Frame_Wood_Structure_Over-Podium_10.2025.pdf).
  A dome is not that system either.
- Anchorage (61.2181 N, 149.9003 W), USGS web service, risk category II,
  site class D (queried 2026-12-09,
  https://earthquake.usgs.gov/ws/building-codes/asce7-22/calculate?latitude=61.2181&longitude=-149.9003&riskCategory=II&siteClass=D&title=x):
  ASCE 7-22: Ss 1.5, S1 0.65, SDS 1.08, SD1 1.23, SDC D. ASCE 7-16: SDS
  1.0 (S1 0.676; site class D there needs a site-specific study for SD1).
  So with R = 6.5, Ie = 1: Cs about 0.17; with an unlisted system at R
  around 1.5 to 2 it would be 0.5 to 0.7. Anchorage enforces the 2024 IBC
  (see `snow-canada-alaska.md`), which references ASCE 7-22.

### Sweden: Eurocode 8 not applied

Boverket's EKS guidance (2026,
https://www.boverket.se/globalassets/publikationer/dokument/2026/boverkets-konstruktionsregler-eks---vagledning-fran-pbl-kunskapsbanken.pdf):
"Eurokoder som inte omfattas är eurokod 8 dimensionering av bärverk
avseende jordbävning ... Jordbävning är inte relevant för svenska
förhållanden." BFS 2024:6 (read) does not mention earthquakes or EN 1998.
No seismic check is needed for a Swedish dome.

## What is published on geodesic domes in earthquakes

- Pilarska D, Maleska T (2021). Numerical Analysis of Steel Geodesic Dome
  under Seismic Excitations. Materials 14: 4493,
  doi:10.3390/ma14164493. Two steel geodesic domes (octahedron-based,
  Fulinski subdivisions), time history analysis under four records;
  displacements, axial forces, accelerations. Abstract read (Europe PMC);
  the full text was not reachable.
- Takeuchi and co-workers, AIJ (J. Struct. Constr. Eng., Vol. 81 No. 727,
  2016, pp. 1467 to 1477,
  https://www.jstage.jst.go.jp/article/aijs/81/727/81_1467/_article/-char/en):
  raised lattice shell roofs respond vertically to horizontal shaking
  (coupled, antisymmetric); a simple evaluation for spherical domes and
  cylindrical roofs by amplification factors and equivalent static loads.
  Abstract only.
- Nakazawa, Kato, Takeuchi, IASS state of the art of seismic response
  evaluation for metal roof structures
  (https://riunet.upv.es/bitstream/10251/48932/3/): lattice domes "are
  subjected to large asymmetric vertical accelerations even under
  horizontal earthquake motions". Search snippet only.
- Single-layer reticulated (steel) domes: shake-table and fragility work
  exists (e.g. Bulletin of Earthquake Engineering 2022, with and without 3D
  isolation bearings; ResearchGate listings). Long-span steel roofs; little
  of it transfers to a light timber house.
- Nothing found from a primary source on a timber geodesic dome house in
  an earthquake. A University of Southern Queensland thesis is said (search
  summary) to report a 7.3 m wooden-framed dome tested on a shake table
  without damage; the PDF did not load (Not verified).
- What follows for the check: a dome house is light and stiff, T1 well
  under 0.4 s, so it sits on the spectrum plateau and the base shear is
  simply Cd times its weight. The open question is the vertical response of
  the shell to horizontal shaking, which the equivalent static method does
  not capture; the AIJ work above is the lead for that.

## For the workbench

An equivalent static earthquake check on the dome truss (`analysis.py`)
needs:

**Inputs**

- Code choice: NZS 1170.5:2004 (with B1/VM1's changes), later TS 1170.5,
  NBC 2020, ASCE 7, Japan Art. 88. Sweden: none.
- Site: Z (table by place, with B1/VM1's Canterbury minimum), site subsoil
  class A to E, distance D to a listed fault (only matters for T over
  1.5 s).
- Importance level (default 2), giving Ru (1.0) and Rs (0.25).
- mu and Sp: default mu = 1.0 or 1.25 (nominally ductile) until a timber
  source gives more; Sp from 4.4.2.
- Seismic weight per hub: self weight of struts, hubs and panels, the
  covering (kN/m2 of shell, as `LoadSpec.covering`), loft and floor dead
  load, plus psi_E Q on floors (0.3) and none on the roof; ice 1.0 kPa
  only where AS/NZS 1170.3 requires it.
- T1: Rayleigh from the truss itself (apply Fi, solve, take di), or assume
  under 0.4 s and use the plateau; the check should compute it, since the
  truss solve is already there.

**Procedure**

1. Wt = sum of hub weights; hub heights hi above the base.
2. C(T1) from Ch(T1) Z R N; Cd = C Sp / k_mu, not below (Z/20 + 0.02) Ru
   and 0.03 Ru.
3. V = Cd Wt; hub forces Fi = 0.92 V Wi hi / sum(Wi hi), plus 0.08 V at the
   top (apex hub, or spread over the top ring). (Treating each hub as a
   "level" is a choice; the standard's levels are floors.)
4. Apply horizontally in several directions (a dome has no principal axes:
   at least the symmetry directions, as the snow drift does), with 100 %
   plus 30 % at right angles for nominally ductile, and the accidental
   eccentricity as a torque (0.1 times the plan width).
5. Combine G + Eu + psi_E Q (load factor 1.0 on G), solve, check each strut
   as in the snow check; also 0.9G + Eu for uplift at the base hubs.
6. Check sliding and overturning with Sp = 1.0.

**Outputs**

- T1, Cd, V and V/Wt; per hub Fi; per strut force and utilisation in the
  earthquake cases; base hub reactions (shear and uplift: anchorage design
  input); top displacement and, from it, drift (Section 7 limits, not read
  for this note).
- A report line saying what is not covered: the vertical response of the
  shell, connections and their ductility, diaphragm action of the floor
  and loft, and that mu for a geodesic timber shell is an assumption.

## Not verified

- AS/NZS 1170.3:2003 text: the N1 to N5 ground snow formulas (search
  fragments suggested sg = kp [a (h0 - b)/1000] forms with altitude
  ranges, e.g. N1 400 to 1200 m), the roof formula and its exposure and
  shape coefficients, and whether it has curved-roof or dome coefficients.
- AS/NZS 1170.2 Amendments 1 to 5 (cited by B1/VM1): whether they changed
  Table 3.1, Table 3.2 or Appendix C3. Only the 2011 base text was read.
- NZS 3603:1993: k1 for earthquake and snow, phi for connections, and the
  mu it assigns to timber systems (nailed plywood walls and so on).
- NZS AS 1720.1:2022: its k1 table, phi values, and its NZ seismic
  provisions; whether it is free (it is an "NZS AS" adoption; the sponsored
  list does not include it).
- NZS 3604:2011 itself: not read (the direct PDF link failed and the
  download needs an account). Its scope limits above are from MBIE and
  search summaries; its earthquake zones and soil multipliers, and the
  basis of its 2011 earthquake demand (whether NZS 1170.5 with mu 3.5),
  were not checked.
- NZS 1170.5 Amendment 1 (2016) in detail: only that it lowered Z in
  Northland (MBIE's table) is known; it is not cited.
- The empirical kt for "all other" structures in the 1170.5 commentary
  (illegible in the scan; EC8's value is 0.05).
- ASCE 7 Cs bounds and equation numbers in ASCE 7-22.
- NBC 2020 Part 4 Sa values for Vancouver (from the hazard tool); only the
  Part 9 Table C-3 value was read.
- Japan: the 2025 wall quantity formula and its coefficients; whether
  MLIT Notice 1793 (Z map) was amended after 2007; the Ds values for wood
  used with C0 = 1.0.
- The USQ thesis's report of a 7.3 m timber dome on a shake table (source,
  year, loads, outcome).
- Whether TS 1170.5:2025 as published differs from the 2024 draft on the
  points listed above.
