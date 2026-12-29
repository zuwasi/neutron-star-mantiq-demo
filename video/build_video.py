"""
Build NeutronStarDemo.mp4 (1920x1080, 30 fps, H.264 yuv420p, AAC -16 LUFS, burned ASS captions)
as ONE continuous arc driven by measured Ryan TTS audio durations and real Wolfram 15.0.1 plots.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(__file__).resolve().parent.parent
VIDEO_DIR = PROJ / "video"
AUDIO_DIR = VIDEO_DIR / "audio"
SLIDER_DIR = VIDEO_DIR / "slider_frames"
SCENES_DIR = VIDEO_DIR / "scenes"
FIG_DIR = PROJ / "figures"
OUT_MP4 = PROJ / "NeutronStarDemo.mp4"

SCENES_DIR.mkdir(parents=True, exist_ok=True)
W, H = 1920, 1080

# Colors (clean restrained scientific light theme)
BG = (248, 250, 252)
NAVY = (15, 35, 68)
SLATE = (51, 65, 85)
MUTED = (100, 116, 139)
BORDER = (203, 213, 225)
CARD = (255, 255, 255)
CODE_BG = (22, 30, 46)
CODE_FG = (226, 232, 240)
BLUE = (31, 102, 199)
GREEN = (31, 148, 71)
RED = (204, 41, 46)
AMBER = (180, 110, 15)


def font(size, bold=False, mono=False):
    candidates = []
    if mono:
        candidates = [r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf"]
    else:
        candidates = [
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    )
    return float(out.strip())


def draw_header(draw: ImageDraw.ImageDraw, badge: str, title: str, subtitle: str = ""):
    draw.rectangle([0, 0, W, 94], fill=NAVY)
    # Badge pill
    f_badge = font(20, bold=True)
    bw = draw.textlength(badge, font=f_badge) + 28
    draw.rounded_rectangle([42, 26, 42 + bw, 66], radius=6, fill=BLUE)
    draw.text((56, 33), badge, fill=(255, 255, 255), font=f_badge)
    draw.text((42 + bw + 22, 22), title, fill=(255, 255, 255), font=font(32, bold=True))
    if subtitle:
        draw.text((42 + bw + 22, 60), subtitle, fill=(191, 219, 254), font=font(18))


def paste_fit(canvas: Image.Image, img_path: Path, box):
    x0, y0, x1, y1 = box
    im = Image.open(img_path).convert("RGBA")
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / im.width, bh / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    canvas.paste(im, (px, py), im)


def make_scene1_intro() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # Left dark hero accent bar
    d.rectangle([0, 0, W, 14], fill=NAVY)
    d.rectangle([0, 14, W, 20], fill=BLUE)

    # Left textual hero
    d.rounded_rectangle([70, 90, 560, 134], radius=8, fill=(224, 238, 255))
    d.text((88, 98), "WOLFRAM MATHEMATICA 15.0.1  +  LEAN 4.16.0", fill=BLUE, font=font(20, bold=True))

    d.text((70, 175), "From a Neutron-Star Paper", fill=NAVY, font=font(58, bold=True))
    d.text((70, 248), "to a Verified Interactive", fill=NAVY, font=font(58, bold=True))
    d.text((70, 321), "Mathematica Model", fill=BLUE, font=font(58, bold=True))

    d.rounded_rectangle([70, 425, 960, 620], radius=12, fill=CARD, outline=BORDER, width=2)
    d.text((96, 448), "Primary Published Research", fill=MUTED, font=font(20, bold=True))
    d.text((96, 482), "D. D. Ofengeim, P. S. Shternin, and T. Piran", fill=NAVY, font=font(27, bold=True))
    d.text((96, 522), "A three-parameter characterization of neutron stars'", fill=SLATE, font=font(23))
    d.text((96, 552), "mass-radius relation and equation of state", fill=SLATE, font=font(23))
    d.text((96, 586), "Physical Review D 110, 103046 (2024)  |  DOI: 10.1103/PhysRevD.110.103046", fill=BLUE, font=font(19, bold=True))

    # Feature chips (2x2 clean grid, well inside left column 70..960)
    chips = [
        ("Eqs. (1)-(4) & IOVM Proofs", BLUE, 70, 660),
        ("21 Lean 4 Theorems (0 sorry)", GREEN, 416, 660),
        ("Dual Live Manipulate Panels", NAVY, 70, 726),
        ("CompOSE + Zenodo Benchmark", RED, 416, 726),
    ]
    for label, col, cx, cy in chips:
        tw = 326
        d.rounded_rectangle([cx, cy, cx + tw, cy + 50], radius=8, fill=col)
        d.text((cx + 18, cy + 12), label, fill=(255, 255, 255), font=font(19, bold=True))

    # Right preview card with real Wolfram Figure 1
    d.rounded_rectangle([1010, 95, 1850, 880], radius=14, fill=CARD, outline=BORDER, width=2)
    paste_fit(im, FIG_DIR / "fig1_preset_mr_overlay.png", (1026, 115, 1834, 860))

    p = SCENES_DIR / "scene1_intro.png"
    im.save(p)
    return p


def make_scene2_eq1_proofs() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        "STEP 1",
        "The Physics in One Cell: Universal Eq. (1) & Formal Verification",
        "Symbolic Wolfram 15.0.1 identities cross-checked by 12 independent Lean 4.16.0 + Mathlib theorems",
    )

    # Top equation banner
    d.rounded_rectangle([55, 118, 1865, 260], radius=12, fill=CARD, outline=BLUE, width=2)
    d.text((85, 132), "Universal Mass-Radius Relation  —  Eq. (1), Ofengeim, Shternin & Piran (2024)", fill=BLUE, font=font(22, bold=True))
    d.text((85, 168), "R(M) = R_TOV * [ 1 + (2(sqrt(2) - 1) r_1/2 - a) sqrt(1 - M/M_TOV) + (2(sqrt(2) - 1) r_1/2 - 2 + a sqrt(2)) (1 - M/M_TOV) ]", fill=NAVY, font=font(23, bold=True, mono=True))
    d.text((85, 214), "Parameters:  M_TOV [M_sun],  R_TOV [km],  r_1/2 = R(M_TOV/2)/R_TOV,  fixed a = 492/1000 = 0.492   |   Scientific domain:  1 M_sun <= M <= M_TOV", fill=SLATE, font=font(20))

    # Left card: Native Wolfram Notebook cell + live results
    d.rounded_rectangle([55, 286, 940, 920], radius=12, fill=CODE_BG)
    d.text((82, 304), "NeutronStarDemo.nb  —  Executable Wolfram 15.0.1 Cell", fill=(147, 197, 253), font=font(21, bold=True))
    code_lines = [
        "In[1]:= Get[\"src/NeutronStarDemo.wl\"];",
        "In[2]:= VerifySymbolicIdentities[]",
        "",
        "Out[2]= <|",
        "  \"TOVBoundaryIdentity\"               -> True,",
        "  \"HalfMassIdentity_FixedA\"           -> True,",
        "  \"HalfMassIdentity_GeneralA\"         -> True,",
        "  \"ParameterACancellationAtHalfMass\"  -> True,",
        "  \"UnicorrnsSignConventionEquivalent\" -> True,",
        "  \"ScaleHomogeneity\"                  -> True,",
        "  \"DerivativeFormulaExact\"            -> True,",
        "  \"StrictMonotonicityInQ\"             -> True,",
        "  \"GlobalPositivityForQGe1\"           -> True,",
        "  \"AllPassed\"                         -> True",
        "|>",
        "",
        "proof_audit.wls  (Eq. 1 + IOVM):     34 PASS | 0 FAIL",
        "MUnit TestReport (NeutronStarTests): 16 PASS | 0 FAIL",
    ]
    y = 348
    for line in code_lines:
        col = (134, 239, 172) if ("True" in line or "PASS" in line) else ((253, 224, 71) if line.startswith("In[") else CODE_FG)
        d.text((82, y), line, fill=col, font=font(20, mono=True))
        y += 30

    # Right card: Lean 4 + Mathlib independent formal proof lane
    d.rounded_rectangle([975, 286, 1865, 920], radius=12, fill=CARD, outline=GREEN, width=2)
    d.rounded_rectangle([975, 286, 1865, 344], radius=12, fill=(236, 253, 245))
    d.text((1002, 302), "Independent Lean 4.16.0 + Mathlib Lane  (0 sorry, 0 custom axioms)", fill=GREEN, font=font(22, bold=True))

    theorems = [
        ("CLAIM-01", "tov_boundary_identity", "R(M_TOV) = R_TOV"),
        ("CLAIM-02", "half_mass_identity_general_a", "R(M_TOV/2) = q * R_TOV  (all a in R)"),
        ("CLAIM-03", "parameter_a_cancellation_at_half_mass", "a cancels identically at u = sqrt(2)/2"),
        ("CLAIM-04", "strict_mono_in_q", "R(M) strictly increasing in q for M < M_TOV"),
        ("CLAIM-05", "scale_homogeneity", "Exact scaling under (lam M, mu R_TOV)"),
        ("CLAIM-06", "physical_domain_positivity", "R(M) > 0 for all q >= 1, 0 <= M <= M_TOV"),
        ("CLAIM-07", "turning_point_unique_maximizer", "Unique maximum at u* = -c1/(2 c2) when c2 < 0"),
        ("CLAIM-08", "unicorrns_sign_equivalence", "Paper Eq. (1) == unicorrns MR() sign conv."),
    ]
    y = 368
    for cid, thm, desc in theorems:
        d.rounded_rectangle([1000, y, 1118, y + 32], radius=6, fill=GREEN)
        d.text((1010, y + 5), cid, fill=(255, 255, 255), font=font(17, bold=True))
        d.text((1132, y + 2), thm, fill=NAVY, font=font(19, bold=True, mono=True))
        d.text((1132, y + 28), desc, fill=SLATE, font=font(17))
        y += 63

    d.rounded_rectangle([1000, 868, 1840, 908], radius=6, fill=(241, 245, 249))
    d.text((1016, 878), "MantiQ Rule: Lean proves exact theorems; empirical fit accuracy is NUMERICALLY TESTED.", fill=SLATE, font=font(16, bold=True))

    p = SCENES_DIR / "scene2_eq1_proofs.png"
    im.save(p)
    return p


def make_scene3_presets() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        "STEP 2",
        "Three Physically Different EoS Classes (Figure 2 & Table A1)",
        "Nucleonic BSk24 (blue), Hyperonic OGHF(NL3\u03c9\u03c1) (green), and Hybrid QHC19-A (red) over 1 M_sun <= M <= M_TOV",
    )

    # Left: real Wolfram Figure 1
    d.rounded_rectangle([48, 118, 1210, 922], radius=12, fill=CARD, outline=BORDER, width=2)
    paste_fit(im, FIG_DIR / "fig1_preset_mr_overlay.png", (62, 130, 1196, 910))

    # Right: Table A1 parameter cards
    d.rounded_rectangle([1238, 118, 1872, 922], radius=12, fill=CARD, outline=BORDER, width=2)
    d.text((1266, 138), "Verified Table A1 Seed Presets", fill=NAVY, font=font(26, bold=True))
    d.text((1266, 174), "Mass in M_sun, Radius in km  (rounded Table A1)", fill=MUTED, font=font(18))

    cards = [
        ("PCPFDDG(BSk24)", "Nucleonic", BLUE,
         "M_TOV = 2.28 M_sun   |   R_TOV = 11.07 km",
         "R_1/2 = 12.51 km   |   q = 1.130",
         "Eq. (1) R(1.4 M_sun) = 12.55 km",
         "Table A1 error: rRMS 0.12%, max 0.19%"),
        ("OGHF(NL3\u03c9\u03c1)", "Hyperonic (Ref. [72])", GREEN,
         "M_TOV = 2.71 M_sun   |   R_TOV = 12.94 km",
         "R_1/2 = 13.69 km   |   q = 1.058",
         "Eq. (1) R(1.4 M_sun) = 13.72 km",
         "Distinct from nucleonic NL3 (M_TOV = 2.75)"),
        ("BFH(QHC19-A)", "Hybrid (Quark-Hadron)", RED,
         "M_TOV = 1.93 M_sun   |   R_TOV = 10.23 km",
         "R_1/2 = 11.49 km   |   q = 1.123",
         "Eq. (1) R(1.4 M_sun) = 11.53 km",
         "M_TOV/2 = 0.965 M_sun; plot stops at 1.0 M_sun"),
    ]
    y = 216
    for name, ctype, col, l1, l2, l3, l4 in cards:
        d.rounded_rectangle([1262, y, 1848, y + 196], radius=10, fill=(248, 250, 252), outline=col, width=2)
        d.rectangle([1262, y, 1274, y + 196], fill=col)
        d.text((1290, y + 14), name, fill=col, font=font(24, bold=True))
        d.text((1565, y + 18), ctype, fill=MUTED, font=font(18, bold=True))
        d.text((1290, y + 54), l1, fill=NAVY, font=font(20, bold=True))
        d.text((1290, y + 86), l2, fill=SLATE, font=font(20))
        d.text((1290, y + 118), l3, fill=col, font=font(20, bold=True))
        d.text((1290, y + 152), l4, fill=MUTED, font=font(17))
        y += 216

    p = SCENES_DIR / "scene3_presets.png"
    im.save(p)
    return p


def render_slider_scene_frames() -> Path:
    schedule = json.loads((SLIDER_DIR / "schedule.json").read_text(encoding="utf-8"))
    comp_dir = VIDEO_DIR / "slider_comp"
    comp_dir.mkdir(parents=True, exist_ok=True)

    f_lbl = font(21, bold=True)
    f_val = font(22, bold=True, mono=True)
    f_sub = font(18)

    for item in schedule:
        idx = item["frame"]
        mt, rt, q = item["mt"], item["rt"], item["q"]
        r14, rhalf = item["r14"], item["rhalf"]
        active = item["active"]

        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        draw_header(
            d,
            "STEP 3  —  LIVE MANIPULATE",
            "Interactive Parameter Exploration Driven by RadiusApprox[]",
            "Fixed axes (R in [9, 16] km, M in [0.95, 2.9] M_sun)  |  One parameter varied at a time; arbitrary sliders are illustrative",
        )

        # Left panel: Manipulate controls & live readouts
        d.rounded_rectangle([48, 118, 635, 922], radius=12, fill=CARD, outline=BORDER, width=2)
        d.text((76, 140), "Manipulate Controls", fill=NAVY, font=font(26, bold=True))

        # Preset buttons
        d.text((76, 186), "Table A1 Presets:", fill=MUTED, font=font(18, bold=True))
        presets_btn = [("BSk24", active == "RESET"), ("OGHF(NL3\u03c9\u03c1)", False), ("QHC19-A", False)]
        bx = 76
        for blabel, is_hi in presets_btn:
            bw = int(d.textlength(blabel, font=font(18, bold=True))) + 28
            fill_b = BLUE if is_hi else (241, 245, 249)
            fg_b = (255, 255, 255) if is_hi else NAVY
            d.rounded_rectangle([bx, 218, bx + bw, 256], radius=6, fill=fill_b, outline=BLUE if is_hi else BORDER, width=2)
            d.text((bx + 14, 226), blabel, fill=fg_b, font=font(18, bold=True))
            bx += bw + 12

        # Three sliders
        sliders = [
            ("M_TOV  (Max mass, M_sun)", mt, 1.80, 2.80, f"{mt:.2f} M_sun", active == "M_TOV"),
            ("R_TOV  (Radius at M_TOV, km)", rt, 9.50, 13.50, f"{rt:.2f} km", active == "R_TOV"),
            ("r_1/2  = R_1/2 / R_TOV", q, 1.00, 1.30, f"{q:.3f}", active == "q"),
        ]
        sy = 292
        for slabel, val, vmin, vmax, vstr, is_act in sliders:
            box_col = (239, 246, 255) if is_act else (248, 250, 252)
            brd_col = BLUE if is_act else BORDER
            d.rounded_rectangle([72, sy, 610, sy + 114], radius=10, fill=box_col, outline=brd_col, width=3 if is_act else 1)
            d.text((90, sy + 14), slabel, fill=BLUE if is_act else NAVY, font=f_lbl)
            vw = d.textlength(vstr, font=f_val)
            d.text((590 - vw, sy + 14), vstr, fill=BLUE if is_act else SLATE, font=f_val)
            # Track
            tx0, tx1, ty = 92, 588, sy + 72
            d.rounded_rectangle([tx0, ty - 5, tx1, ty + 5], radius=5, fill=(203, 213, 225))
            frac = max(0.0, min(1.0, (val - vmin) / (vmax - vmin)))
            kx = int(tx0 + frac * (tx1 - tx0))
            d.rounded_rectangle([tx0, ty - 5, kx, ty + 5], radius=5, fill=BLUE if is_act else SLATE)
            d.ellipse([kx - 13, ty - 13, kx + 13, ty + 13], fill=BLUE if is_act else NAVY, outline=(255, 255, 255), width=3)
            d.text((92, sy + 88), f"{vmin:.2f}", fill=MUTED, font=font(15))
            d.text((545, sy + 88), f"{vmax:.2f}", fill=MUTED, font=font(15))
            sy += 132

        # Live readouts card
        d.rounded_rectangle([72, 696, 610, 838], radius=10, fill=CODE_BG)
        d.text((92, 712), "LIVE COMPUTED OUTPUTS (Eq. 1)", fill=(147, 197, 253), font=font(18, bold=True))
        d.text((92, 746), f"R(1.4 M_sun) = {r14:6.2f} km", fill=(134, 239, 172), font=font(24, bold=True, mono=True))
        d.text((92, 786), f"R(M_TOV/2)   = {rhalf:6.2f} km", fill=(226, 232, 240), font=font(22, mono=True))

        d.text((76, 858), "Note: Dashed gray curves show the three Table A1", fill=MUTED, font=f_sub)
        d.text((76, 882), "EoS presets. Arbitrary slider points are illustrative.", fill=MUTED, font=f_sub)

        # Right panel: real Wolfram-rendered plot frame
        d.rounded_rectangle([662, 118, 1872, 922], radius=12, fill=CARD, outline=BORDER, width=2)
        paste_fit(im, SLIDER_DIR / f"plot_{idx:04d}.png", (676, 134, 1858, 908))

        im.save(comp_dir / f"frame_{idx:04d}.png")

    # Encode 160 frames at 8 fps -> 20.0s video at 30 fps
    slider_mp4 = SCENES_DIR / "scene4_sliders.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "8",
            "-i", str(comp_dir / "frame_%04d.png"),
            "-vf", "fps=30,format=yuv420p",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
            str(slider_mp4),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return slider_mp4


def make_scene5_benchmark() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        "STEP 4",
        "Empirical Benchmark Against Published CompOSE Exact M-R Sequences",
        "Relative residual \u03b4R = 100 (R_fit - R_ref) / R_ref on stable branch M >= 1 M_sun  |  Zero fabricated data points",
    )

    # Top: real Wolfram Figure 2 (side-by-side wide layout)
    d.rounded_rectangle([48, 114, 1872, 742], radius=12, fill=CARD, outline=BORDER, width=2)
    paste_fit(im, FIG_DIR / "fig2_empirical_benchmark_residuals.png", (60, 122, 1860, 734))

    # Bottom summary table card
    d.rounded_rectangle([48, 758, 1872, 926], radius=12, fill=CARD, outline=BORDER, width=2)
    cols = [
        ("EoS Model", 72),
        ("Exact Reference Source", 310),
        ("N (M>=1)", 775),
        ("CompOSE Full-Prec rRMS / Max", 920),
        ("Paper Table A1 rRMS / Max", 1330),
        ("MantiQ Status", 1640),
    ]
    d.rectangle([50, 760, 1870, 798], fill=(241, 245, 249))
    for hdr, x in cols:
        d.text((x, 768), hdr, fill=NAVY, font=font(19, bold=True))

    rows = [
        ("PCPFDDG(BSk24)", "CompOSE ID 253 PCP(BSK24) eos.mr", "139", "0.164%  /  0.302%", "0.12%  /  0.19%", "NUMERICALLY TESTED", BLUE),
        ("BFH(QHC19-A)", "CompOSE ID 150 BFH(QHC19-A) eos.mr", "99", "0.370%  /  0.557%", "0.32%  /  0.59%", "NUMERICALLY TESTED", RED),
        ("OGHF(NL3\u03c9\u03c1)", "Ref. [72] author-private (not on Zenodo/CompOSE)", "N/A", "N/A (not substituted)", "0.090% / 0.22% (reported)", "PAPER (Table A1)", GREEN),
    ]
    ry = 808
    for r in rows:
        for val, (_, x) in zip(r[:6], cols):
            c = r[6] if x in (72, 1640) else SLATE
            d.text((x, ry), val, fill=c, font=font(18, bold=(x in (72, 890, 1640))))
        ry += 37

    p = SCENES_DIR / "scene5_benchmark.png"
    im.save(p)
    return p


def make_scene6_iovm() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        "STEP 5",
        "Semi-Analytic Inverse OV Mapping (Eqs. 2-4) & Core EoS Recovery",
        "Inverting (M_TOV, R_TOV, r_1/2) -> P(\u03c1) via PRD Table 1, Zenodo [53] posterior, and 9 new Lean 4 theorems",
    )

    # Top: real Wolfram Figure 4 (newly exported with formatted subscripts)
    d.rounded_rectangle([48, 114, 1872, 742], radius=12, fill=CARD, outline=BORDER, width=2)
    paste_fit(im, FIG_DIR / "fig4_iovm_eos_panel.png", (60, 122, 1860, 734))

    # Bottom 3-column summary cards (y=756..926, clear above subtitle safe zone)
    cards = [
        (
            48, 638, BLUE,
            "Canonical PRD Table 1 vs unicorrns",
            [
                "d_R = +0.357 > 0 guarantees f_R > 0 globally (unicorrns: -0.0741)",
                "BSk24 IOVM: \u03b4\u03c1 = -0.07%, \u03b4P = -1.43% (round-trip < 10^-15)",
                "OGHF(NL3\u03c9\u03c1): -1.15% / -4.49%  |  QHC19-A: +4.26% / +11.89%",
            ],
        ),
        (
            660, 1260, GREEN,
            "9 New Lean 4 IOVM Theorems (21 Total)",
            [
                "corrF_gt_zero & gamma_eq_fc_over_fR_sq  (Eq. 2 positivity)",
                "eq3_central_slope_equals_gamma  (HasDerivAt, a_0 cancels)",
                "eq4_strict_suppression_below_rho_tov  (Q(q) < 0, q <= 1.37)",
            ],
        ),
        (
            1282, 1872, NAVY,
            "Section 7 Live Side-by-Side Explorer",
            [
                "Linked M(R) <-> P(\u03c1) Manipulate in NeutronStarDemo.nb",
                "Live central sound-speed causality check (c_s,TOV <= c)",
                "Overlays Zenodo [53] Prhonormal.txt mean \u00b1 1\u03c3 band",
            ],
        ),
    ]
    for x0, x1, col, heading, lines_txt in cards:
        d.rounded_rectangle([x0, 756, x1, 926], radius=10, fill=CARD, outline=col, width=2)
        d.rectangle([x0, 756, x0 + 10, 926], fill=col)
        d.text((x0 + 22, 768), heading, fill=col, font=font(20, bold=True))
        ly = 804
        for line in lines_txt:
            d.text((x0 + 22, ly), line, fill=SLATE, font=font(17))
            ly += 37

    p = SCENES_DIR / "scene6_iovm.png"
    im.save(p)
    return p


def make_scene7_exports() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        "STEP 6",
        "One-Command Reproducible Build, 3D Manifold & Publication Exports",
        "wolframscript.exe -file build_project.wls (20.0 s)  |  20 verified artifacts driven by src/NeutronStarDemo.wl",
    )

    # Left: real Wolfram Figure 3 (3D Universal Manifold)
    d.rounded_rectangle([48, 118, 1130, 922], radius=12, fill=CARD, outline=BORDER, width=2)
    paste_fit(im, FIG_DIR / "fig3_parameter_manifold_3d.png", (60, 130, 1118, 910))

    # Right: Deliverable & Verification Checklist
    d.rounded_rectangle([1158, 118, 1872, 922], radius=12, fill=CARD, outline=BORDER, width=2)
    d.text((1188, 140), "Verified Deliverable Bundle", fill=NAVY, font=font(27, bold=True))

    items = [
        ("NeutronStarDemo.nb + src/NeutronStarDemo.wl", "10 Input + 9 Text cells; Eq. (1) & linked M(R)<->P(\u03c1) Manipulate", BLUE),
        ("MUnit VerificationTest Suite", "16 / 16 tests PASS  (tests/NeutronStarTests.wlt)", GREEN),
        ("Automated Proof Audit (proof_audit.wls)", "34 / 34 PASS, 0 FAIL, 4 documented scope notes", GREEN),
        ("Lean 4.16.0 + Mathlib Formal Proofs", "21 / 21 theorems compiled, 0 sorry, 0 warnings (WSL Ubuntu)", GREEN),
        ("Publication Figures (PNG, SVG, PDF)", "fig1 presets, fig2 CompOSE, fig3 3D manifold, fig4 IOVM EoS", NAVY),
        ("Machine-Readable Data & Provenance", "model_summary.csv, iovm_summary.csv, SHA-256 data_manifest.json", NAVY),
        ("MantiQ Evidence & Proof Companion", "docs/formalization_map.md + docs/plain_english_proof.md", BLUE),
    ]
    y = 196
    for title, sub, col in items:
        d.rounded_rectangle([1184, y, 1846, y + 86], radius=8, fill=(248, 250, 252), outline=BORDER, width=1)
        d.rectangle([1184, y, 1196, y + 86], fill=col)
        d.text((1214, y + 12), title, fill=col, font=font(21, bold=True))
        d.text((1214, y + 46), sub, fill=SLATE, font=font(18))
        y += 100

    p = SCENES_DIR / "scene7_exports.png"
    im.save(p)
    return p


def make_scene8_outro() -> Path:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=NAVY)
    d.rectangle([0, 14, W, 20], fill=BLUE)

    d.text((140, 120), "Sources, Provenance & Scientific Disclaimer", fill=NAVY, font=font(46, bold=True))

    d.rounded_rectangle([140, 205, 1780, 620], radius=14, fill=CARD, outline=BORDER, width=2)
    refs = [
        ("Primary Paper", "D. D. Ofengeim, P. S. Shternin, and T. Piran, Physical Review D 110, 103046 (2024), arXiv:2404.17647v2 (CC-BY-4.0)."),
        ("Zenodo Dataset [53]", "DOI: 10.5281/zenodo.12819983 (CC-BY-4.0) - observational Bayesian posterior chains, RMnormal.txt & Prhonormal.txt."),
        ("CompOSE Exact M-R", "CompOSE database (compose.obspm.fr): PCP(BSK24) ID 253 (DOI 10.5281/zenodo.14809058) and BFH(QHC19-A) ID 150."),
        ("Hyperonic NL3\u03c9\u03c1 [72]", "D. D. Ofengeim, M. E. Gusakov, P. Haensel, and M. Fortin, Phys. Rev. D 100, 103017 (2019) (Table A1 reported values)."),
        ("Verified Toolchains", "Wolfram Language 15.0.1 (Windows x64)  |  Lean 4.16.0 + Mathlib v4.16.0 (WSL Ubuntu-24.04)."),
    ]
    y = 236
    for k, v in refs:
        d.text((178, y), k, fill=BLUE, font=font(21, bold=True))
        d.text((430, y), v, fill=SLATE, font=font(20))
        y += 72

    d.rounded_rectangle([140, 665, 1780, 815], radius=14, fill=(254, 249, 195), outline=AMBER, width=2)
    d.text((178, 692), "RESEARCH DEMONSTRATION DISCLAIMER", fill=AMBER, font=font(22, bold=True))
    d.text((178, 732), "Illustrative Wolfram Mathematica and Lean 4 implementation based on Ofengeim, Shternin & Piran (2024).", fill=NAVY, font=font(24, bold=True))
    d.text((178, 768), "Not a new scientific result. No university logo or institutional endorsement implied.", fill=SLATE, font=font(21))

    p = SCENES_DIR / "scene8_outro.png"
    im.save(p)
    return p


def fmt_ass(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def main():
    print("[1/5] Generating 8 scene canvases & compositing 160 Wolfram slider frames...")
    s1_png = make_scene1_intro()
    s2_png = make_scene2_eq1_proofs()
    s3_png = make_scene3_presets()
    s4_mp4 = render_slider_scene_frames()
    s5_png = make_scene5_benchmark()
    s6_png = make_scene6_iovm()
    s7_png = make_scene7_exports()
    s8_png = make_scene8_outro()

    # Measure exact audio durations
    names = [
        "s1_intro", "s2_eq1_proofs", "s3_presets", "s4_sliders",
        "s5_benchmark", "s6_iovm", "s7_exports", "s8_outro",
    ]
    durs = {n: ffprobe_dur(AUDIO_DIR / f"{n}.wav") for n in names}
    print("Measured chunk durations:", {k: round(v, 3) for k, v in durs.items()})

    # Scene durations: audio starts at +0.35s; s4_sliders fixed to 20.0s (matches 160 Wolfram frames at 8fps)
    scene_durs = {
        "s1_intro": round(durs["s1_intro"] + 0.85, 2),
        "s2_eq1_proofs": round(durs["s2_eq1_proofs"] + 0.85, 2),
        "s3_presets": round(durs["s3_presets"] + 0.85, 2),
        "s4_sliders": 20.00,
        "s5_benchmark": round(durs["s5_benchmark"] + 0.85, 2),
        "s6_iovm": round(durs["s6_iovm"] + 0.85, 2),
        "s7_exports": round(durs["s7_exports"] + 0.85, 2),
        "s8_outro": round(durs["s8_outro"] + 0.95, 2),
    }
    total_dur = sum(scene_durs.values())
    print(f"Scene durations: {scene_durs}  =>  Total = {total_dur:.2f} s")

    # Build individual silent 30fps video clips for each scene
    print("[2/5] Encoding scene video segments...")
    clip_paths = []
    still_map = {
        "s1_intro": s1_png,
        "s2_eq1_proofs": s2_png,
        "s3_presets": s3_png,
        "s5_benchmark": s5_png,
        "s6_iovm": s6_png,
        "s7_exports": s7_png,
        "s8_outro": s8_png,
    }
    for n in names:
        if n == "s4_sliders":
            clip_paths.append(s4_mp4)
        else:
            out_c = SCENES_DIR / f"{n}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loop", "1", "-i", str(still_map[n]),
                    "-t", f"{scene_durs[n]:.3f}",
                    "-vf", "fps=30,format=yuv420p",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    str(out_c),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            clip_paths.append(out_c)

    # Concat all scenes into one continuous video arc
    print("[3/5] Concatenating single continuous visual arc & mixing -16 LUFS audio...")
    concat_txt = VIDEO_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths), encoding="utf-8")
    raw_video = VIDEO_DIR / "arc_video_raw.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
            str(raw_video),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Build timeline offsets & ASS subtitles (REAL scientific spelling!)
    sub_texts = {
        "s1_intro": [
            (0.0, 0.55, r"Let us explore the three-parameter neutron-star mass-radius relation\Nby Ofengeim, Shternin, and Piran,"),
            (0.55, 1.0, r"implemented and verified in Wolfram Mathematica 15."),
        ],
        "s2_eq1_proofs": [
            (0.0, 0.36, r"Eq. (1) defines radius using three physical parameters:\Nmaximum TOV mass, its radius, and the half-mass radius ratio."),
            (0.36, 0.68, r"Wolfram verifies both defining boundary identities symbolically,"),
            (0.68, 1.0, r"and 12 Lean 4 theorems prove positivity, monotonicity,\Nand parameter cancellation with zero placeholders."),
        ],
        "s3_presets": [
            (0.0, 0.35, r"Different dense-matter physics yields distinct mass-radius curves."),
            (0.35, 1.0, r"Three Figure 2 classes from 1 solar mass to M_TOV:\Nnucleonic BSk24 (blue), hyperonic OGHF(NL3\u03c9\u03c1) (green), hybrid QHC19-A (red)."),
        ],
        "s4_sliders": [
            (0.0, 0.32, r"In the live Manipulate explorer, varying one slider at a time\Nshifts the curve immediately on fixed axes."),
            (0.32, 0.66, r"Varying M_TOV extends the stable branch;\Nshifting R_TOV translates the curve horizontally."),
            (0.66, 1.0, r"Changing r_1/2 widens lower-mass stars,\Nbefore resetting cleanly to BSk24."),
        ],
        "s5_benchmark": [
            (0.0, 0.32, r"Next, we benchmark Eq. (1) against published CompOSE\Nexact sequences above 1 solar mass."),
            (0.32, 0.66, r"BSk24 achieves 0.16% relative RMS error,\Nand QHC19-A achieves 0.37%."),
            (0.66, 1.0, r"Because hyperonic OGHF(NL3\u03c9\u03c1) from Ref. [72] is not public,\Nwe display the authors' Table A1 error without fabricating points."),
        ],
        "s6_iovm": [
            (0.00, 0.25, r"Beyond the mass-radius curve, Eqs. (2)-(4) perform the semi-analytic\NInverse Oppenheimer-Volkoff Mapping to core pressure P(\u03c1)."),
            (0.25, 0.54, r"Using canonical PRD Table 1 coefficients, BSk24 recovers central density\Nwithin 0.07% and pressure within 1.4%, matching the Zenodo [53] posterior."),
            (0.54, 0.80, r"Nine additional Lean 4 theorems (21 total) formally prove global denominator\Npositivity and exact central sound-speed slope where a_0 cancels,"),
            (0.80, 1.00, r"plus low-density pressure suppression below \u03c1_TOV\Nfor all realistic half-mass radius ratios."),
        ],
        "s7_exports": [
            (0.00, 0.35, r"One reproducible Mathematica package drives the entire workflow:\Nthe interactive notebook with both live Manipulate panels,"),
            (0.35, 0.70, r"16 passing MUnit tests, 34 automated audit checks,\Nand 21 Lean 4 theorems with zero warnings or placeholders,"),
            (0.70, 1.00, r"plus 4 publication figures and the 3D universal manifold,\Nall rebuilt in a single command."),
        ],
        "s8_outro": [
            (0.0, 1.0, r"Illustrative Wolfram Mathematica and Lean 4 implementation\Nbased on the 2024 Physical Review D paper. Not a new scientific result."),
        ],
    }

    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Segoe UI,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H38000000,0,0,0,0,100,100,0,0,4,0,0,2,60,60,34,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    t_cursor = 0.0
    chunk_offsets_ms = []
    for n in names:
        a_start = t_cursor + 0.35
        a_dur = durs[n]
        chunk_offsets_ms.append((n, int(round(a_start * 1000))))
        for f0, f1, txt in sub_texts[n]:
            st = a_start + f0 * a_dur
            en = a_start + f1 * a_dur
            # Unescape unicode escapes if raw string had \u
            txt_clean = txt.replace(r"\u2609", "\u2609").replace(r"\u03c9", "\u03c9").replace(r"\u03c1", "\u03c1")
            ass_lines.append(f"Dialogue: 0,{fmt_ass(st)},{fmt_ass(en)},Default,,0,0,0,,{txt_clean}")
        t_cursor += scene_durs[n]

    ass_path = VIDEO_DIR / "captions.ass"
    ass_path.write_text("\n".join(ass_lines) + "\n", encoding="utf-8-sig")

    # Mix mono 44.1 kHz audio chunks over silence with two-pass -16 LUFS loudnorm
    cmd_in = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=44100:cl=mono"]
    fc_parts = []
    labels = []
    for i, (n, ms) in enumerate(chunk_offsets_ms, start=1):
        cmd_in += ["-i", str(AUDIO_DIR / f"{n}.wav")]
        fc_parts.append(f"[{i}:a]adelay={ms}:all=1[a{i}]")
        labels.append(f"[a{i}]")
    fc_parts.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=longest:normalize=0[mix]")
    fc_parts.append("[0:a][mix]amix=inputs=2:duration=first:normalize=0[bed]")
    bed_wav = VIDEO_DIR / "audio_bed.wav"
    subprocess.run(
        ["ffmpeg", "-y", *cmd_in, "-filter_complex", ";".join(fc_parts), "-map", "[bed]",
         "-ar", "44100", "-ac", "1", str(bed_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Pass 1 loudnorm analysis
    p1 = subprocess.run(
        ["ffmpeg", "-i", str(bed_wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    stats = json.loads(m.group(0))
    ln_filter = (
        f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true"
        f":measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}"
        f":measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
    )
    norm_wav = VIDEO_DIR / "audio_norm.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(bed_wav), "-af", ln_filter, "-ar", "44100", "-ac", "1", str(norm_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    print("[4/5] Burning ASS captions and muxing final NeutronStarDemo.mp4...")
    subbed_mp4 = VIDEO_DIR / "arc_subbed.mp4"
    m4a_path = VIDEO_DIR / "audio_norm.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "warning",
            "-i", "arc_video_raw.mp4",
            "-vf", "ass=captions.ass",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
            str(subbed_mp4),
        ],
        cwd=str(VIDEO_DIR),
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "warning",
            "-i", str(norm_wav),
            "-c:a", "aac_mf", "-b:a", "192k",
            str(m4a_path),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "warning",
            "-i", str(subbed_mp4), "-i", str(m4a_path),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-movflags", "+faststart",
            str(OUT_MP4),
        ],
        check=True,
    )

    print("[5/5] Generating verification contact sheet & scene snapshots...")
    sheet_png = VIDEO_DIR / "contact_sheet.png"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(OUT_MP4),
            "-vf", "fps=1/6,scale=480:270,tile=6x5",
            "-frames:v", "1", str(sheet_png),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    # Also extract crisp 1080p keyframes from each scene with burned subtitles for view_media QA
    t_mid = 0.0
    for idx, n in enumerate(names, start=1):
        snap_t = t_mid + min(4.5, scene_durs[n] * 0.45)
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{snap_t:.2f}", "-i", str(OUT_MP4),
             "-frames:v", "1", str(VIDEO_DIR / f"qa_scene{idx}_{n}.png")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        t_mid += scene_durs[n]

    final_dur = ffprobe_dur(OUT_MP4)
    print(f"DONE: {OUT_MP4}  ({final_dur:.2f} s, {OUT_MP4.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
