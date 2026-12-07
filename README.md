# Bone Scaffold & Biomaterial Workbench

A single-file, local-first web application for designing porous 3D bone tissue engineering scaffolds, calculating hydrogel/ceramic formulations, planning well-plate experiments, running in-silico release/mechanics simulations, and managing a private research & citation library.

**Privacy-first architecture:** This repository hosts only the empty workbench application. Every scaffold setting, formulation batch log, plate plan, imported paper, and research note is stored strictly inside your own browser (`localStorage`) — nothing is ever sent to GitHub or a remote database.

---

## Four Live-Linked Tabs (`Lattice Scaffold Designer.html`)

1. **Tab 1 — Lattice Scaffold Designer**
   - Smooth watertight TPMS lattices (**Gyroid**, **Gyroid sheet**, **Diamond**, **Schwarz P**) with exact flat `Z = 0` / `Z = H` caps, pinch-free handling ring joins, floating-fragment cleanup, optional bottom vent slots & top orientation notch, and crisscross log-pile mode (round rods or square struts).
   - Presets for Corning Costar 12- and 24-well plates, nozzle diameter selector (`0.2 / 0.4 / 0.6 / 0.8 mm`), percolation **pore throat** & **minimum printable wall thickness**, exact **surface area (`cm²`)** & **ISO 10993-12 extraction volume**, void & minimum submersion medium volume.
   - Live Three.js 3D preview with Horizontal (`Z`) / Vertical (`X`) section slicing, well & medium-depth overlay, **Post-print gravimetric porosity checker**, and 1-click `.stl` / `.zip` export.
2. **Tab 2 — Formulation & Batch Calculator**
   - Live-synced with Tab 1's scaffold void or bulk volume and Tab 3's gel well count.
   - Weigh-out recipes on `% w/v` or `% dry wt` basis for low-/high-acyl gellan gum, hydroxyapatite (HA), and gallium-doped bioactive glass (`mol%` or `wt% Ga₂O₃`), plus ionic crosslinker calculations, `mg bioglass / mL` alkaline pH risk alerts, Ga³⁺ concentration ceiling, tailored mixing protocol, 4-group factorial preset, and local versioned batch log with CSV & JSON import/export.
   - Clean 1-page `@media print` wet-lab bench sheet layout.
3. **Tab 3 — Plate Planner & In-Silico Simulator**
   - Click-and-drag Corning 12-well / 24-well plate planner with `n ≥ 3` statistical replicate checks, auto-calculated scaffold/gel/cell/medium prep totals, CSV export, and printable bench map.
   - **Sim 1 — Ga³⁺ Release & Therapeutic Window:** Weibull–Korsmeyer–Peppas kinetics with bioavailable leachable fraction, periodic media-refresh sawtooth drops, hover crosshairs, and an **ICP-OES experimental data overlay & curve fitter** (`t₅₀`, `n`, `R²`, `RMSE`).
   - **Sim 2 — Biomechanics, Darcy Permeability & O₂ Transport:** Gibson–Ashby lattice vs. with-ring axial modulus benchmarked against human trabecular bone (`50–500 MPa`), Kozeny–Carman Darcy permeability, static O₂ diffusion depth check, and interactive porosity sweep.
4. **Tab 4 — Research & Citations (100% Browser-Local)**
   - **1-click First-Time Starter Pack (`starter_papers.js`):** instantly loads a focused baseline of 21 public peer-reviewed primary biomaterial papers (`≥ Dec 2023`, Gellan Gum / HA / Gallium Bioactive Glass / Osteosarcoma) auto-organized into color-coded research pillars, plus **`.ris` file import** (PubMed, Scopus, Zotero), **DOI auto-lookup** via Crossref, and manual entry with automatic deduplication.
   - **Organization, Find PDF & Bulk Workflow:** interactive category pill bar with live counts, custom categories (e.g. thesis chapters), collapsible **Group by** views (Category / Reading status / Publication year / Source type / Flat), **Detailed vs. Compact** density toggle, 1-click **Find PDF** (Google Scholar & Europe PMC) links, and a **Bulk Action Bar** (select all, bulk move, bulk status, bulk NotebookLM, bulk `.ris` export, or bulk delete).
   - **Chapter 2 Literature Comparison Matrix:** structured per-paper extraction fields (*Material/System*, *Cell Line/Model*, *Dose/Porosity/Modulus*, *Key Finding*) editable inside any card drawer or inline in the spreadsheet-style **Compare Matrix** view, with 1-click **Copy Markdown table** and **Export Matrix CSV**.
   - **Thesis Citation Guardrails & Backup Safety:** configurable publication cutoff date (default `2023-12-01`), Primary / Review / Thesis / Preprint / Needs PDF tagging, **Harvard UK / Vancouver / APA 7th** citation formatter (per paper, per category group, or filtered list), Zotero-ready **`.ris` export** (preserving notes in `N1`), private **Research Notebook** scratchpad, and **Full 4-Tab Workspace Backup / Restore (`.json`)** with a live backup reminder pill.

---

## Using Locally or via GitHub Pages

- **Run locally:** Download and double-click `Lattice Scaffold Designer.html` in any modern browser.
- **Host on GitHub Pages:** Open **Settings → Pages** → **Deploy from a branch** → `main` → `/ (root)` → **Save**. `index.html` automatically redirects to the workbench.
- **Back up your private data:** Use **Backup all 4 tabs (.json)** in Tab 4 before clearing browser cache or moving to another computer.

---

## Caveats
- All in-silico simulations are reduced-order analytical models for experimental planning and hypothesis testing — calibrate and validate experimentally (ICP-OES, ASTM F2150 compression testing, micro-CT, ISO 10993 cytotoxicity assays).
- FDM prints are non-sterile off the build plate; always follow your institution's approved sterilisation and cell-culture protocols.
