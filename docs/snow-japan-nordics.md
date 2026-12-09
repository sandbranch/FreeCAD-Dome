# Snow loads in Japan and the rest of Northern Europe (researched 2026-12-09)

Companion to `loads-and-eurocode5.md` (Sweden, ISO 4355 domes). Each value
has its source URL; anything that could not be checked against a primary or
official text is in the "Not verified" list at the end. Not legal advice.

## Japan

### The law: Building Standard Law Enforcement Order (建築基準法施行令)

Text read from the e-Gov law API (XML):
https://laws.e-gov.go.jp/api/1/lawdata/325CO0000000338

Article 86 (積雪荷重), in short:

1. Snow load = unit weight x horizontal projected roof area x vertical snow
   depth d (垂直積雪量) of the region.
2. Unit weight: at least 20 N/m2 per cm of snow depth. The specific
   administrative agency (特定行政庁: prefecture or a large city) may
   designate heavy-snow regions (多雪区域) by regulation, under MLIT
   criteria, and set a different value there.
3. d is set by the specific administrative agency by regulation, following
   criteria set by the Minister (Notice H12 No. 1455, below).
4. Roof shape factor, unless the roof has snow guards (雪止め):
   `mu_b = sqrt(cos(1.5 * beta))` for roof slope beta <= 60 degrees; above
   60 degrees the snow load may be taken as zero. The agency may set other
   values by regulation, considering roofing and snow properties.
5. Where snow on the roof may be uneven, its effect must be considered (no
   formula given in the Order).
6. Where snow removal (雪下ろし) is customary, d may be reduced to 1 m even
   where it exceeds 1 m.
7. A building designed with that reduction must display the reduction at
   its entrance or another visible place.

So the roof load per horizontal area is
`S = w * d * mu_b(beta)` with w in N/m2 per cm and d in cm. There is no
Eurocode-style 0.8 on flat roofs: mu_b(0) = 1.0, so a flat roof carries the
full ground value. mu_b falls to 0 exactly at 60 degrees (cos 90 = 0), so the
curve is continuous. For a dome, beta is the local slope of each facet, as
with the EN cylindrical rule.

Article 82 (allowable stress design), load combinations, same source:

| Force | State | General | Heavy-snow region |
| --- | --- | --- | --- |
| Long-term | normal | G+P | G+P |
| Long-term | snow | (none) | G+P+0.7S |
| Short-term | snow | G+P+S | G+P+S |
| Short-term | storm | G+P+W | G+P+W, and G+P+0.35S+W |
| Short-term | earthquake | G+P+K | G+P+0.35S+K |

Article 82-5 (limit strength calculation, 限界耐力計算) checks member
strengths at G+P+1.4S in snow and G+P+1.6W (heavy-snow regions also
G+P+0.35S+1.6W). In heavy-snow regions the seismic mass includes the snow
load (82-5, mi).

### Timber allowable stresses with snow (Article 89)

Same source. Allowable stresses for wood along the grain:
long-term 1.1 F/3, short-term 2 F/3 (F = Fc, Ft, Fb, Fs, the standard
strengths set by MLIT). In the snow cases of Article 82 items 1 to 3, the
long-term value is multiplied by 1.3 and the short-term value by 0.8:

- long-term snow (積雪時, heavy-snow regions, G+P+0.7S): 1.1 x 1.3 = 1.43 F/3
- short-term snow (G+P+S, all regions): 2 x 0.8 = 1.6 F/3, not 2 F/3
- normal long-term: 1.1 F/3; storm and earthquake short-term: 2 F/3

(The brief's guess of 2/3 F for short-term snow is the storm/earthquake
value; for snow it is 1.6/3 F.) Permanently wet parts: 70 % of these
(89 para. 3).

### Notice H12 (2000) Ministry of Construction No. 1455

"多雪区域を指定する基準及び垂直積雪量を定める基準を定める件", issued
2000-05-31, in force 2000-06-01. Read from MLIT's PDF:
https://www.mlit.go.jp/notice/noticedata/pdf/201703/00006501.pdf

- Heavy-snow region criteria (第一): d >= 1 m, or a normal-year snow-cover
  period (積雪の初終間日数) of 30 days or more.
- Vertical snow depth (第二): per municipality (or per sub-area where snow
  differs), `d = alpha * ls + beta * rs + gamma` (d in m), then adjusted for
  local topography. ls: the area's standard altitude (m); rs: its standard
  "sea ratio", the share of sea (and similar) in a circle of radius R km;
  alpha, beta, gamma, R from the Notice's table by region. Alternatively, a
  50-year return value (annual exceedance probability 2 %) from statistical
  treatment of ground snow depth records at nearby stations may be used.
- MLIT's own summary says the base data were snow depths from 423 JMA
  stations over 15 to 68 years
  (https://www.mlit.go.jp/common/001030519.pdf, 2014).

Some rows of the Notice's table (the PDF's layout wraps digits across lines;
read twice, in layout and raw text mode, still worth a check against the PDF):

| Row | Area (2000 municipal names) | alpha | beta | gamma | R km |
| --- | --- | --- | --- | --- | --- |
| (4) | Hokkaido: Sapporo, Otaru, Iwamizawa and others | 0.0095 | 0.37 | 1.40 | 40 |
| (11) | Aomori: Aomori city, Mutsu and others | 0.0005 | -1.05 | 1.97 | 20 |
| (24) | Tokyo, Kanagawa, Saitama, Chiba, Ibaraki (part), Tochigi, Gunma (part), Shizuoka, Aichi, Gifu (part) | 0.0005 | -0.06 | 0.28 | 40 |
| (26) | Nagano: Nagano city, Nakano, Kiso and others; Gunma (Numata); Gifu (Takayama) | 0.0019 | 0.00 | -0.16 | 0 |
| (28) | Toyama, Fukui, Ishikawa; Niigata (Itoigawa); Gifu (rest) | 0.0035 | -2.33 | 2.72 | 40 |
| (30) | Niigata, other than rows 22, 28, 29 (Joetsu, Niigata city) | 0.0052 | -3.22 | 2.65 | 20 |

Prefectures may refine the formula: Nagano prefecture uses
`d = alpha * al * c + beta * rs + gamma` with site altitude al and its own c
and rs per municipality, and publishes an Excel calculator
(https://www.pref.nagano.lg.jp/kenchiku/infra/kensetsu/kakunin/kijunchi.html,
file `documents/sekisetsu.xls`).

### Rain on snow: the 2018 amendment (after the February 2014 Kanto snow)

MLIT Notice H30 No. 80 (2018-01-15, in force 2019-01-15) amended Notice H19
No. 594 (第二 三 ホ). Text read from
https://www.mlit.go.jp/common/001226198.pdf; summary and background in
https://www.mlit.go.jp/common/001226200.pdf and
https://www.mlit.go.jp/common/001215582.pdf; technical advice (国住指第3699号)
in https://www.mlit.go.jp/common/001226215.pdf.

- Applies to buildings outside heavy-snow regions where d >= 0.15 m, roof
  slab not RC or SRC, with a "specific gently sloped roof part" (特定緩勾配屋根部分):
  slope <= 15 degrees and horizontal length from top to bottom >= 10 m.
- The snow load on that part is multiplied by
  `alpha = 0.7 + sqrt(dr / (mu_b * d))`, at least 1.0, plus any effect of
  ponding rain.
- dr (m) from the table, linear interpolation between:

| Length top to bottom | slope <= 2 deg | slope 15 deg |
| --- | --- | --- |
| 10 m | 0.05 | 0.01 |
| 50 m or more | 0.14 | 0.03 |

- MLIT's example: 25 m, 2 degrees, d = 0.30 m gives about 1.25 (checked:
  dr = 0.084, alpha = 1.23).
- The advice note treats circular-arc roofs by the straight line from top
  to bottom (L and theta of the chord), and an equivalent slope theta_eq for
  roofs whose slope changes; a part with theta_eq over 15 degrees is not a
  specific gently sloped part.
- Damage that prompted it (001226200.pdf): 647 houses and 388 other
  buildings; collapses on spans of about 14 to 60 m, slopes mostly 3
  degrees or less, light steel roofs.
- For the workbench: a timber dome house of 8 to 11 m plan has no 10 m
  horizontal run under 15 degrees, so alpha does not apply to it; a large
  shallow dome (say 30 m span, rise under about 1/8) could qualify.

### Unit weight and vertical snow depth for reference places

Set by each specific administrative agency; there is no national table.

| Place | d (cm) | Unit weight (N/m2/cm) | Source |
| --- | --- | --- | --- |
| Tokyo (Ome, Mitaka) | 30 | 20 (general region) | MLIT 2014, table of roof collapses: https://www.mlit.go.jp/common/001030519.pdf |
| Sapporo | 140 (part of Minami-ku: 190) | not verified (30 reported) | Hokkaido table: https://www.pref.hokkaido.lg.jp/kn/ksd/kijun/sekisetu.html |
| Aomori (former Aomori city) | 180 | Aomori city sets its own; the prefecture uses 30 | Aomori prefecture snow guideline: https://www.pref.aomori.lg.jp/soshiki/kendo/kenju/files/yukisamu_guideline3_shiryou.pdf ; prefecture rule 11-2: https://www.pref.aomori.lg.jp/soshiki/kendo/kenju/files/kijyunhosekisetu.pdf |
| Kanazawa | 100 (within 2 km of the coast), 120, 150, 200 (inland, outside the city planning area) | 29 (whole city a heavy-snow region) | Kanazawa city rule art. 14 and table: https://www4.city.kanazawa.lg.jp/material/files/group/12/R7-02_02kisoku.pdf |
| Joetsu (Takada) | not verified; the Joetsu area ranges 130 to 300 | Joetsu sets its own | https://www.pref.niigata.lg.jp/sec/jouetsu_seibi/kenchiku-index.html |
| Niigata prefecture (agencies other than its cities) | e.g. Ojiya 300, Tokamachi 330 to 370, Yuzawa 340 to 400 | 29.4 (all but Sado and Awashimaura) | https://www.pref.niigata.lg.jp/sec/jutaku/1223229707455.html (table is an image, read by eye) |
| Nagano city | not verified (Nagano city sets its own) | 30 where d >= 1 m (prefecture) | https://www.pref.nagano.lg.jp/kenchiku/infra/kensetsu/kakunin/kijunchi.html |

Other Hokkaido values from the same table: Asahikawa 130 (Etanbetsu 230),
Hakodate 70, Otaru 150, Kushiro 70 to 100, Obihiro 130, Tomakomai 70,
Wakkanai 130, Kutchan and Niseko 230.

Niigata prefecture also allows reductions to 1 m for natural shedding
(art. 4) and snow-melting devices (art. 6), and for snow removal (art. 5)
recommends designing for at least 2 m where d exceeds 2 m (same Niigata
page).

Rough design values in kN/m2 (w x d, flat roof): Tokyo 0.6; Sapporo
4.2 (at 30, not verified); Aomori 5.4; Kanazawa 2.9 to 5.8; Niigata
mountain towns 8.8 to 11.8. Compare Sweden's 1.0 to 5.5 kN/m2 ground values
(ground x 0.8 on flat roofs).

### Machine-readable data and terms

- No national machine-readable table of design d. Hokkaido publishes an
  HTML table (above); Nagano an Excel calculator; most others PDFs or images.
- The Notice 1455 coefficients are in the MLIT PDF (above); a pure-Python
  implementation needs ls (altitude, from any DEM) and rs (sea share within
  R km, from a coastline). It gives the base value only: the legal value is
  the agency's, after local adjustment.
- Observed snow depth: JMA (気象庁) past weather data. JMA content is
  reusable under the Public Data License (公共データ利用規約) version 1.0,
  with source attribution ("出典：気象庁ホームページ") and a note when edited;
  it must not be presented as if made by the government
  (https://www.jma.go.jp/jma/kishou/info/coment.html).

### AIJ Recommendations for Loads on Buildings (2015)

Not read. The English edition is on AIJ's site
(https://www.aij.or.jp/jpn/ppv/pdf/aij_recommendations_for_loads_on_buildings_2015.pdf)
but the server answers automated downloads with a bot challenge (HTTP 202,
`x-amzn-waf-action: challenge`); it needs a browser. Everything about AIJ
shape coefficients, curved roofs, domes and drift is in the "Not verified"
list. David could download it by hand and put it in the session scratchpad.

## Norway

- Standard: NS-EN 1991-1-3:2003+A1:2015+NA:2018 (Standard Norge's public
  page, https://standard.no/fagomrader/eurokoder/snolast/). The NA itself is
  sold, not free.
- Ground value by municipality with an altitude rule. From SINTEF
  Byggdetaljer 471.021 (based on NS 3491-3, the pre-Eurocode Norwegian
  standard, whose municipal table the NA carried on; copy read at
  https://www.stigertiltak.no/wp-content/uploads/2022/03/Byggforsk-snolast-pa%CC%8A-tak-471.pdf):
  `sk = sk,0 + n * dsk <= sk,maks`, n = number of whole 100 m steps of the
  site altitude above Hg.
- Values (same sheet), kN/m2 and m:

| Municipality | sk,0 | Hg | dsk | sk,maks |
| --- | --- | --- | --- | --- |
| Oslo | 3.5 (0 to 150 m), 4.5 (151 to 250), 5.5 (251 to 350), 6.5 (above 351) | | | |
| Bergen | 2.0 | 150 | 0.5 | none |
| Tromsø | 6.0 | 150 | 1.0 | none |
| Bærum | 3.5 | 150 | 1.0 | none |
| Drammen | 3.5 | 150 | 1.0 | none |

  Standard Norge's 2018 page agrees on the base values: Oslo 350, Bergen 200,
  Tromsø 600 kg/m2 (also Stavanger 150, Trondheim 350, Namskogan 750).
- Not free as data. MET Norway published a study, "Snølaster i Norge 1961 to
  2020" (Tajet and Grinde, 2022), with 50-year values for municipal centres
  (https://agris.fao.org/search/en/records/6749773b7625988a3722084b); a
  research result, not the legal value. NVE's seNorge snow maps are the
  underlying data (https://nve.no/hydrology/snow-map-and-senorge).
- Ce, Ct, psi, gamma, Annex B and any dome rule: not verified (NA not
  free). EN 1991-1-3:2003 Table 4.1 recommends psi0 0.7, psi1 0.5, psi2 0.2
  for Finland, Iceland, Norway and Sweden (read in the copy cited in
  `loads-and-eurocode5.md`).

## Finland

Free and official, in English (unofficial translation) and Finnish.

- Snow: Ministry of the Environment Decree 6/16, in force 2017-01-01, used
  with the latest SFS-EN 1991-1-3
  (https://ym.fi/documents/1410903/35099218/decree+NC_SFS-EN+1991-1-3_2016.pdf/55831dea-0a34-472a-4321-2832c705e95d?t=1680593457492;
  with commentary:
  https://ym.fi/documents/1410903/35099218/Actions+on+structures,+instructions,+rev+2019.pdf/3afa848f-bd1c-c137-e5fe-1a9233bbb671/Actions+on+structures,+instructions,+rev+2019.pdf?t=1680593834234).
  - sk: a contour map (Figure 1), minimum values, linear interpolation
    between curves. Contours 2.0, 2.5, 2.75, 3.0 and 3.5 kN/m2: 2.0 on the
    southwest and west coast and Åland, 2.5 to 2.75 across the south and
    centre, 2.75 to 3.0 in the east and north, a 3.5 island around Kuusamo
    and Taivalkoski, 2.5 at the far north. Read from the map (by eye, not
    measured): Helsinki 2.5 to 2.75, Rovaniemi about 3.0.
  - Ce from EN Table 5.1; for roofs whose smaller side is 50 m or more, Ce at
    least 1.0 even windswept, and raised by factors 1.0 to 1.25 (by smaller
    side 50/75/100 m and side ratio 1 or 2).
  - Ct may be reduced for poorly insulated roofs only after a closer study;
    roof load s at least 0.5 kN/m2.
  - Multi-span roofs over 60 degrees: mu3 = 1.6.
  - Cylindrical roofs: drifted case (ii) per the decree's Figure 2; the
    commentary says the load "starts from the vertex of the arched roof".
  - Drift lengths 2 m <= ls <= 6 m; mu_w 0.8 to 2.5 by lower-roof area.
  - Annex A: normal conditions only. Annexes B and C not applied.
- Basis of design: Decree 3/16, in force 2017-01-01
  (https://ym.fi/documents/1410903/0/Suunnitteluper_20122016.pdf/828ba6df-8e38-094d-a22e-e8ac8509488d?t=1726563379428):
  - Snow psi0 0.7, psi1 0.4 (sk < 2.75) or 0.5 (sk >= 2.75), psi2 0.2.
  - STR: the worse of 1.35 KFI Gk,sup and 1.15 KFI Gk,sup + 0.9 Gk,inf
    + 1.5 KFI Qk,1 + 1.5 KFI psi0 Qk,i.
  - KFI: RC3 1.1, RC2 1.0, RC1 0.9 (RC1 to RC3 match CC1 to CC3).
- Status: the Ministry plans decrees for the second-generation Eurocodes,
  target dates 2026-09-30 and 2027-09-30, with the rest of the national
  choices moving into SFS standards
  (https://www.eurocodes.fi/wp-content/uploads/2025-3-Kevarinmaki.pdf).
  Whether 6/16 and 3/16 are still in force today: not verified.
- Data: no API found; the map is a figure in the decree.

## Denmark

Free and official, from bygningsreglementet.dk.

- Snow: DS/EN 1991-1-3 DK NA:2024, replacing DK NA:2015 from 2024-01-01
  (https://bygningsreglementet.dk/media/acwmshr5/ds-en-199113-dk-na-2024-rev-20231219-final-version20240701-a.pdf):
  - sk = 1.0 kN/m2 everywhere (Copenhagen included).
  - Ce = Ctop * Cs. Ctop: windswept 0.8, normal 1.0, sheltered 1.25. Cs
    (size): 1.0 if sheltered or 2h > l1; otherwise 1.0 for l2 <= 10h,
    1 + 0.025 (l2 - 10h)/h for 10h < l2 < 20h, 1.25 for l2 >= 20h.
  - Ct: no extra guidance. No exceptional loads: Annexes A (exceptional
    cases) and B not used. Design must not assume snow clearing.
  - Duopitch roofs: an extra case with 0 windward and mu_w leeward (0.8 to
    5 degrees, 0.6 + 0.04a to 15, 1.2 to 30, 2.4 - 0.04a to 60, 0 above),
    only for wind from NNE to SE and other conditions.
  - Cylindrical roofs: EN Figure 5.6 plus an extra case: a triangle from 0
    at the crown to mu4 on one side and mu4/2 on the other, at the eaves
    (or at the 60 degree point when beta0 > 60); 0 where beta > 60. Snow
    guards: the load should be raised.
  - Abutting taller works, local drifts: a new clause 5.3.6 with its own
    formulas (snow density 2 kN/m3 for drifts).
- Basis of design: DS/EN 1990 DK NA:2024, replacing DK NA:2021 from
  2024-01-01
  (https://www.bygningsreglementet.dk/media/c15hi1i4/ds-en-1990-dk-na-2024-rev-2023-12-19-final-version-a.pdf):
  - Snow psi0/psi1/psi2: 0.6/0.2/0 with a dominant category E imposed load
    or temperature; 0/0/0 with dominant wind; otherwise 0.3/0.2/0.
  - STR: 6.10a 1.2 KFI G; 6.10b 1.0 KFI G + 1.5 KFI Qk,1 + 1.5 psi0 KFI Qk,i.
  - KFI (STR/GEO table note): CC3 1.1, CC2 1.0, CC1 0.9 (1.0 for geotechnical).
- Data: a single value; nothing to look up.

## Iceland

- EN 1991-1-3:2003 Annex C, Figure C.12, "map supplied by the Icelandic
  National Authority" (read in the copy cited in `loads-and-eurocode5.md`):
  zones 1: 2.1; 2: 2.2 to 3.8; 3: 3.9 to 6.1; 4: over 6.1 kN/m2; H
  (highlands): snow load assessed specially ("Snjóálag metist sérstaklega").
- Reykjavík and Akureyri: not read reliably from the small map (Reykjavík
  near the zone 1/2 border, Akureyri in the north coast zones 2 to 4).
- The Icelandic NA (ÍST EN 1991-1-3) itself, its altitude rule, Ce, Ct,
  psi, gamma: not verified (not found free).
- psi per EN Table 4.1 recommendation: 0.7/0.5/0.2.

## Baltics (brief)

Editions only, from Dlubal's zone pages (a software vendor, not official):

- Estonia: EVS-EN 1991-1-3:2006/NA:2016; zone values 1.25, 1.5, 1.75 kN/m2
  (https://www.dlubal.com/en/load-zones-for-snow-wind-earthquake/snow-evs-en-1991-1-3.html).
- Latvia: LVS EN 1991-1-3:2003/NA:2019, zones I to V, values not shown
  (https://www.dlubal.com/en/load-zones-for-snow-wind-earthquake/snow-lvs-en-1991-1-3.html).
- Lithuania: LST EN 1991-1-3:2004/NA:2012, zones I and II, values not shown
  (https://www.dlubal.com/en/load-zones-for-snow-wind-earthquake/snow-lst-en-1991-1-3.html).

## UK and Ireland

Not done: the copy of the UK NA tried
(https://ia902908.us.archive.org/8/items/bs.na.en.1991.1.3.2003/bs.na.en.1991.1.3.2003.pdf)
did not download within the time limit. See "Not verified".

## Domes and spherical roofs

- Japan, Order art. 86: no dome rule; mu_b by local slope, zero above 60
  degrees, uneven snow "must be considered" (86 para. 5) without a method.
  The 2018 rain-on-snow notice treats arched roofs by their chord.
- Finland and Denmark: no dome rule; both add to the EN cylindrical-roof
  drift case (Finland: Figure 2, load from the vertex; Denmark: the extra
  triangular case). The workbench's ISO 4355 method (cylinder mu per section
  along the wind, tapered across) stays the dome method; these national
  cylinder variants could be extra cases on each section.
- Norway, Iceland, Baltics, AIJ: not checked.
- Second-generation EN 1991-1-3:2025 exists (listed by SFS and SIS);
  whether it adds domes: not checked.

## For the code (suggestions only)

- Japan: `S = w * d * mu_b`, `mu_b = sqrt(cos(1.5 beta))` for beta <= 60,
  else 0; flat value 1.0, not 0.8. User inputs: d (cm) and w (20, or the
  agency's 29 to 30 in heavy-snow regions), and whether snow guards are
  present (then no slope reduction). Optional rain-on-snow alpha.
  Combinations from Article 82; timber stresses 1.43 F/3 (long-term snow)
  and 1.6 F/3 (short-term snow), F the MLIT standard strength. This is
  allowable stress design and does not mix with Eurocode 5 kmod/gamma_M.
- Norway: municipality row (sk,0, Hg, dsk, sk,maks) plus site altitude;
  data entry by hand from the NA, since it is not free.
- Finland: a point value from the map entered by hand; psi1 by sk >= 2.75.
- Denmark: sk = 1.0; Ce = Ctop * Cs.
- Iceland: zone value entered by hand.

## Not verified

- AIJ Recommendations 2015: everything (shape coefficients, curved roofs,
  domes, unbalanced and drift cases, unit weight). PDF behind a bot
  challenge.
- Sapporo's unit weight of 30 N/m2/cm (a search summary of Sapporo's design
  guide said so; the guide PDF URLs returned "page not found").
- The current d for Tokyo's 23 wards, Aomori city's own value (180 cm is the
  prefecture's guideline table for the former Aomori city), Nagano city,
  Joetsu (Takada), Niigata city.
- The Notice 1455 table digits beyond the six rows above, and whether rows
  were amended since 2000 (municipal names are the 2000 ones).
- Japanese psi-like rules other than Article 82's 0.7S and 0.35S.
- Norway: that NA:2018 keeps the NS 3491-3 municipal table unchanged (base
  values match the 2018 Standard Norge page for Oslo, Bergen, Tromsø; Hg,
  dsk, sk,maks seen only in the SINTEF sheet); Norwegian Ce, Ct, psi,
  gamma, KFI-type factor, Annex B.
- Finland: Helsinki and Rovaniemi values are by-eye map readings; whether
  decrees 6/16 and 3/16 are still in force in December 2026.
- Iceland: the NA, the altitude rule, values for Reykjavík and Akureyri.
- Baltics: zone values (Latvia, Lithuania), psi, gamma, anything official.
- UK and Ireland: all of it.
- Any free official snow-load API in Japan, Norway, Finland, Iceland or the
  Baltics: none found (Sweden's Boverket API remains the only one).
