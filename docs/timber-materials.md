# Timber materials: sources for `freecad/dome/materials.py` (researched 2026-12-09)

The values are in the code, table by table, each entry naming its source.
This file lists the sources and what could not be verified.

## Sources

- S1 Svenskt Trä, Dimensionering av träkonstruktioner Del 2 (2019): SS-EN 338:2016,
  SS-EN 14080:2013, SS-EN 12369-1/-2, EC5 Tables 2.3, 3.1, 3.2.
  https://www.svenskttra.se/siteassets/5-publikationer/pdfer/dimensionering-av-trakonstruktioner2-2019.pdf
- S2 Blueprints (open source Python), EN 338:2016 Tables 1 to 3 (secondary; the only
  source for C45, C50 and the D classes here).
  https://github.com/Blueprints-org/blueprints/tree/main/blueprints/codes/eurocode/en_338_2016/chapter_5_classification_of_structural_timber
- S4 Svenskt Trä, Limträhandbok Del 2 (2018), Tables 1.1, 1.2, 1.4.
  https://www.svenskttra.se/siteassets/5-publikationer/pdfer/limtrahandbok-del-2-svenska-2018.pdf
  (structuralbasics.com gives GL28h ft,0,g,k 22.3; S1 and S4 give 22.4, used here.)
- S6 Svenskt Trä, KL-trähandbok (2017): generic CLT values, layups, kmod, kdef.
  https://www.svenskttra.se/siteassets/5-publikationer/pdfer/svt-kl-trahandbok-2017.pdf
- S7 KLH ETA-06/0138 (2021, a copy):
  https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.0203.4067-0002/b_NL.IMRO.0203.4067-0002_bd15.pdf
- S8 Stora Enso ETA-14/0349 (2020, a copy; the 2023 version could not be fetched):
  https://www.cltcz.info/wp-content/uploads/CLT_ETA-14-0349_en.pdf
- S10 Binderholz ETA-06/0009 (2022): https://www.dibt.de/pdf_storage/2022/ETA-06!0009(8.03.04-17!21)e.pdf
- S11 Holmen (Martinsons) KL-trä, type approval SC0665-17, no ETA found: fr 0.7 (C24), 0.6 (C14).
  https://int.holmen.com/globalassets/travaror/certifikat-och-markning/kl-tra-massivtra-for-byggsystem-2022-09-15.pdf
- S12 Södra KL-trä, ETA-24/1212 (ETA text not read): https://www.sodra.com/_download/sp/tekniska_specifikationer_kl-tra.pdf
- S13 Boverket BFS 2024:6, Table 3:14 (gamma_M): https://rinfo.boverket.se/BFS2024-6/pdf/BFS2024-6.pdf
- S16 Metsä Kerto LVL mechanical properties 4/2024:
  https://www.metsagroup.com/globalassets/metsa-wood/attachments/kerto-lvl-manual/en/metsa_kertolvl_mechanical_properties.pdf
- S17 Handbook of Finnish Plywood (2002): https://koskisen.fi/wp-content/uploads/materials/Handbook-of-Finnish-Plywood.pdf
- S18 Swedish Wood, Design of timber structures Vol. 2, p. 9 (kh): solid min((150/h)^0.2, 1.3)
  for h < 150 mm; glulam min((600/h)^0.1, 1.1) for h < 600 mm; LVL min((300/h)^s, 1.2).
- S19 FreeCAD source: OrthotropicLinearElastic model UUID b19ccc6b-a431-418e-91c2-0ac8c649d146,
  properties YoungsModulusX/Y/Z, ShearModulusXY/XZ/YZ, PoissonRatioXY/XZ/YZ.

## Notes

- Common in Sweden: C14 and C24 solid timber (C18, C30, C35 also); glulam GL30c above
  all, GL28cs (42 to 78 mm wide), GL28hs, GL30h (S1, S4).
- CLT has no strength classes (EN 16351); values per maker's ETA. kmod as glulam in
  service classes 1 and 2, not allowed in 3; kdef 0.85 / 1.1 up to 7 layers (S6). Design
  by EC5 Annex B (gamma method) or shear analogy.
- gamma_M (Sweden, S13): solid 1.3; glulam, CLT, I-joists 1.25; LVL, plywood, OSB 1.2;
  connections 1.3. Equal to the EC5 recommended values.
- SS-EN 1995-1-1:2025 (second generation, with CLT and LVL) is published by SIS; the first
  generation is withdrawn by 30 March 2028; BFS 2024:6 still cites the 2004 edition.
- FreeCAD's CalculiX writer reads only isotropic elastic values, so an orthotropic card is
  information there until a writer uses `*ELASTIC, TYPE=ENGINEERING CONSTANTS` (GridForge,
  docs/gridforge.md). FreeCAD's model file gives PoissonRatioYZ the unit "Pressure" (a typo
  upstream).

## Not verified

- The EN 338:2009 table (no free source), so the 2009 to 2016 changes per value.
- Poisson ratios and separate radial and tangential E90 and G: no standard gives them;
  `fcmat()` leaves Poisson ratios out.
- ksys = 1.1 (EC5 6.6(2)) read only in a software vendor's summary.
- Södra's ETA values; Stora Enso's rolling shear formula in full.
