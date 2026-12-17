# Cover letter

Wentao Kang  
Leshan Vocational and Technical College  
Leshan, Sichuan, China  
kangwentao@lszyxy.edu.cn  
ORCID: https://orcid.org/0009-0004-6815-7888

17 December 2026

Dear Editors of PLOS ONE,

I am submitting the manuscript *Where robustness claims break: a box-level evaluation of underwater debris detectors under controlled image degradation* for consideration as a Research Article in PLOS ONE.

The paper asks whether the robustness rankings that are usually read off mAP50 tables survive when the evaluation looks at the operating point, repeated training runs, and group-wise splits. I evaluate six detectors on one public underwater ROV benchmark derived from TrashCan, apply five controlled image-level degradations at three levels, and report mAP50 together with box-level miss and false-alarm rates. Three findings organise the paper: degradation moves the operating point in different directions that mAP50 cannot separate; seed and split variation can be large enough to cover differences between architectures; and the operating point is not neutral, because recalibrating to F1-optimal thresholds changes the false-alarm ranking without reversing the miss ranking. The paper is deliberately a negative/benchmark result: it closes off a ranking claim and reports a gating module that does not help once seeds are replicated.

I believe PLOS ONE is the right venue for this work because its criteria emphasize technical soundness, appropriate controls and replication, and the value of negative results. The study uses one fixed training recipe, matched checkpoints, paired bootstrap intervals, and a group-wise split with a near-duplicate audit. The paper reports one underwater benchmark. A second turbid-surface dataset was examined but is excluded because its public release provides no source-video identifiers and the available prefix-group split allowed near-duplicate frames across partitions; the exploratory artifacts are retained in the repository but are not used in the paper. The code, cleaned labels, splits, degradation manifests, per-image box counts and result CSVs are public, so the claims can be checked at the level of the numbers rather than the prose.

The use of AI tools in the study and in manuscript preparation is disclosed at the end of the Methods section in accordance with PLOS policy.

The manuscript is not under consideration elsewhere, and I have had no prior discussions with a PLOS ONE editor about this work. The author declares no competing interests and received no specific funding for this study. The source images are public CC BY 4.0 data; the derived artifacts and code are available at https://github.com/Kylinking/Where-robustness-claims-break.

Thank you for your consideration.

Sincerely,  
Wentao Kang