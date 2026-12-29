# Wolfram Mathematica Neutron-Star Demo

> **Public Showcase & Video:** https://zuwasi.github.io/Public-html-pages/neutron-star-mantiq-demo/  
> **Primary Paper:** D. D. Ofengeim, P. S. Shternin & T. Piran, *Phys. Rev. D* **110**, 103046 (2024) — [DOI](https://doi.org/10.1103/PhysRevD.110.103046) | [arXiv:2404.17647v2](https://arxiv.org/abs/2404.17647) | [Zenodo Ref. 53](https://doi.org/10.5281/zenodo.12819983) | [CompOSE](https://compose.obspm.fr/)

Reproducible Wolfram Language 15.0.1 + Lean 4.16.0 demonstration built directly from:

> D. D. Ofengeim, P. S. Shternin, and T. Piran, *A three-parameter characterization of neutron stars' mass-radius relation and equation of state*, Physical Review D **110**, 103046 (2024).  
> DOI: `10.1103/PhysRevD.110.103046` | arXiv: `2404.17647v2` | Zenodo Ref. [53]: `10.5281/zenodo.12819983` (CC-BY-4.0)

## What This Project Reproduces

1. **Universal Eq. (1) Mass-Radius Relation:** Symbolic, numerical, and interactive Wolfram Language implementation (`src/NeutronStarDemo.wl` and `NeutronStarDemo.nb`) over the paper's scientific domain \(1\,M_\odot \le M \le M_{\mathrm{TOV}}\).
2. **Three Figure 2 EoS Presets:** Nucleonic `PCPFDDG(BSk24)` (blue), hyperonic `OGHF(NL3ωρ)` (green), and hybrid `BFH(QHC19-A)` (red), with exact Table A1 parameters, \((R_{\mathrm{TOV}}, M_{\mathrm{TOV}})\) cross markers, and canonical \(1.4\,M_\odot\) evaluations.
3. **Live Interactive Explorer (`Manipulate`):** Three labeled sliders (\(M_{\mathrm{TOV}}, R_{\mathrm{TOV}}, r_{1/2}\)), one-click Table A1 preset buttons, live parameter and \(R(1.4\,M_\odot)\) readout, and fixed axes.
4. **Empirical Benchmark Against CompOSE Exact M-R Sequences:** Quantified relative radius residuals \(\delta R(M) = 100(R_{\mathrm{fit}} - R_{\mathrm{ref}})/R_{\mathrm{ref}}\) for `PCP(BSK24)` (CompOSE ID 253, \(N=139\)) and `BFH(QHC19-A)` (CompOSE ID 150, \(N=99\)), with explicit transparent handling of author-private hyperonic `OGHF(NL3ωρ)` (Ref. [72]).
5. **Semi-Analytic Inverse OV Mapping (Eqs. 2–4):** Forward Eq. (2) correlations using PRD Table 1, numerical IOVM solver `(M_TOV, R_TOV) -> (P_TOV, rho_TOV, c_sTOV)`, core EoS Eqs. (3)–(4) overlaid with Zenodo Ref. [53] `Prhonormal.txt`, publication Figure 4 (`fig4_iovm_eos_panel`), and a side-by-side live `M(R) <-> P(rho)` `Manipulate` explorer in Section 7 of `NeutronStarDemo.nb`.
6. **Independent Lean 4 + Mathlib Formal-Verification Lane:** **21 kernel-checked theorems** in `lean/NeutronStarProofs.lean` (`leanprover/lean4:v4.16.0`, Mathlib `v4.16.0`, zero `sorry`, zero warnings) covering both Eq. (1) and Eqs. (2)–(4), cross-mapped under the MantiQ Factor Evidence Contract (`docs/formalization_map.md`).
7. **Narrated 1080p Scientific Video:** `NeutronStarDemo.mp4` (158.6 s, 8-scene continuous arc including Figure 4 & Eqs. (2)–(4) IOVM, 1920×1080, 30 fps, British English `en-GB-RyanNeural` narration, burned captions, -16 LUFS, driven directly by Wolfram-rendered frames).

## Tested Versions & Prerequisites

- **Wolfram Language:** Tested on `15.0.1 for Microsoft Windows (64-bit) (July 2, 2026)` (`wolframscript.exe` and `WolframNB.exe`). Uses stable core APIs (compatible with 14.x–15.x).
- **Lean 4 (optional formal proof rebuild):** Tested on `Lean 4.16.0` + `Mathlib v4.16.0` inside WSL2 `Ubuntu-24.04`.
- **Video pipeline:** Python 3.13 (`edge-tts`, `Pillow`, `numpy`) + FFmpeg.

## Project File Map

```text
Mathematica-NeutronStar-Demo/
|- README.md
|- VALIDATION.md
|- data_manifest.json
|- NeutronStarDemo.nb                # Runnable native Mathematica notebook
|- NeutronStarDemo.wl                # Root loader -> src/NeutronStarDemo.wl
|- build_project.wls                 # One-command build: tests, figures, CSVs, notebook
|- proof_audit.wls                   # Automated mathematical & empirical audit
|- NeutronStarDemo.mp4               # 1080p English narrated demo video
|- src/
|  |- NeutronStarDemo.wl             # Canonical reusable Wolfram Language package
|- tests/
|  |- NeutronStarTests.wlt           # MUnit VerificationTest suite (11 tests)
|- data/
|  |- manifest.json
|  |- compose_BSK24_eos.mr           # CompOSE ID 253 exact M-R table
|  |- compose_QHC19A_eos.mr          # CompOSE ID 150 exact M-R table
|  |- RMnormal.txt                   # Zenodo 12819983 posterior R(M) summary
|  |- Zenodo_Readme.pdf              # Zenodo 12819983 README
|  |- zenodo_12819983_meta.json
|- figures/
|  |- fig1_preset_mr_overlay.{png,svg,pdf}
|  |- fig2_empirical_benchmark_residuals.{png,svg,pdf}
|  |- fig3_parameter_manifold_3d.{png,svg,pdf}
|  |- model_summary.csv
|  |- residuals_BSk24.csv
|  |- residuals_QHC19A.csv
|- exports/
|  |- audit_report.txt
|  |- munit_report.txt
|  |- validation_report.md
|  |- validation_results.json
|  |- lean_build_report.txt
|  |- results.csv & mirrored PNGs
|- docs/
|  |- plain_english_proof.md
|  |- formalization_map.md
|- lean/
   |- lean-toolchain
   |- lakefile.toml
   |- lake-manifest.json
   |- NeutronStarProofs.lean
```

## How to Run

### 1. Open and Run the Interactive Notebook
Open `NeutronStarDemo.nb` in Wolfram 15 (`WolframNB.exe`) and choose **Evaluation -> Evaluate Notebook**. Section 4 opens the live `Manipulate` slider explorer.

### 2. Reproduce All Exports, Tests, and the Notebook Headlessly
```powershell
& "C:\Program Files\Wolfram Research\Wolfram\15.0\wolframscript.exe" -file build_project.wls
& "C:\Program Files\Wolfram Research\Wolfram\15.0\wolframscript.exe" -file proof_audit.wls
```

### 3. Rebuild the Lean 4 + Mathlib Formal Proofs (WSL Ubuntu-24.04)
```bash
mkdir -p ~/lean-ns-work
cp lean/lean-toolchain lean/lakefile.toml lean/lake-manifest.json lean/NeutronStarProofs.lean ~/lean-ns-work/
cd ~/lean-ns-work && lake exe cache get && lake build
```

## Deviations, Limitations & Disclaimer

- **Zenodo Ref. [53] vs. CompOSE:** Zenodo record `12819983` provides Bayesian observational posterior files (`chain4b.txt`, `RMnormal.txt`, etc.), not individual EoS M-R curves. Exact M-R tables for `PCP(BSK24)` and `BFH(QHC19-A)` were obtained from CompOSE; hyperonic `OGHF(NL3ωρ)` (Ref. [72]) is author-private and is displayed using its Table A1 parameters and author-reported errors without substituting nucleonic `GPPVA(NL3ωρL55)`.
- **Scientific Scope:** Eq. (1) is an approximate universal fit for cold nonrotating neutron stars with \(M \gtrsim 1\,M_\odot\), not a full TOV integration or a universal guarantee for all exotic/rotating EoSs.
- **Disclaimer:** Illustrative Wolfram Mathematica + Lean 4 implementation based on Ofengeim, Shternin & Piran (2024). Not a new scientific result.
