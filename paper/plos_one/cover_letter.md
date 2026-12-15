# Cover letter

Wentao Kang  
Leshan Vocational and Technical College  
Leshan, Sichuan, China  
kylinsmail@gmail.com

15 December 2026

Dear Editors of PLOS ONE,

I am submitting the manuscript *Where robustness claims break: a two-domain, box-level evaluation of aquatic debris detectors under controlled image degradation* for consideration as a Research Article in PLOS ONE.

The paper asks whether the robustness rankings that are usually read off mAP50 tables survive when the evaluation looks at the operating point, repeated training runs, and a second environment. I evaluate six detectors on two public benchmarks (an underwater ROV debris domain from TrashCan and a turbid-surface domain from Turbid-floater), apply five controlled image-level degradations at three levels, and report mAP50 together with box-level miss and false-alarm rates. Three findings organise the paper: degradation moves the operating point in different directions that mAP50 cannot separate; seed and split variation can be large enough to cover differences between architectures; and the cross-environment picture depends on whether one reads absolute or relative losses, with reflection the only operator whose absolute cost separates cleanly across all eight checkpoints. The paper is deliberately a negative/benchmark result: it closes off a ranking claim rather than proposing a new detector.

I believe PLOS ONE is the right venue for this work because its criteria emphasize technical soundness, appropriate controls and replication, and the value of negative results. The study uses one fixed training recipe, matched checkpoints, paired bootstrap intervals, and two independent environments, and it reports the variation that is usually left out. The code, cleaned labels, splits, degradation manifests, per-image box counts and result CSVs are public, so the claims can be checked at the level of the numbers rather than the prose.

The manuscript is not under consideration elsewhere, and I have had no prior discussions with a PLOS ONE editor about this work. The author declares no competing interests and received no specific funding for this study. The source images are public CC BY 4.0 datasets; the derived artifacts and code are available at https://github.com/Kylinking/Where-robustness-claims-break.

Thank you for your consideration.

Sincerely,  
Wentao Kang
