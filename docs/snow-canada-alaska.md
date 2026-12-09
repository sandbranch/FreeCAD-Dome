# Snow loads for Canada and Alaska (researched 2026-12-09)

Facts gathered so the load module can offer Canadian and Alaskan snow next
to the Swedish rules in `loads-and-eurocode5.md`. Each value has its source.
Everything under "Not verified" at the end could not be checked against a
primary or official text. Not legal advice; the local authority having
jurisdiction decides.

Units: 1 psf = 0.04788 kPa (kN/m2); 1 pcf = 0.1571 kN/m3.

## Canada

### Which rules apply

- The National Building Code of Canada (NBC) is a model code; provinces
  and territories adopt it, with or without changes.
- **NBC 2025** (sixteenth edition, published by NRC, developed by the
  Canadian Board for Harmonized Construction Codes) is out. Free PDF,
  catalogue NR24-28/2025E-PDF:
  https://publications.gc.ca/site/eng/9.950265/publication.html
  (PDF: https://publications.gc.ca/collections/collection_2026/cnrc-nrc/NR24-28-2025-eng.pdf).
  Read in full for this note. It changes snow loads a lot (below).
- **NBC 2020** (fifteenth edition), free PDF NR24-28/2020E-PDF:
  https://publications.gc.ca/collections/collection_2022/cnrc-nrc/NR24-28-2020-eng.pdf.
  Read in full for this note.
- Provincial codes in force on 2026-12-09, as far as checked:
  - Ontario: the 2024 Building Code (O. Reg. 163/24). Its Part 4 text,
    read in the official compendium
    (https://www.ontario.ca/document/2024-building-code-compendium/part-4-structural-design),
    is the NBC 2020 snow text word for word (1-in-50 Ss, Cw 0.75 or 0.5,
    SLS Is 0.9, arch and dome rules identical).
  - British Columbia: BC Building Code 2024, in effect 8 March 2024
    (https://news.gov.bc.ca/releases/2025HMA0011-000183). That it follows
    NBC 2020 in Part 4 is not verified.
  - Quebec: NRC publishes "Code de construction du Québec, Chapitre I,
    Bâtiment, et Code national du bâtiment, Canada 2020 (modifié)"
    (https://nrc.canada.ca/en/certifications-evaluations-standards/codes-canada/codes-canada-publications/quebec-construction-code-chapter-i-building-national-building-code-canada-2020-amended);
    its date in force is not verified (a Gazette text refers to buildings
    built under it since 17 April 2025).
  - Yukon: a search summary of yukon.ca says the territory enforces NBC 2020
    and postponed NBC 2025 to 22 June 2027; yukon.ca refused the fetch, so
    not verified.
  - No province or territory was found to have NBC 2025 in force yet.
- So the workbench needs both: NBC 2020 (what is enforced) and NBC 2025
  (what comes next). They differ in return period, load factor, Cw and the
  drift factor.

### NBC 2020, Division B, Article 4.1.6.2: specified snow load

Read in the NBC 2020 PDF, pages 4-15 and 4-16 (Division B).

    S = Is [ Ss (Cb Cw Cs Ca) + Sr ]

- Ss: 1-in-50-year ground snow load, kPa (Appendix C, Table C-2).
- Sr: 1-in-50-year associated rain load, kPa, not greater than
  Ss (Cb Cw Cs Ca).
- Is, Table 4.1.6.2.-A (importance category from Table 4.1.2.1):

| Importance category | Is ULS | Is SLS |
| --- | --- | --- |
| Low | 0.8 | 0.9 |
| Normal | 1.0 | 0.9 |
| High | 1.15 | 0.9 |
| Post-disaster | 1.25 | 0.9 |

- Cb, Sentence (2): 0.8 for lc <= 70/Cw^2; otherwise
  `Cb = (1/Cw) [1 - (1 - 0.8 Cw) exp(-(lc Cw^2 - 70)/100)]`, or Table
  4.1.6.2.-B; lc = 2w - w^2/l (w, l: smaller and larger plan dimensions,
  m). Cb = 1.0 for any roof whose mean height above grade is less than
  1 + Ss/gamma m. A dome house of 8 to 11 m plan has lc about 8 to 11 m,
  so Cb = 0.8, unless its mean roof height is that low.
- Cw, Sentences (3) and (4): 1.0; for Low and Normal importance only, 0.75
  in rural areas or 0.5 for exposed areas north of the treeline, when the
  building is exposed on all sides over open terrain and will stay so, the
  roof area has no significant obstructions within 10 times
  (obstruction height - Cb Cw Ss/gamma), and no drifting from adjacent
  surfaces is involved.
- Cs, Sentence (5), roofs in general: 1.0 for slope a <= 30 degrees,
  (70 - a)/40 for 30 < a <= 70, 0 above 70.
- Cs, Sentence (6), unobstructed slippery roofs where snow and ice can
  slide off completely: 1.0 for a <= 15, (60 - a)/45 for 15 < a <= 60, 0
  above 60.
- Sentence (7): Cs = 1.0 with accumulation factors for increased loads,
  unless the Subsection says otherwise (for arches and domes it does: see
  4.1.6.10.(8) below).
- Ca, Sentence (8): 1.0 (uniform case), other values for drifts (4.1.6.5
  to 4.1.6.8), gable, arch, curved roofs and domes (4.1.6.9, 4.1.6.10),
  sliding (4.1.6.11), valleys (4.1.6.12) and meltwater.
- Sentence (9): shapes not covered get Ca from field observations, special
  analyses, model tests or a combination.

### NBC 2025, Article 4.1.6.2: what changed

Read in the NBC 2025 PDF, pages 4-15 and 4-16.

    S = IS [ Ss (Cb Cw Cs Ca CT) + Sr ]

- Ss and Sr are now **1-in-1000 annual probability** values (Table C-2
  gives both 1/50 and 1/1000 columns). Sr is capped at Ss(Cb Cw Cs Ca CT).
- Table 4.1.6.2: IS ULS unchanged (0.8, 1, 1.15, 1.25); **IS SLS = 0.6**
  for every category (was 0.9).
- Cb: 0.8 for lc <= 70, otherwise `Cb = 1 - 0.2 exp(-(lc - 70)/100)`
  (Cw dropped from the formula); 1 for low roofs as before.
- **Cw is now a climate value**, Sentence (3):

      Cw = 1.25 - 0.00075 (-Tws)^0.75 (Vws^3),   but Cw >= 0.5

  Tws: winter average temperature, deg C; Vws: winter average wind speed,
  m/s; both in Table C-2. Cw can now exceed 1.0 (up to 1.25 in calm
  places). Sentence (4): Cw >= 1.0 where the roof is sheltered by
  obstructions (same 10x rule), where drifting from adjacent surfaces is
  involved, or for High and Post-disaster buildings.
- Cs: Sentences (5) and (6) unchanged.
- **New thermal factor CT**, Sentences (10) and (11): the greater of 0.7
  and `CT = -0.01 (Tin Uroof) sqrt(Ss) + 1.0`, at most 1.0; Tin: expected
  average indoor temperature, deg C; Uroof: roof U-value, W/(m2 K); CT =
  1.0 when either is not known. Example: Tin 20, Uroof 0.15, Ss 3.4 gives
  CT = 0.94.
- **Drift factor Fws** (4.1.6.5.(3)), used in the gable, arch and dome
  accumulation factors and multi-level drifts:

      Fws = 0.019 (-Tws)^0.45 (Vws)^1.6 + 0.45

  Multi-level drift peak: Ca0 = lesser of beta gamma h/(Cb Cw Ss) and
  F/(Cb Cw), with `F = 0.43 beta Fws sqrt(gamma (lcs - 5 h'p)/Ss) + Cb Cw`,
  F <= 5 for Cws >= 1.0 (NBC 2020: `F = 0.35 beta sqrt(gamma (lcs - 5 h'p)/Ss) + Cb`).
- Gable roofs, 4.1.6.9: downwind Ca = Fws (0.25 + a/20) for 15 to 20
  degrees, 1.25 Fws above 20 (NBC 2020: 0.25 + a/20 and 1.25); Cw for the
  unbalanced case is 1.0 or the Sentence (3) value, whichever is greater.
- Load combinations: snow load factor 1.0 (below).
- Appendix C (NBC 2025, page C-5, explanatory): the 1/1000 Ss values are
  "actual" regional 1/1000 values with load factor 1.0, replacing 1.5 times
  the 1/50 values ("equivalent ... averaged across Canada"). Both 1/50 and
  1/1000 Ss and Sr include projected change for 2.5 deg C global warming
  where it increases them (a factor 1.05 in Yukon, Northwest Territories
  and Nunavut; southern values kept as they were).

### Arch roofs, curved roofs and domes (4.1.6.10, both editions)

This is the one code of the three (EN 1991-1-3, NBC, ASCE 7) that has a
dome rule. Read in NBC 2020 pages 4-22 to 4-25 and NBC 2025 pages 4-22 to
4-25 (Figures 4.1.6.10.-A and -B, Table 4.1.6.10.).

- (1) Full and partial load cases of 4.1.6.3 always apply to arch roofs,
  curved roofs and domes. 4.1.6.3.(2): partial = the uniform load (Ca =
  1.0) on any one portion and half of it on the rest, arranged for the
  worst effect.
- (2) For rise-to-span h/b > 0.05, the unbalanced Case II applies too.
- Case I (balanced): Ca = 1.0 everywhere, Cw as in 4.1.6.2, Cs by local
  slope (so S falls to 0 where the slope passes 70 degrees, or 60 degrees
  if slippery).
- Case II (unbalanced), Cw = 1.0 (Table 4.1.6.10.); upwind of the peak
  Ca = 0; downwind, x = horizontal distance from the peak, h = rise, b =
  width:
  - Edge slope ae <= 30 degrees (3):
    `Ca = x h / (0.03 Cb b^2)` for 0.05 < h/b <= 0.12;
    `Ca = 4 x / (Cb b)` for h/b > 0.12.
  - Edge slope ae > 30 degrees (4): between the peak and x30 (where the
    slope is 30 degrees), `Ca = x h / (0.06 Cb x30 b)` (h/b <= 0.12) or
    `Ca = 2 x / (Cb x30)` (h/b > 0.12); beyond x30,
    `Ca = h / (0.06 Cb b)` (h/b <= 0.12) or `Ca = 2 / Cb` (h/b > 0.12).
  - NBC 2025: every one of these is multiplied by Fws and has Cb Cw in
    place of Cb (for example `Ca = Fws (2 / (Cb Cw))`). The 2025 Table
    still lists Cw = 1.0 for Case II, so the Cw inside the formula is
    ambiguous (see "Not verified"). The 2025 Sentence (4)(b)(i) prints
    "0.06 Ch Cw x30 b", an evident typo for Cb.
- (6) A curved roof whose slope at the peak exceeds 10 degrees is treated
  as a gable roof (4.1.6.9) at its mean slope.
- (7) **Domes of circular plan** (Figure 4.1.6.10.-B): along the central
  axis parallel to the wind, Ca varies as for an arch of the same h/b; off
  the axis, `Ca(x, y) = Ca(x, 0) (1 - y/r)`, y the horizontal distance from
  that axis, r the dome radius. (The same taper ISO 4355 uses; the
  workbench already applies it.)
- (8) Cs for arches, curved roofs and domes is the Sentence (5) or (6)
  value by local slope, also in Case II (Figure 4.1.6.10.-A shows Ca and
  Cs Ca curves for slippery and non-slippery roofs).
- (9) Cw as in Table 4.1.6.10.

For a 5/8 dome house (h/b well above 0.12, edge slope beyond 70 degrees):
downwind Ca rises linearly from 0 at the peak to 2/Cb = 2.5 at x30 (NBC
2020, Cb 0.8) and stays 2.5 beyond, times Cs which falls to 0 at 70
degrees. So S = Is (Ss 0.8 x 2.5 x Cs + Sr) = Is (2.0 Ss Cs + Sr) on the
leeward band between 30 and 70 degrees slope, tapered by (1 - y/r). Worked
by me from the clauses above; check before relying on it.

### Other snow articles that touch a dome house

- 4.1.6.4: rain load from the one-day rainfall, not combined with snow
  except through Sr.
- 4.1.6.11, sliding: a lower roof below a roof sloping toward it gets half
  the uniform-case snow weight of the upper part, spread from a maximum at
  the step to 0 at xd; not needed where the upper roof is non-slippery and
  under 20 degrees, or snow is held by a parapet or other means. (Wings and
  entrance roofs below the dome.)
- 4.1.6.12, valleys in curved or sloped roofs over 10 degrees: Case II
  Ca = 1/Cb (x <= b/4), 0.5/Cb (b/4 to b/2); Case III 1.5/Cb (x <= b/8),
  0.5/Cb beyond; Cw = 1, Cs = 1. (Where a wing roof meets the dome.)
- 4.1.6.13, **specific weight of snow for drifts**: gamma = lesser of
  4.0 kN/m3 and 0.43 Ss + 2.2 kN/m3. Same text in NBC 2020 and 2025
  (verified in both). In 2025, Ss is the 1/1000 value.
- 4.1.6.14: snow removal is no reason to reduce design loads.
- 4.1.6.16 (both editions): solar panels change Cs and Ca.
- Minimum load: NBC has no separate minimum roof snow load beyond the
  formula; roofs are designed for the roof live load of Table 4.1.5.3 or
  snow and rain, whichever is worse (4.1.5.3, read in the Ontario text).

### Ground snow data: NBC Appendix C, Table C-2

- Table C-2 lists over 680 places; Ss, Sr, Tws, Vws by name, elevation
  given. Appendix C says interpolating to other places "may not be valid"
  and that Environment and Climate Change Canada (ECCC) provides values for
  places not listed (NBC 2025 page C-1). Values are mapped and adjusted for
  elevation.
- Snow load method (Appendix C, both editions): Gumbel fit to annual
  maximum snow depth at over 1400 stations (2015 update), times an average
  seasonal snow pack specific weight per station (about 2.01 kN/m3 east of
  the continental divide, 2.94 north of the treeline, 2.55 to 4.21 west of
  the divide). Sr from about 2100 stations' 1/50 one-day rain, limited by
  the snow pack water equivalent.

Values read from the two PDFs (kPa; Tws deg C, Vws m/s; Cw and Fws
computed by me from the 2025 formulas):

| Place (Table C-2 row) | NBC 2020 Ss / Sr (1/50) | NBC 2025 Ss / Sr (1/50) | NBC 2025 Ss / Sr (1/1000) | Tws | Vws | Cw 2025 | Fws |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Vancouver (City Hall) | 1.8 / 0.2 | 1.8 / 0.2 | 2.9 / 0.3 | -3 | 2.5 | 1.22 | 0.58 |
| Calgary | 1.1 / 0.1 | 1.1 / 0.1 | 1.6 / 0.2 | -9 | 3.4 | 1.10 | 0.81 |
| Ottawa (City Hall) | 2.4 / 0.4 | 2.4 / 0.4 | 3.4 / 0.6 | -8 | 3.5 | 1.10 | 0.81 |
| Montréal (City Hall) | 2.6 / 0.4 | 2.6 / 0.4 | 4.0 / 0.6 | -8 | 3.5 | 1.10 | 0.81 |
| St. John's | 2.9 / 0.7 | 2.9 / 0.7 | 4.4 / 1.1 | -4 | 7.5 | 0.50 | 1.34 |
| Whitehorse | 2.0 / 0.1 | 2.1 / 0.1 | 3.2 / 0.2 | -11 | 3.7 | 1.02 | 0.90 |
| Yellowknife | 2.2 / 0.1 | 2.3 / 0.1 | 3.4 / 0.2 | -17 | 3.8 | 0.91 | 1.03 |
| Iqaluit | 2.9 / 0.2 | 3.0 / 0.2 | 4.7 / 0.3 | -16 | 4.8 | 0.59 | 1.26 |

Sources: NBC 2020 Table C-2 (PDF pages 649 onward), NBC 2025 Table C-2
(PDF pages 676 onward). The northern 2025 1/50 values are the 2020 values
times about 1.05, as Appendix C says.

### Data access and terms

- Table C-2 itself: in the free NBC PDFs. NBC 2025 front matter: "Copyright
  for the NBC is owned by the NRC. All rights are reserved. Commercial
  reproduction by any means of the NRC's copyright material is prohibited
  without the written consent of the NRC." Whether shipping a table of
  Ss/Sr/Tws/Vws values extracted from it counts as commercial reproduction
  was not checked with NRC; the workbench is LGPL and free, but read
  `katalystnord/policy-on-training-and-extraction.md` before shipping one.
- Places not in Table C-2: ECCC provides values on request (Appendix C).
- PCIC Design Value Explorer (University of Victoria): historical and
  future design values for any place in Canada and the Table C-2 places,
  PNG maps and CSV tables
  (https://www.uvic.ca/pcic/data-analysis-tools/analysis-tools/design-value-explorer/index.php,
  app at https://services.pacificclimate.org/design-value-explorer/).
  Terms (https://www.uvic.ca/pcic/about/terms-of-use/index.php): use at
  own risk; "Reproduction is prohibited other than in accordance with the
  copyright notice"; no open data licence stated. No documented API found.
- ClimateData.ca: "Future Building Design Value Summaries" per place in
  Table C-2 format (https://climatedata.ca/?p=23009); the page shows "All
  rights reserved"; its legal page was not read.
- So there is no free official API like Boverket's. The practical path:
  the user types Ss, Sr (and for 2025, Tws, Vws) from Table C-2 or ECCC.

### Load combinations (Table 4.1.3.2.-A, ULS, no cranes)

| Case | NBC 2020 principal | NBC 2020 companion | NBC 2025 principal | NBC 2025 companion |
| --- | --- | --- | --- | --- |
| 1 | 1.4D | none | 1.4D | none |
| 2 | (1.25D or 0.9D) + 1.5L | 1.0S or 0.4W | (1.25D or 0.9D) + 1.5L | 0.7S or 0.3W |
| 3 | (1.25D or 0.9D) + **1.5S** | 1.0L or 0.4W | (1.25D or 0.9D) + **1.0S** | 1.0L or 0.3W |
| 4 | (1.25D or 0.9D) + 1.4W | 0.5L or 0.5S | (1.25D or 0.9D) + 1.0W | 0.5L or 0.35S |
| 5 | 1.0D + 1.0E | 0.5L + 0.25S | 1.0D + 1.0E | 0.5L + 0.15S |

- 4.1.3.2.(3): principal loads with companions zero must also be checked.
  0.9D where dead load resists uplift or overturning (4.1.3.2.(5)).
- NBC 2020 from its PDF page 4-4 and the Ontario compendium; NBC 2025 from
  its PDF page 4-4.
- SLS (Table 4.1.3.4. in the Ontario 2024 text): 1.0D + 1.0S with 0.3W or
  0.35L companions, using Is SLS. Whether NBC 2020 itself has this exact
  table (rather than an Ontario addition) was not checked.

### Timber: CSA O86, load duration factor KD

- NBC 2025 references CSA O86:24; NBC 2020 references O86:19 (NBC 2025
  PDF, referenced documents). O86 is sold, not free; not read.
- From the Canadian Wood Council's teaching slides on O86 (Chapter 4,
  "Timber Design Code", 2025,
  https://cwc.ca/wp-content/uploads/2025/08/Chapter-4-Timber-Design-Code.pdf),
  citing O86 Table 5.3.2.2: short term KD 1.15 (wind, earthquake; no more
  than 7 days); **standard term KD 1.0 (snow, occupancy)**; long term 0.65
  (dead loads). For standard-term loads where the long-term load PL
  exceeds the standard-term load PS:
  `KD = 1.0 - 0.5 log(PL/PS) >= 0.65`, PS = S, L, S + 0.5L or 0.5S + L
  with importance factor 1.0.
- So in Canada snow is not given a duration bonus (unlike NDS's 1.15). For a
  heavy dome (covering dead load large against snow) the log rule can
  reduce KD below 1.0.
- NBC 2025's Part 9 note A-9.23.13 mentions a short-term KD of 1.25 for
  wind and seismic shear in its bracing derivation; whether O86:24 changed
  any KD values was not found (a summary of O86:24 changes mentions only a
  clarification of KD for non-uniform loads, Clause 5.3.2.3).

## Alaska (USA)

### Which rules apply

- **State**: 13 AAC 50.020 adopts the International Building Code 2021
  edition by reference (chapters 1 to 12, 14 to 28, 30 to 35 and Appendix
  C) with amendments; none touches Section 1608 snow loads. Chapter 16 is
  adopted "as design criteria"; the Division of Fire and Life Safety does
  not review conformance, which "is the exclusive responsibility of the
  building owner or design professional of record". Last amended
  10/28/2022, Register 244
  (https://www.law.cornell.edu/regulations/alaska/13-AAC-50.020).
  IBC 2021 references ASCE 7-16 (not verified in the IBC 2021 text).
- **Anchorage**: AO 2026-33, As Amended, approved 14 April 2026, repeals and
  reenacts Title 23 on the 2024 I-codes; the Municipality's codes page gives
  the 2024 local amendments an effective date of 05/18/2026
  (https://www.muni.org/departments/public_works_infrastructure/development_services/codes_policies_and_handouts/codes.php;
  the ordinance PDF is linked there as "AO 2026-033, As Amended.pdf").
  From the ordinance:
  - AMC 23.85, IRC Table R301.2: "Ground snow load 50 PSF (allowable),
    80 PSF (ultimate, for use with ASCE 7)".
  - Its summary of changes, 1608.4: the old local minimum roof snow load is
    dropped because the 2024 IBC "has updated the snow load data based on
    research completed by the University of Alaska Anchorage".
  - AMC 23.65 (existing buildings): framing checks at 40 psf snow (plus
    drift in drift areas) when insulation is added to pre-1970 roofs.
  - IBC 2024 refers to ASCE 7 Chapter 7 with reliability-targeted,
    strength-based ground snow loads, which is ASCE 7-22.
- **Fairbanks** (city): 2018 IBC and IRC with local amendments
  (https://www.fairbanks.gov/building/building-codes). Building resources
  page (https://www.fairbanks.gov/building/building-resources): "Minimum
  ground snow load (Pg): 60 PSF", "Snow exposure coefficient: 1.0",
  "Minimum roof snow load (Pf): 50 PSF", and "15% LDF is not allowed for
  snow loads on wood framed or wood trussed roofs" (that is, NDS CD = 1.15
  may not be used for snow).
- **Juneau, Valdez**: adopted editions and local snow criteria not found.
  Outside local jurisdictions the state IBC 2021 applies to the buildings
  the state regulates; single-family houses: the IRC is not adopted
  statewide (only a secondary source, AWC's adoption page, said so; not
  verified).

### Ground snow loads, IBC 2024 Table 1608.2 (ASCE 7-22 basis)

IBC 2024 Section 1608.2: ground snow loads from ASCE 7 Chapter 7
(reliability-targeted, strength-based), Figures 1608.2(1) to (4) for the
conterminous US, **Table 1608.2 for Alaska**, site-specific studies with
the building official's approval. Read in the IBC 2024 text on UpCodes
(https://up.codes/viewer/general-services-administration/ibc-2024/chapter/16/structural-design).
Values are psf by risk category (RC II is ordinary buildings, houses):

| Place | Elevation ft | RC I | RC II | RC III | RC IV | RC II in kPa |
| --- | --- | --- | --- | --- | --- | --- |
| Anchorage/Eagle River (c) | 500 | 64 | 80 | 92 | 100 | 3.83 |
| Fairbanks | 1,200 | 77 | 96 | 110 | 120 | 4.60 |
| Juneau | 100 | 90 | 112 | 129 | 140 | 5.36 |
| Valdez | 100 | 205 | 256 | 294 | 320 | 12.26 |
| Palmer/Wasilla | 500 | 64 | 80 | 92 | 100 | 3.83 |
| Kenai/Soldotna | 200 | 83 | 104 | 120 | 130 | 4.98 |
| Sitka | 100 | 64 | 80 | 92 | 100 | 3.83 |
| Ketchikan | 100 | 38 | 48 | 55 | 60 | 2.30 |
| Talkeetna | 400 | 154 | 192 | 221 | 240 | 9.19 |
| Girdwood | 200 | 179 | 224 | 258 | 280 | 10.72 |
| Whittier | 100 | 346 | 432 | 497 | 540 | 20.68 |
| Utqiagvik (Barrow) | 100 | 32 | 40 | 46 | 50 | 1.92 |

Footnotes: statutory requirements of the building official are not
included; where altitude changes a lot, the value applies at and below the
cited elevation and up to 100 ft above it; (c) for Anchorage/Eagle River
and Homer, add 15 % per 100 ft above the cited elevation. The table has
about 60 places. Anchorage's RC II value, 80 psf, is the "ultimate" value
in its IRC amendment.

- IBC 2024 1608.2.1: where required, pg is converted to an allowable stress
  design value pg(asd) by Equation 16-17 (an image on UpCodes; its form was
  not read; see "Not verified").
- Older basis (IBC 2018/2021, ASCE 7-16): a 50-year ground snow load used
  with load factor 1.6. The IBC 2021 Alaska table was not obtained;
  Fairbanks' local 60 psf belongs to that basis.

### ASCE Hazard Tool (US data access)

- https://asce7hazardtool.online/ gives ground snow loads per risk category
  (7-22), the 20-year (serviceability) value and the winter wind parameter;
  the IBC 2024 figure notes point to it for the Ground Snow Load
  Geodatabase. Alaska is covered.
- Terms (https://www.asce.org/publications-and-news/asce-hazard-tool/terms):
  "provided for informational purposes", "as is" without warranty, "Users
  should confirm any output obtained from this tool with the local
  Authority Having Jurisdiction", users release ASCE from liability. The
  page links to "Get pricing"; no statement that it is free was found on
  ASCE's own pages.
- API (https://www.asce.org/publications-and-news/asce-hazard-tool/api):
  JSON, `/v1/snow?lat=&lon=&standardsVersion=7-22&riskLevel=&token=`,
  returns `mri20yr`, `winterWind`, `riskCategoryN`, `elevation`; needs an
  API key issued to a company at sign-up; pricing by contact with ASCE.
  Places needing a site-specific case study return "Case Study".
- So no free, keyless official API was found for Alaska either; the
  workbench should take pg from the user (with Table 1608.2 as built-in
  defaults only if its reuse terms allow; ICC codes are copyrighted, not
  checked).

### Roof snow load formula (ASCE 7)

ASCE 7 is sold; neither edition was read. What could be confirmed from
secondary sources by the standard's own committee members:

- **ASCE 7-16**, Eq. 7.3-1: `pf = 0.7 Ce Ct Is pg`; Ce Table 7.3-1, Ct
  Table 7.3-2, Is from Table 1.5-2 by risk category (Table 1.5-1); sloped
  roofs `ps = Cs pf`, Cs from Figure 7.4-1 by Ct, slipperiness and slope
  (Dlubal knowledge base,
  https://www.dlubal.com/en/support-and-learning/support/knowledge-base/001591).
  Snow load factor 1.6 on the 50-year value.
- **ASCE 7-22**, Eq. 7.3-1: `pf = 0.7 Ce Ct pg` (Showalter and Adams,
  STRUCTURE, 3 Nov 2025,
  https://www.structuremag.org/article/asce-7-22-flat-roof-snow-load-versus-minimum-snow-load/).
  - Is is eliminated: pg is mapped per risk category for target
    reliability (RC II: reliability index 3.0, annual failure probability
    about 3e-5) (Maguire, STRUCTURE, 1 Feb 2022,
    https://www.structuremag.org/article/ground-snow-loads-for-asce-7-22/;
    O'Rourke, https://www.structuremag.org/article/snow-and-rain-loads-in-asce-7-22/).
  - Load factor on snow 1.6 -> 1.0 (strength: 1.2D + 1.0S); ASD uses
    D + 0.7S, 0.7 being the rounded inverse of the 1.5 LRFD/ASD strength
    ratio. Serviceability: 100 % of the 20-year value.
  - Minimum snow load for low-slope roofs, 7.3.3: pm is a separate uniform
    load case, pm = pm,max where pg > pm,max; the 0.7, Ce and Ct do not
    apply to it (Showalter and Adams). The numeric pm,max was not given.
  - Winter wind parameter W2: share of October to April time with wind at
    or above 10 mph; typically 0.25 to 0.45 west of the Rockies and in the
    southeast, 0.45 to 0.65 in the Midwest and northeast (O'Rourke). It
    enters the new drift height relation together with snow density; the
    equation itself was not read. ASCE 7's Alaska table lists W2 per place
    (search result, not read).
  - Ct provisions revised for roof insulation practice; windward drift
    slope 1:8 (O'Rourke, Part 2, not fetched: search summary only).

### Curved roofs and domes (ASCE 7)

- ASCE 7-16 Figure 7.4-2 (curved roofs) has three cases by the slope at the
  eave: below 30 degrees, 30 to 70, above 70. Balanced: Cs pf with Cs by
  the tangent slope. Unbalanced: windward side free of snow, load only on
  the leeward side; Ce enters only the unbalanced 30 to 70 degree case;
  critical points are the crown, the 30 degree point and the 70 degree
  point, linear between (Dlubal, above).
- No dome rule in ASCE 7 was found. For domes the NBC 4.1.6.10.(7) taper
  (or ISO 4355 5.4.5.5, same form) is the documented method; using it with
  ASCE 7 values needs the engineer's and the building official's approval.

### Snow density for drifts (ASCE 7)

- ASCE 7-16: `gamma = 0.13 pg + 14 <= 30 pcf` (pg in psf). Not read in the
  standard (see "Not verified").
- ASCE 7-22: the new drift relation uses snow density with W2; the density
  formula was not found.

### Timber: NDS load duration factor

- NDS 2018, Table 2.3.2, "Frequently Used Load Duration Factors, CD" (ASD
  only), read in AWC's free chapter PDF
  (https://awc.org/wp-content/uploads/2021/10/AWC_NDS2018-withCommentary_20200827_AWCWebsite_Chapter02.pdf):
  permanent 0.9 (dead load), ten years 1.0 (occupancy live load), **two
  months 1.15 (snow load)**, seven days 1.25 (construction), ten minutes
  1.6 (wind, earthquake), impact 2.0. Not applied to E, Emin, or
  deformation-based Fc-perp. 2.3.2.3: CD is independent of load
  combination factors.
- Normal duration (CD = 1.0) is a full design load for about ten years
  cumulative.
- Fairbanks forbids the 1.15 for snow on wood roofs (above); use CD = 1.0
  there. Other Alaskan jurisdictions: not checked.
- LRFD uses the time effect factor lambda instead (NDS Appendix N); its
  snow value was not read.

## What this means for the workbench (suggestions, not yet built)

- One `snow_faces` shape covers all three: a balanced case, a half case,
  and the drift along the wind with the (1 - y/r) taper. What changes per
  code is the coefficient along the wind axis and the slope cut-off.
- Canada: S per face = Is [Ss Cb Cw Cs(slope) Ca + Sr], Cs by face slope
  (5) or (6), Ca = 1 (Case I), the 4.1.6.3 half case, and Case II from
  4.1.6.10 (times Fws and with CT in 2025). Combination 1.25D + 1.5S (2020)
  or 1.25D + 1.0S (2025), 0.9D for uplift, KD = 1.0 (or the log rule).
- Alaska: pf = 0.7 Ce Ct pg (7-22, RC-specific pg) or 0.7 Ce Ct Is pg
  (7-16), ps = Cs pf, the Figure 7.4-2 leeward pattern for the drift case.
  Combination 1.2D + 1.0S (7-22) or 1.2D + 1.6S (7-16); NDS CD 1.15 for
  ASD snow unless the jurisdiction forbids it. Converting to the
  workbench's Eurocode member check would mix systems; a US member check
  would need NDS values, which are not in `materials.py`.

## Not verified

- ASCE 7-16 and 7-22 text itself (paywalled): every Ce, Ct, Is, Cs value;
  the curved roof unbalanced magnitudes (believed 0.5 pf at the crown,
  2 pf Cs/Ce at the 30 degree point or eave); the 7.6.2 rule that
  unbalanced loads are skipped when the crown-to-eave line is under 10 or
  over 60 degrees; the rain-on-snow surcharge (believed 5 psf where pg
  <= 20 psf and slope < W/50 in 7-16); the 7-16 minimum (believed Is pg
  for pg <= 20 psf, 20 Is above, slopes under 15 degrees); the 7-16 drift
  height `hd = 0.43 lu^(1/3) (pg + 10)^(1/4) - 1.5` (O'Rourke prints it
  with garbled exponents); the 7-16 density `0.13 pg + 14 <= 30 pcf`; the
  7-22 drift equation, density, pm,max and Ct table; whether 7-22 changed
  the curved roof figure. All from memory or secondary sources; read
  ASCE 7 before implementing.
- IBC 2024 Equation 16-17 (pg(asd)); believed 0.7 pg, but Anchorage's own
  pair (50 allowable, 80 ultimate) is a ratio of 0.625, so do not assume.
- IBC 2021 Table 1608.2 (ASCE 7-16 era) values for Alaska; that IBC 2021
  references ASCE 7-16 and IBC 2024 references ASCE 7-22 (the second is
  implied by the reliability-targeted text, not read in Chapter 35).
- Juneau's and Valdez's adopted codes and local snow criteria.
- Whether the IRC is adopted statewide in Alaska (secondary source says no).
- The 13 AAC 50 effective date of the IBC 2021 adoption (only "am
  10/28/2022, Register 244" was read).
- Yukon's NBC 2025 postponement to 22 June 2027 (search summary only);
  Quebec's date in force for the NBC 2020 based chapter; that BC Building
  Code 2024 Part 4 snow equals NBC 2020.
- NBC 2025 Table 4.1.6.10. Case II: whether Cw inside the Ca formulas is
  the Sentence (3) climate value or 1.0 as the table's Cw column says.
- NBC Structural Commentaries (User's Guide, Part 4, Commentary G on snow):
  sold, not read. Any further dome guidance there is unknown.
- CSA O86 itself (KD values and the log formula are from CWC slides citing
  Table 5.3.2.2, O86-14 numbering); whether O86:24 changed KD for use with
  the NBC 2025 1/1000 snow loads.
- NDS LRFD time effect factor lambda for snow.
- Reuse terms for NBC Table C-2 values and IBC Table 1608.2 values inside a
  free program (NRC forbids commercial reproduction without consent; ICC
  terms not read).
- My worked numbers (Cw, Fws, the 5/8 dome Case II result, CT example) are
  arithmetic on the quoted formulas, not values from any code.
