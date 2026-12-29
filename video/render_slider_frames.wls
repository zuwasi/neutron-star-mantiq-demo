#!/usr/bin/env wolframscript
(* ::Package:: *)
(*
  render_slider_frames.wls
  Renders deterministic high-resolution Wolfram 15.0.1 frames directly from
  NeutronStarDemo`RadiusApprox for Scene 4 of NeutronStarDemo.mp4:
    Phase 1: Sweep M_TOV (R_TOV & q frozen)
    Phase 2: Sweep R_TOV (M_TOV & q frozen)
    Phase 3: Sweep r_{1/2} (M_TOV & R_TOV frozen)
    Phase 4: Reset to BSk24 preset
  Fixed axes throughout: R in [9.0, 16.0] km, M in [0.95, 2.90] M_sun.
*)

projectDir = DirectoryName[$InputFileName, 2];
SetDirectory[projectDir];
Get[FileNameJoin[{projectDir, "src", "NeutronStarDemo.wl"}]];

frameDir = FileNameJoin[{projectDir, "video", "slider_frames"}];
If[!DirectoryQ[frameDir], CreateDirectory[frameDir]];

(* Smooth cosine-eased sweep helper: base -> hi -> lo -> base *)
sweepTriple[base_, hi_, lo_, nSteps_] := Module[{s1, s2, s3, n1, n2, n3},
  n1 = Round[nSteps * 0.30];
  n2 = Round[nSteps * 0.42];
  n3 = nSteps - n1 - n2;
  s1 = Table[base + (hi - base) * (1 - Cos[Pi * k / n1]) / 2, {k, 0, n1 - 1}];
  s2 = Table[hi + (lo - hi) * (1 - Cos[Pi * k / n2]) / 2, {k, 0, n2 - 1}];
  s3 = Table[lo + (base - lo) * (1 - Cos[Pi * k / n3]) / 2, {k, 0, n3 - 1}];
  N[Join[s1, s2, s3]]
];

(* Reference ghost curves for BSk24, NL3wr, QHC19-A *)
presets = NeutronStarDemo`TableA1Presets[];
ghostCurves = Table[
  With[{p = presets[k]},
    ParametricPlot[
      {NeutronStarDemo`RadiusApprox[m, p["MTOV"], p["RTOV"], p["q"]], m},
      {m, 1.0, p["MTOV"]},
      PlotStyle -> Directive[GrayLevel[0.82], Dashed, Thickness[0.003]]
    ]
  ],
  {k, {"BSk24", "NL3wr", "QHC19A"}}
];

renderFrame[idx_Integer, mt_, rt_, q_, activeLabel_String, statusText_String] := Module[
  {r14, rHalf, plot, panel, outPath},
  rHalf = rt * q;
  r14 = N[NeutronStarDemo`RadiusApprox[1.4, mt, rt, q]];
  plot = Show[
    ghostCurves,
    ParametricPlot[
      {NeutronStarDemo`RadiusApprox[m, mt, rt, q], m},
      {m, 1.0, mt},
      PlotStyle -> Directive[RGBColor[0.08, 0.36, 0.78], Thickness[0.0075]]
    ],
    Graphics[{
      Directive[GrayLevel[0.55], Dashed, Thin], Line[{{9.0, 1.4}, {16.0, 1.4}}],
      (* Maximum mass marker *)
      White, PointSize[0.025], Point[{rt, mt}],
      RGBColor[0.84, 0.14, 0.18], PointSize[0.019], Point[{rt, mt}],
      Text[Style[Row[{"(", NumberForm[rt, {4, 2}], " km, ", NumberForm[mt, {3, 2}], " ", Subscript["M", "\[Sun]"], ")"}],
        12, Bold, RGBColor[0.84, 0.14, 0.18], FontFamily -> "Arial"],
        {Min[rt + 0.92, 14.5], Min[mt + 0.08, 2.80]}],
      (* 1.4 M_sun marker *)
      White, PointSize[0.022], Point[{r14, 1.4}],
      RGBColor[0.10, 0.56, 0.26], PointSize[0.016], Point[{r14, 1.4}],
      Text[Style["R(1.4) = " <> ToString[NumberForm[r14, {4, 2}]] <> " km",
        12, Bold, RGBColor[0.10, 0.56, 0.26], FontFamily -> "Arial"],
        {Min[r14 + 0.88, 14.6], 1.49}],
      Inset[
        Framed[
          Style[statusText, 12, Bold, RGBColor[0.08, 0.22, 0.48], FontFamily -> "Arial"],
          Background -> RGBColor[0.95, 0.97, 1.0],
          FrameStyle -> RGBColor[0.60, 0.72, 0.90],
          RoundingRadius -> 5, FrameMargins -> {{10, 10}, {5, 5}}
        ],
        {11.75, 2.74}
      ]
    }],
    Axes -> False,
    Frame -> True,
    FrameStyle -> Directive[Black, Thickness[0.002]],
    FrameLabel -> {
      Style["Radius  R  [km]", 14, Bold, Black, FontFamily -> "Arial"],
      Style[Row[{"Gravitational Mass  M  [", Subscript["M", "\[Sun]"], "]"}], 14, Bold, Black, FontFamily -> "Arial"]
    },
    PlotRange -> {{9.0, 16.0}, {0.95, 2.90}},
    GridLines -> Automatic,
    GridLinesStyle -> Directive[GrayLevel[0.86], Thin],
    FrameTicksStyle -> Directive[12, Black, FontFamily -> "Arial"],
    BaseStyle -> {FontColor -> Black, FontFamily -> "Arial"},
    AspectRatio -> 0.56,
    ImagePadding -> {{62, 22}, {48, 18}},
    ImageSize -> 1140,
    Background -> White
  ];
  outPath = FileNameJoin[{frameDir, "plot_" <> IntegerString[idx, 10, 4] <> ".png"}];
  Export[outPath, plot, "PNG", ImageResolution -> 110];
];

(* Base BSk24 parameters *)
mt0 = 2.28; rt0 = 11.07; q0 = N[12.51 / 11.07];

(* 160 total frames at 8 fps -> 20.0 seconds smooth Wolfram animation *)
mtSweep = sweepTriple[mt0, 2.72, 1.92, 46];
rtSweep = sweepTriple[rt0, 12.85, 9.95, 46];
qSweep  = sweepTriple[q0,  1.275, 1.020, 48];
resetHold = Table[{mt0, rt0, q0}, {20}];

schedule = Join[
  ({#, rt0, q0, "M_TOV", "Varying M_TOV (R_TOV & r_1/2 frozen)"} & /@ mtSweep),
  ({mt0, #, q0, "R_TOV", "Varying R_TOV (M_TOV & r_1/2 frozen)"} & /@ rtSweep),
  ({mt0, rt0, #, "q",    "Varying r_1/2 (M_TOV & R_TOV frozen)"} & /@ qSweep),
  ({#[[1]], #[[2]], #[[3]], "RESET", "Preset Reset: PCPFDDG(BSk24)"} & /@ resetHold)
];

(* Export metadata JSON so Python video compositor draws matching slider bars & readouts *)
meta = MapIndexed[
  <|"frame" -> First[#2], "mt" -> #1[[1]], "rt" -> #1[[2]], "q" -> #1[[3]],
    "r14" -> N[NeutronStarDemo`RadiusApprox[1.4, #1[[1]], #1[[2]], #1[[3]]]],
    "rhalf" -> N[#1[[2]] * #1[[3]]], "active" -> #1[[4]], "status" -> #1[[5]]|> &,
  schedule
];
Export[FileNameJoin[{frameDir, "schedule.json"}], meta, "JSON"];

Print["Rendering " <> ToString[Length[schedule]] <> " Wolfram slider frames..."];
tStart = AbsoluteTime[];
Do[
  With[{row = schedule[[i]]},
    renderFrame[i, row[[1]], row[[2]], row[[3]], row[[4]], row[[5]]]
  ],
  {i, Length[schedule]}
];
Print["Rendered " <> ToString[Length[schedule]] <> " frames in " <> ToString[Round[AbsoluteTime[] - tStart, 0.1]] <> " s."];
Exit[0];
