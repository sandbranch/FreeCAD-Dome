# Commercial dome connectors: a catalogue (checked 2026-12-09)

Goal: let a user pick a connector that can be bought, and have the model use
that product's published sizes. This file collects the facts; it does not
redo `construction-systems.md` (the survey of systems) or `patents.md`.

How to read the source column:

- **verified**: read on the maker's own page, PDF or image on 2026-12-09.
- **verified (archive, date)**: read on the maker's own page in a Wayback
  Machine copy of that date, because the live shop refused automated fetches
  (VikingDome and the Hubs shop are Shopify stores; both answered HTTP 429
  to every scripted request after the first, and a browser was not available).
- **verified (crawl, 2026-12-09)**: read on the maker's own live page in a
  follow-up the same day, fetched through a Crawl4AI service (the page
  itself, or the shop's own Shopify product JSON, which carries the same
  product text, variants and prices). Where it agrees with an archive
  reading, both tags are given.
- **snippet**: seen only in a search engine summary, not on the page.
- **not published**: looked for on the maker's pages and not found. No
  number in this file is an estimate.

Downloaded PDFs and pictures were looked at in a scratch folder and are not
kept in the repository; no CAD file was copied.

## 1. VikingDome STAR (flat star plates on square struts)

Maker: VikingDome, production in Vilnius, Lithuania.
Pages: [STAR system](https://vikingdome.com/pages/star-connectors),
[how-to](https://vikingdome.com/blogs/geodesic-dome-how-tos/how-to-build-diy-geodesic-dome-with-star-connectors-kit),
[4V 5/8 kit](https://vikingdome.com/products/4v-5-8-geodesic-dome-connectors-kit-for-diy-icosahedron-o6-12m-19-7-39-4ft),
[3V 4/7 kit](https://vikingdome.com/products/o3-9m-diy-icosahedron-3v-4-7-dome-star-connectors-kit),
[2V 1/2 kit](https://vikingdome.com/products/o2-8m-diy-icosahedron-2v-1-2-geodesic-dome-star-connectors-kit-1).

Status: sold now. The how-to page was read live on 2026-12-09; the kit pages
were read in Wayback copies of 2026-11-01 and the STAR system page in one of
2025-12-14; the product sitemap read live on 2026-12-09 still lists all the
kits below. Follow-up the same day (crawl): the 4V 5/8 kit page live, and
the shop's product JSON for every kit, verified (crawl, 2026-12-09). The
STAR system URL (`/pages/star-connectors`) now serves the kit collection
"Geodesic Dome Connectors" instead of the system page: it says kits run
"from Ø1m to Ø16m", include "precision-manufactured steel connectors, bolts
and fasteners, and laminated assembly diagrams", start "from €110" and
cover 1V to 6V. So the values below sourced to the STAR page (its
diameters, the screw wording, the outline drawings) could not be read live
again and keep their archive tag.

Three strengths: Hobby, Classic, Pro. Three finishes: zinc galvanised,
stainless AISI304 matt, powder coated RAL.

| Value | Hobby | Classic | Pro | Source |
|---|---|---|---|---|
| Dome diameter, kit page | up to 6 m | up to 12 m | up to 30 m | verified (archive 2026-11-01) and verified (crawl, 2026-12-09), all three kit pages (4V 5/8 page live, the others in the product JSON) |
| Dome diameter, STAR page | up to 5 m | 3 to 12 m | up to 30 m | verified (archive 2025-12-14) |
| Dome diameter, how-to page | 1 to "5-8" m | 1 to 15 m | 2 to 25 m | verified (live); same again in the crawl follow-up |
| Minimum strut section | 20 x 20 mm | 45 x 45 mm | 45 x 60 mm | verified (archive 2026-11-01) and verified (crawl, 2026-12-09), 4V 5/8 and 3V 4/7 kits; "If the struts are too heavy, the connector might bend once attached" |
| Screw holes per arm | 2, in line | 2, in line | 5, staggered in two rows | verified: outline drawings `STAR-HOBBY-CONNECTORS2.png`, `STAR-CLASSIC-CONNECTORS.png`, `STAR-PRO-CONNECTORS_1.png` on the STAR page (no dimensions on them) |
| Centre hole | one, every type | one | one | same drawings |
| Plate thickness | not published | not published | not published | checked (crawl, 2026-12-09) in every STAR kit text in the product JSON; the kit texts offer "custom connectors: larger, thicker, more/fewer holes, etc." |
| Arm length, arm width | not published | not published | not published | |
| Hole diameter and positions | not published | not published | not published | as above. The kit page's base drawing (the "F1" support bracket, looked at) bolts the bracket to a STAR plate with one M10 x 25 bolt, a nut and two washers, and draws a 45 x 70 strut; it does not give the hole size |
| Screw size | not published for the kit ("galvanized or wood screws", stainless with AISI: archive 2025-12-14, STAR page) | VikingDome's own complete tent domes with STAR Classic connectors list "Screws for connectors. Reinforced 5,5x40mm galvanized" (struts pine 45 x 95 or ash 40 x 60 mm on the double-layer 2 kN/m2 domes) | not published | Classic: verified (crawl, 2026-12-09), product JSON, e.g. "Ø7m H4,4m V3 STAR/wood/PVC tent Dome for Snow Load up to 2 kN/m2". One V1 sauna dome kit lists "Reinforced 5x35mm galvanized" without naming the strength |
| Steel grade | not published (STAR); T-STAR names S235 to S355 | | | |

Other facts, all verified on the pages named:

- Plate types drawn: 5-arm, 4-arm (cross and X), 3-arm, and base plates with
  two arms up and two along the base (STAR page drawings).
- Struts are cut square; the system "creates small gaps at the top of
  triangles" for ventilation (STAR page).
- Fixing: inside only (default), outside only, double layer (order two
  kits), or concealed; one or two layers, "3 or 4 layers" for more snow and
  wind (kit page; how-to page).
- Bend angles: not published. The kit is made for one geometry: "designed in
  a 3D space and manufactured using CNC equipment", ends "laser engraved",
  and each kit ships with a strut cutting scheme and drawings; the buyer
  must give the dome diameter at checkout (STAR page; kit page).
- Strut materials named: oak, impregnated wood, AISI, aluminium and
  galvanised steel profiles (STAR page).
- Load claim: snow to 3.3 kN/m2 is in `construction-systems.md` from the
  how-to page of 2026-12-08; it was not seen again on 2026-12-09 and is not
  repeated here as checked.
- Connector counts: 2V 1/2: 26; 3V 4/7: 61; 4V 5/8: 111 (kit pages;
  verified (crawl, 2026-12-09)).
- Warranty 2 years, manufacturing faults only (kit page; verified (crawl,
  2026-12-09)). Delivery to door in 3 to 4 weeks from Vilnius; the buyer
  gives the dome diameter at checkout; "we recommend the use of temporary
  supports" during assembly (crawl, 4V 5/8 page).

Prices, euro per kit (verified, archive 2026-11-01; verified (crawl,
2026-12-09) live on the 4V 5/8 page and in the product JSON for all three
kits: all 27 prices unchanged):

| Kit | Hobby Zn | Hobby AISI304 | Hobby RAL | Classic Zn | Classic AISI304 | Classic RAL | Pro Zn | Pro AISI304 | Pro RAL |
|---|---|---|---|---|---|---|---|---|---|
| 2V 1/2, 2 to 8 m | 145 | 240 | 260 | 230 | 370 | 345 | 420 | 600 | 550 |
| 3V 4/7, 3 to 9 m | 355 | 595 | 635 | 540 | 875 | 805 | 995 | 1,410 | 1,290 |
| 4V 5/8, 6 to 12 m | 765 | 1,285 | 1,375 | 1,225 | 1,985 | 1,835 | 1,810 | 2,565 | 2,345 |

Kits listed in the product sitemap (verified live; titles from the URL
slugs): icosahedral 2V 1/4, 1/2, 3/4 and sphere; 3V 2/7, 3/7, 4/7, 5/7 and
sphere; 4V 1/4, 3/8, 1/2, 5/8, 3/4 and sphere; 5V 1/2; 6V 1/3, 5/12, 1/2,
7/12, 2/3 and sphere; "hexa" 3V 2/5, 3/5, 4/5 and 6V 1/2; tetra; "quadro"
domes 7x7, 9x9, 10x10, 9x13.5 and 13.5x8.8 m. The product JSON (crawl,
2026-12-09) also lists a 1V 3/4 kit (1 to 5 m), ZOME kits 8V 1/2, 8V 3/4,
10V 1/2 and 10V 3/4 (6 to 12 m), the tetra kit as "Double Layer" (2 to
5 m), and each quadro kit in a STAR CLASSIC and a STAR PRO version.

Fits: square or rectangular timber (or metal profile) struts cut square,
screwed through the plate faces.

Patent: none found. Web searches and a Google Patents title search for
geodesic connectors with priority since 2006 found nothing from VikingDome;
the register searches by applicant name could not be run (Google Patents
refused further queries that day). Not verified on Espacenet or the
Lithuanian register.

## 2. VikingDome T-STAR (welded CNC nodes)

Page: [T-STAR](https://vikingdome.com/pages/t-star-connectors). Status: on
the live site 2026-12-09 (verified, read live). Sold in complete frames and,
as the product JSON shows (verified (crawl, 2026-12-09); this corrects "no
separate T-STAR price list was found"), as T-STAR connector kits for most of
the STAR geometries, priced by size (T-50, T-70), steel (S235, S355) and
coating (raw, Zn, RAL C3, RAL C5, Zn RAL C5M). Examples, euro per kit: 2V
1/2 T-50 from 2,288 (S235 raw) to 5,200 (S355 Zn C5M), T-70 from 3,661 to
8,320; 3V 4/7 T-50 from 5,368 to 12,200.

| Value | T50 | T70 | T100 | Source |
|---|---|---|---|---|
| Steel T profile | 50 x 50 mm | 70 x 70 mm | 100 x 100 mm or bigger | verified |
| Ash or oak struts | 50 x 50 or 50 x 70 mm or bigger | 70 x 70 or 70 x 120 mm or bigger | not listed | verified |
| Plate thickness, bolt or screw size | not published | not published | not published | |

- Build: "CNC equipment cut parts, arranged at precise angles and vectors,
  and welded to each other", numbered (verified). The page says the hubs are
  "connected with screws" to the struts (verified); `construction-systems.md`
  does not say how the struts are fixed.
- Materials: steel S235 to S355, stainless AISI304 to 316, aluminium 7076
  (verified; the page writes "7076"). "S235 can be used in non-critical
  structures up to 12 meters in diameter" (verified).
- Coatings: raw; Zn 100 microns; RAL C3 100 to 120 microns; RAL C5 180 to
  200 microns; C5M marine 260 to 360 microns in four layers (verified).
- Wood struts: glulam, ash or oak, "Product height 50-200 mm" (verified).
- Claim: snow loads up to 10 kN/m2, hurricanes to category V; optional
  Eurocode static calculation (verified, maker's claim).
- Geometries named: icosahedron, zome, octahedron, tetra, cylinder, egg,
  high and flat domes (verified).

Patent: none found (as for STAR).

## 3. Hubs (Build With Hubs Ltd, UK): acetal ball and socket hubs

Pages: [buildwithhubs.co.uk](https://buildwithhubs.co.uk/),
[part specs PDF](https://buildwithhubs.co.uk/downloads/hubs-part-specs.pdf)
(2017), [booklet PDF](https://buildwithhubs.co.uk/downloads/hubs-booklet.pdf)
(2016, also at the billigteknik.dk link in `construction-systems.md`),
[stick calculator](https://buildwithhubs.co.uk/stickguide.html),
[shop](https://shop.buildwithhubs.co.uk/).

Status: sold now. The live shop home page (2026-12-09) lists the DIY kit, a
"3v beta" kit, a 3/8 3V beta kit, spares, secure feet and caps, garden pods.
Prices read in 2025 archive copies (2025-08-09 and 2025-07-19): 2V DIY
Garden Dome Kit GBP 139.00, spare 5-way hub GBP 2.75. Live prices,
verified (crawl, 2026-12-09) in the shop's product JSON
(https://shop.buildwithhubs.co.uk/products.json): DIY Garden Dome Kit
GBP 148.00 (grey, red or blue balls; this corrects the archive's 139.00);
3v Geodesic Dome Hub Kit 3/8 Beta GBP 199.00 and 5/8 Beta GBP 239.00;
spare 5-way and 6-way hub GBP 2.75 each (unchanged); complete 5-way hub
(with metalwork, five balls, six screws) GBP 6.50, complete 6-way GBP
7.00; complete spare hub set for 2V (20 six-way, 6 five-way, no
metalwork) GBP 47.00; pack of 6 ball connectors GBP 2.00. Shipping to the
USA is suspended ("due to the cost of postage and tariffs"); a single DIY
kit to the EU "will come straight through to you without getting stopped
in customs" (crawl). The 3V kit texts say to "take 87mm off" a calculator's
lengths, one less than the 88 mm in the stick calculator script (both the
maker's; the difference is not explained).

All values from the part specs PDF (verified, drawings looked at), unless
noted:

| Part | Value | Source |
|---|---|---|
| Hub material | injection moulded, automotive grade UV-stabilised acetal | verified |
| 5-way hub | overall diameter 52.6 mm; height 14 mm; hub centre to ball centre 18 mm; mass 18 g | verified |
| 6-way hub | overall diameter 54.6 mm; height 14 mm; hub centre to ball centre 19 mm; mass 17 g | verified |
| Socket (both hubs) | 16 mm diameter (matches the ball); 12.5 mm dimension at the socket mouth on the top view; a 4 mm (5-way) and 3 mm (6-way) dimension at a socket, not labelled | verified (drawing) |
| Centre hole | 6.1 mm, for an M6 countersunk screw | verified |
| Ball connector | ball 16 mm; overall 30.4 mm; base to ball centre 25 mm; base flange 16 mm; 2 mm wall; 4.8 mm screw hole; 8 mm and 11 mm diameters on the drawing; mass 3.2 g; acetal | verified |
| Wood screw | 4.5 x 65 mm countersunk coated decking screw, head 7.5 mm, PZ2 | verified |
| Hub screw | M6 x 25 mm countersunk, hex socket, head 12 mm | verified |
| Locking plate | 30 mm diameter, 6 mm hole, 1.5 mm thick | verified |
| Metalwork | A2 (304) stainless; M6 wing nut; M6 hanging eyelet | verified |
| Hub centre to stick end | 43 mm (5-way), 44 mm (6-way): 18 or 19 plus 25 | derived from the drawing |
| Length taken by hubs per stick | 88 mm in total ("at 17deg (2V)") | verified: `js/stick-calculator.js` on the calculator page |
| Stick lengths | short = 0.54653 R minus 88 mm, long = 0.61803 R minus 88 mm | verified: same script |
| Stick width | up to 32 mm without tapering; taper wider sticks | verified: booklet p. 10 |
| Pilot hole | 2 to 3 mm, 35 mm deep, in hardwood | verified: booklet p. 11 |
| Dome size | 2 to 5 m examples; 5 m recommended limit; a 6 m dome built with 19 x 32 mm battens; calculator warns above 5,500 mm and refuses below 600 mm | verified: booklet pp. 8 to 9; calculator script |
| Weight limit | stick under 500 g, total under about 30 kg | verified: booklet p. 9 |
| Base posts | 70 mm wide or less if the hub lies flat; two balls 3 mm apart if it stands | verified: booklet pp. 12 to 14 |
| 2V kit contents | 6 five-way, 20 six-way hubs, 130 ball connectors, 130 wood screws, 26 locking plates, hub screws, wing nuts, 1 eyelet, Allen key (4 mm per the FAQ) | verified: booklet p. 5; FAQ |
| Angles | not fixed: ball joints, clamped after the build; one hub pair serves any 2V diameter | verified: how hubs work page; booklet |

Fits: sticks (battens, dowels, broom handles) up to 32 mm; the dome is a
garden structure ("not climbing frames", not for public spaces; booklet p. 3).

CAD: "simplified but dimensionally accurate" Parasolid (`.x_t`)
and STL models of both hubs and the ball, in
[hubs-cad-models.zip](https://buildwithhubs.co.uk/downloads/hubs-cad-models.zip)
(verified: the archive lists six files dated 2017; it has no licence file).
The booklet says "© Build With Hubs Ltd. All rights reserved." and that
"hubs" and the hub icon are trademarks. So the models are not open; use the
published numbers, not the files.

A third party, user 3DMason, uploaded the same models to Printables
([998685](https://www.printables.com/model/998685)) marked "Creative Commons,
Attribution, Share Alike" (verified via the Printables API). That licence
was set by the uploader, who also writes that the models are by hubs; it
does not come from the maker. The same uploader's own
[Improved Geodesic Dome Hubs](https://www.printables.com/model/998686) is
marked CC BY-SA (verified).

Patent: none found (web search, Google Patents title search). Not checked on
the UK IPO register.

## 4. Natural Spaces Domes Super-Lok and Ultra-Lok

Page: [components](https://naturalspacesdomes.com/dome-system/pricing-and-planning/components/)
(verified live 2026-12-09); brochure
[NSD-AAD-13-14.pdf](https://nsdomes.s3.us-east-2.amazonaws.com/wp-content/uploads/2017/09/NSD-AAD-13-14.pdf).

Status: sold now as connector kits per dome (hubs, sleeves, bolts,
templates, manual), ordered by phone or email; price tables dated March 2025
on the page. Hubs are not offered one by one on the page.

| Value | Source |
|---|---|
| Hub: one-piece extruded high-strength aluminium, three integral reinforcing spokes, slot round the perimeter | verified |
| Hub diameter, height, slot width and depth | not published (photos only) |
| Anodised hubs for sea coasts: USD 3.75 extra per hub | verified |
| Sleeve: "very heavy gauge" formed steel, epoxy coated (zinc plated in the older brochure) | verified |
| Sleeve gauge and dimensions | not published |
| Sleeve to strut: four 1/2 in bolts, zinc plated, 1/2 x 2-1/4 in | verified |
| Lock pin: zinc plated 3/8 x 4-1/2 in grade 5 hardened bolt, driven along the hub | verified |
| Struts: 2x8 (#1 southern pine named in the tests) | verified |
| Ultra-Lok: larger sleeve, bolts further apart and asymmetric; at every riser corner on a 3x10 #1 Douglas fir post (kit buyers: triple 2x10) | verified |
| Tests: wood split above 15,000 lb (Super-Lok; the brochure says 8,000); Ultra-Lok over 20,000 lb | verified (maker's claims) |
| Engineering claim: 100 psf ground snow, 150 mph wind (2014) | verified (maker's claim) |

Connector kit prices, USD, full dome and with 1 to 6 openings (verified,
picture "March 2025"):

| Dome | Super-Lok full | Ultra-Lok full |
|---|---|---|
| 2V 26 to 29 ft, mid, sawtooth riser | 5,453 | 6,701 |
| 2V 16 to 29 ft, mid, flat-top riser | 5,694 | 7,046 |
| 3V 30 to 40 ft, low profile | 10,001 | 12,475 |
| 3V 30 to 40 ft, high profile | 13,279 | 16,667 |
| 4V 41 to 50 ft, low profile | 15,361 | 19,252 |
| 4V 42 to 51 ft, mid profile | 19,676 | 24,787 |
| 5V 54 to 60 ft, mid profile | 27,246 | 34,442 |

Each opening takes about USD 311 (Super-Lok) or 397 (Ultra-Lok) off (read
from the same tables). 6V domes are sold only as complete shells.

Patent: US4262461, expired 1999 (see `patents.md`); the page still calls it
"patented".

## 5. Others listed by Domerama, and other makers found

| Product | Status 2026-12-09 | Facts found | Source |
|---|---|---|---|
| **Starplate** (Stromberg's) | Not found for sale. The Stromberg's category "Starplate Building Kit" exists but lists no product; the old product URL redirects to a category; the Mann Lake listing is 404. Second-hand sets on eBay (snippet). | Set of 11 heavy-gauge galvanised steel plates with channels for 2x2, 2x3 or 2x4; 25 equal struts; 50 5/16 in carriage bolts, nuts and washers needed; struts up to 9 ft. Gauge, channel sizes, angles: not published. | verified: [Stromberg's blog](https://www.strombergschickens.com/blog/starplate-building-system/) |
| **Ohme cast aluminium hub** | Unknown: oldmoldy.com did not answer. | Wayback copy of 2019-07-15: cast connectors for domes 12 to 48 ft, accepting square-cut lumber, sold with cutting templates. No sizes. | verified (archive 2019-07-15): [oldmoldy.com](http://web.archive.org/web/20190715200413/http://www.oldmoldy.com:80/Geodesic_Domes.php) |
| **Domemade** stainless brackets | Gone: domemade.co.uk is a parked domain. | Laser cut stainless brackets, four types of nuts and bolts (Domerama's text only). | verified (parked page); description from [Domerama](https://www.domerama.com/dome-basics/geodesic-dome-hub-connectors/) |
| **Pence pipe hub** | Not a product: a 1960s method. | 4 in steel pipe sections, 5/8 in steel band, 2x5 in struts with 3/4 in holes 3 in from each end, 1/8 in end plates (Domebook 2 p. 40 as quoted by Domerama). | verified on Domerama, Domebook not read |
| **Screw discs** | Not a product: a DIY flat disc screwed to each strut. | No sizes. | Domerama |
| **Lotus Domes** (Malvern, UK; Vallejo, CA) | Sells complete domes (4 to 20 m, 3V 3/8 up to 14 m, 4V 16 to 20 m); hubs not sold separately. | Hubs machined from "a tough engineering plastic"; galvanised steel poles held by ball-lock pins; embedded lock nut for eye bolts (M12 per Domerama). Sizes not published. The site says "unique patented hub design"; no such patent was found (US9783983B1 "Lotus dome" is by Richard Fairbanks, unrelated). | verified: [hubs](https://lotusdomes.co.uk/geo-dome-hubs/), [sizes](https://lotusdomes.co.uk/dome-sizes/) |
| **Sonostar** (USA) | Site live. | PVC hubs for PVC pipe: standard hubs for 1/2 in schedule 40 PVC (1.25 in bolts); Mega Hubs for 1 in PVC inside or 1-1/2 in PVC over the arms (1.75 or 2.25 in bolts). 2V hub kits 10 four-way, 6 five-way, 10 six-way plus spares, USD 219.99 (standard) or 299.99 (mega), catalogue 2022. Arm sizes and angles not published (Domerama says "10 degree curvature"). Patent: none found. | verified: [catalogue 2022](https://cdn.shopify.com/s/files/1/1592/5131/files/sonostar_catalog_2022_v8.pdf) |
| **Thunder Domes** (USA, sheet metal hubs for 2x4 and EMT) | Listings gone (reach.dog answers 410); thunderdomes.com is a placeholder. | 1V kit of 11 laser cut steel hubs for 2x4; strip brackets of 1/8 in hot rolled strip; 3V hub kit USD 1,199.99 | snippet only |
| **Panda Domes** 2V hub kit | Only a marketplace listing found. | 26 galvanised steel hubs, domes 10 to 16 ft | snippet only |
| **Simpson Strong-Tie GT gazebo connectors** | Not checked. | Named by Domerama for small timber hubs. | Domerama |
| **Good Karma Domes** | Owner died in February 2020 (memorial on the site); not a hub maker. | | verified: [goodkarmadomes.com](https://www.goodkarmadomes.com/) |

## 6. Open and printable designs

Licence names exactly as the hosting site gives them.

| Design | Host and id | Licence | What it is | Source |
|---|---|---|---|---|
| Customizable Geodesic Dome Connectors, xC0000005, 2017 | [Thingiverse 2475567](https://www.thingiverse.com/thing:2475567) | page metadata `http://creativecommons.org/licenses/by/4.0/` (the licence badge itself was not seen) | OpenSCAD hubs and strut connectors for 1V or 2V, strut size and shape as parameters | verified (metadata) |
| domekit, EFFALO, 2011 | [Thingiverse 8985](https://www.thingiverse.com/thing:8985) | page metadata `http://creativecommons.org/licenses/by/4.0/` (CC BY 4.0 did not exist in 2011, so Thingiverse may show a remapped value; the badge was not seen) | ball and socket hub, strut caps with thumbscrew (domekit.cc, which no longer answers) | verified (metadata) |
| Geodesic Dome Connector, Bogdan style, ashpool, 2022 | [Printables 175330](https://www.printables.com/model/175330) | "Creative Commons, Attribution, Noncommercial" (CC-BY-NC) | clip connector for 25 x 36 mm planks cut square; built a 3V 3/4 dome of 3.8 m | verified (Printables API) |
| geodesic hub v4, dav88, 2022 | [Printables 186228](https://www.printables.com/model/186228) | "Creative Commons, Attribution" (CC-BY) | print-in-place hinged hub for a model dome | verified (Printables API) |
| Improved Geodesic Dome Hubs, 3DMason, 2025 | [Printables 998686](https://www.printables.com/model/998686) | "Creative Commons, Attribution, Share Alike" (CC-BY-SA) | 5- and 6-way hubs for hubs-type balls, with caps | verified (Printables API) |
| domehome, ejeklint, 2015 | [GitHub](https://github.com/ejeklint/domehome) | none (no licence file; GitHub reports no licence, so all rights reserved) | OpenSCAD fixed-angle 2V 1/2 connectors for 20 x 1.5 mm aluminium tube; add 40 mm per strut | verified (GitHub API, README) |

The "Hubs" models on Printables are in section 3.

## 7. Patents on connectors in this file

| Patent | Product | Status (Google Patents) |
|---|---|---|
| US4262461 | Natural Spaces Super-Lok | expired 1999 (`patents.md`) |
| US4370073A, Dale A. Ohme, filed 1980-09-23, granted 1983-01-25 | Ohme hub ("single integrally cast unit", flange pairs holding the struts) | Expired, lifetime (verified) |
| none found | VikingDome STAR, T-STAR; Hubs; Lotus Domes; Sonostar | |

Active US patents met in the search that are not tied to any product above
(listed so a later design can be checked against them): US11486129B1
(Garvey, 2020, ring connector), US11549255B2 (VivaGrow, 2019, adjustable
angle hub for tubes), US9328502B2 (Neville and Haddock, 2013, hub with strut
bands holding struts without threaded fasteners). Expired: US8820006B2,
US8782965B2 (fees); US20190154079A1 abandoned. All verified on their Google
Patents pages; Google's legal status is its own assumption. A patent binds
only in the country that granted it.

## For the workbench

A catalogue entry would pick a construction (the existing connector kinds)
and fill its parameters from published numbers, leaving the rest as
defaults that the report names as defaults.

**Common fields for every entry:** `maker`, `product`, `variant`, `url`,
`checked` (date), `kind` (one of the workbench's connector types),
`dome_max` (mm), `section_min` and `section_max` (w x d, mm), `finish`
choices, `price` with currency and date, and per value a `source` tag
(verified, archive, snippet, default). The cut list and report should print
which values are defaults.

**VikingDome STAR** maps to `StarPlate` / `StarParams`. Published:
`section_min` per strength (20 x 20, 45 x 45, 45 x 60), screws per arm
(2, 2, 5 staggered), `layers` (inner, outer, both, plus 3 or 4 layers),
`dome_max`, finishes, counts per kit. Needs a new `screws_per_arm` and a
`stagger` flag. Screw size for Classic: 5.5 x 40 mm, the screw VikingDome
lists with STAR Classic in its own complete domes (crawl, 2026-12-09); for
Hobby and Pro unpublished. Defaults remain for `thickness`, `arm`, screw
spacing and gap: unpublished. Asking VikingDome for a drawing of one plate
per strength would close this.

**VikingDome T-STAR** has no workbench type yet: a welded node of plates
for T profiles or hardwood. Parameters: `size` (T50, T70, T100 giving the
profile and strut sections above), steel grade, coating class. Plate
thickness and fastener sizes are unpublished.

**Hubs** maps to the printed hub type, but as a fixed part, not a generated
one: `hub_ways` (5, 6), `hub_diameter` (52.6, 54.6), `hub_height` (14),
`ball_offset` (hub centre to ball centre: 18, 19), `ball_diameter` (16),
`ball_reach` (base to ball centre: 25), `screw` (4.5 x 65), `stick_max`
(32). These alone set each stick's length: chord minus (18 + 25) minus
(19 + 25) at its two ends, which reproduces the maker's 88 mm on 2V.
Angles are free (ball joints), so frequency is not limited by the part, but
the maker sells only 2V and 3V kits and recommends 5 m at most. Model the
hub as a disc with sockets from these numbers; do not import the maker's
CAD (all rights reserved).

**Natural Spaces Super-Lok** would be a new type (grooved cylinder hub,
U-channel sleeve). Published: four 1/2 x 2-1/4 in bolts per sleeve, one
3/8 x 4-1/2 in pin, 2x8 struts, 3x10 corner posts. Unpublished: hub
diameter and height, slot sizes, sleeve gauge, length and bolt pattern. Not
buildable from published numbers without asking the maker or measuring a
part.

**Sonostar** would need a PVC tube type (struts over or inside the hub
arms). Pipe sizes are known (1/2, 1, 1-1/2 in schedule 40); arm length and
angles are not.

## Not verified

- VikingDome STAR plate thickness, arm length and width, hole size and
  pitch, bend angles, and the screw size for Hobby and Pro: not published
  anywhere found, also not in any kit or complete-dome text in the live
  product JSON (crawl, 2026-12-09). The 3.3 kN/m2 snow claim for STAR was
  not seen again; in the product JSON 3.3 kN/m2 appears only in the snow
  classes of the Aura and polycarbonate domes, other product lines.
- The STAR system page itself (diameters per strength on that page, the
  outline drawings, the screw wording): the URL now serves the kit
  collection, so those values rest on the 2025-12-14 archive copy only.
- Hubs: no page was blocked in the crawl follow-up; the 87 mm against
  88 mm difference is not explained by the maker.
- The meaning of the unlabelled 4 mm and 3 mm and 12.5 mm dimensions on the
  Hubs drawings.
- Natural Spaces hub and sleeve dimensions.
- Starplate current availability beyond Stromberg's and Mann Lake; plate
  gauge and channel width.
- Ohme hub: whether still made; any dimensions.
- Thunder Domes and Panda Domes: snippet only.
- Thingiverse licences: metadata only, badge not seen.
- Patents: applicant searches on Google Patents could not be run (refused
  that day); nothing checked on Espacenet, the UK IPO or the Lithuanian
  register. Lotus Domes' "patented hub" claim is unconfirmed.
- Not researched: Geo (Bogdan Isopescu's Kickstarter connector), Vertex
  hubs (vertexhubs.com is for sale), Atlantic Domes, geosota.ru, Simpson GT
  connectors, Etsy and Amazon generic kits beyond the two snippets above.
