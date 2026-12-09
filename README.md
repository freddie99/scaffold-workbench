# Bone Scaffold & Biomaterial Workbench

A self-contained, browser-local web application for designing watertight porous 3D bone tissue engineering scaffolds, calculating hydrogel/ceramic formulations, planning well-plate experiments, running reduced-order analytical release/mechanics models with experimental curve fitters, and managing a local citation library.

**Storage & network disclosure:** All scaffold settings, formulation batch logs, plate maps, calibration constants, imported papers, and research notes are stored strictly inside your browser's `localStorage` (no backend server or remote database). `Three.js` loads directly from local `vendor/` first (falling back to CDN only if `vendor/` was not copied alongside the HTML), `IBM Plex` fonts load non-blockingly, and external API calls occur only when you explicitly trigger a Crossref / OpenAlex DOI or abstract lookup.

---

## Key Capabilities & Scientific Integrity Guardrails

- **Watertight SDF Crisscross (`logpile`) Engine:** Crisscross round-rod and square-strut scaffolds use an implicit Signed Distance Field marched through the same Marching Tetrahedra + connected-component pipeline as TPMS lattices, producing a single watertight manifold solid whose STL triangle volume, surface area, and porosity match the on-screen readouts.
- **Connectivity-Checked Graded & Blended TPMS + Voigt/Reuss Mechanics:** Radial (*Cortical-to-Trabecular*) and Axial Z (*Osteochondral*) gradients evaluate 3D Euclidean Distance Transforms and 6-connected periodic percolation across intermediate blend weights (`w = 0, 0.25, 0.5, 0.75, 1.0`), while Tab 3 Sim 2 integrates 32 spatial shells using **Voigt parallel area-weighting** for radial gradients and **Reuss harmonic series weighting** (with weakest-layer yield) for axial Z-gradients.
- **Unified Model Constants & Assumptions Registry (Tab 3):** Consolidates all polymer and topology parameters into a single registry (`window.__WORKBENCH_CONSTANTS`) displayed in the UI, explicitly distinguishing peer-reviewed / standard constants (**Cited**), user-fitted experimental values (**Calibrated ✓**), narrowed planning target bands (**Chosen band**), and editable hypothesis-planning defaults (**Assumption**).
- **ASTM F2150 Compression Fitter & Micro-CT / Optical Pore-Size QC:**
  - **Tab 3 Sim 2:** Paste measured lattice compression coupons (`measured_porosity_%, modulus_MPa`, using weighed gravimetric porosity with `Ring = 0 mm`) to fit Gibson–Ashby `C_E` and `m_E` (`R²`, `RMSE`) scoped to your active **topology + filament + nozzle**, updating both Sim 2 and Tab 1's **Inverse Pareto Target Optimizer**.
  - **Tab 1 Post-Print QC:** Enter optional micro-CT or optical-microscopy pore size (`µm`) and select which metric was measured (*mean pore size*, *largest opening / max inscribed sphere*, *narrowest pore throat*, or *both*) alongside dry mass to check dimensional fidelity, slicer flow adjustments, and per-wall **X-Y Hole / Contour Compensation (`mm`)**.
- **Copyright-Clean Starter Pack & Hardened Security:** `starter_papers.js` stores bibliographic metadata and DOIs only (no synthetic geometry presets or bundled publisher abstracts), with 1-click on-demand abstract retrieval from OpenAlex / Crossref, strict `https?://` URL sanitization on `.ris` imports, DEFLATE-compressed `.zip` exports (`CompressionStream`), and debounced backup edit tracking.

---

## Four Live-Linked Tabs (`Lattice Scaffold Designer.html`)

1. **Tab 1 — Lattice Scaffold Designer**
   - Watertight TPMS lattices (**Gyroid**, **Gyroid sheet**, **Diamond**, **Schwarz P**), radial/axial functional grading & topology blending, and watertight SDF crisscross mode (round rods or square struts) with flat `Z = 0` / `Z = H` caps, handling ring, bottom vent slots, and top orientation notch.
   - Corning Costar 12- and 24-well presets, nozzle printability checks (`0.2 / 0.4 / 0.6 / 0.8 mm`), exact percolation **pore throat** & **minimum wall thickness**, exact **surface area (`cm²`)** & **ISO 10993-12:2021 Table 1 solid-frame extraction volume**, **Inverse Pareto Target Optimizer**, **Post-print gravimetric & micro-CT / pore-size QC checker**, uncompressed binary `.stl` export, and DEFLATE-compressed `.zip` bundle export (`.stl` + lab settings `.txt`).
2. **Tab 2 — Formulation & Batch Calculator**
   - Live-synced with Tab 1's scaffold void or bulk volume and Tab 3's gel well count.
   - Weigh-out recipes (`% w/v` or `% dry wt`) for low-/high-acyl gellan gum, hydroxyapatite (HA), and gallium-doped bioactive glass (`mol%` or `wt% Ga₂O₃`), ionic crosslinker calculations, `mg bioglass / mL` alkaline pH risk alerts, `Ga³⁺` concentration ceiling, **ISO 10993-12:2021 Table 1 porous-hydrogel dry-mass extraction volume (`0.1 g/mL` or `0.2 g/mL` + measured swell absorption in `mL/g`)**, mixing protocol, and versioned batch log.
3. **Tab 3 — Plate Planner & In-Silico Simulator**
   - Corning 12-well / 24-well plate planner with `n ≥ 3` replicate checks, prep totals, CSV export, and printable bench sheet.
   - **Sim 1 — Ga³⁺ Release & Therapeutic Window:** Weibull–Korsmeyer–Peppas kinetics with assumed bioavailable leachable fraction, periodic media-swap sawtooth drops, and an **ICP-OES experimental data overlay & curve fitter** (`t₅₀`, `n`, `R²`, `RMSE`).
   - **Sim 2 — Biomechanics, Darcy Permeability & O₂ Transport:** Gibson–Ashby scaling + Voigt ring-stiffening check + **ASTM F2150 compression coupon fitter** (per topology, filament & nozzle), Kozeny–Carman Darcy permeability, static O₂ diffusion depth check, and unified **Model Constants, Literature Sources & Planning Assumptions** table.
4. **Tab 4 — Research & Citations**
   - **21-Paper Metadata Starter Pack (`starter_papers.js`):** peer-reviewed primary biomaterial papers (`≥ Dec 2023`), `.ris` import/export, Crossref DOI lookup, on-demand OpenAlex/Crossref abstract fetch, Harvard UK / Vancouver / APA 7th citation formatting, Chapter 2 Comparison Matrix, Research Notebook, and 4-tab `.json` workspace backup/restore.

---

## Air-Gapped / Offline 3D Preview

`Lattice Scaffold Designer.html` loads `./vendor/three.min.js` (`r128`) and `./vendor/OrbitControls.js` (`0.128.0`, MIT licence in `vendor/LICENSE`) locally first so offline or air-gapped lab PCs render instantaneously with zero CDN timeout delay; if `vendor/` is missing, an inline guard automatically falls back to CDN. Google Fonts loads asynchronously (`media="print"` swap) and falls back cleanly to `system-ui` / `ui-monospace`.

---

## Running the Regression Suite

Run the zero-dependency Python 3 verification suite from the repository root:

```bash
python3 tests/verify_workbench.py
```

Verifies HTML/JS lexical & DOM integrity, local-first `vendor/` asset order, persisted QC & Pareto settings, `starter_papers.js` schema & copyright cleanliness, `Ga₂O₃` molar-to-weight & ISO 10993-12 swell math, Voigt/Reuss graded biomechanics bounds, watertight 2-manifold mesh topology, and `.ris` URL sanitization.

---

## Caveats
- All in-silico models (Weibull–Korsmeyer–Peppas release, Gibson–Ashby cellular solid scaling, Kozeny–Carman permeability, and static O₂ diffusion thresholds) are reduced-order analytical models for experimental planning — calibrate and validate experimentally (ICP-OES, ASTM F2150 / ISO 13314 compression testing with `Ring = 0 mm`, micro-CT, and ISO 10993 cytotoxicity assays).
- FDM prints are non-sterile off the build plate; always follow your institution's approved sterilisation and cell-culture protocols.
