# Citation audit (2026-12-15)

Scope: 21 bibliography entries, every citation sentence. Metadata checked
live against Crossref, DataCite, arXiv and the publisher pages; context checked against abstracts
and, where needed, the article text. No training-memory bibliographies were used.

## Fixes applied

1. **TrashCan first author corrected.** `refs.bib` had `Hong, Junghoon`; arXiv:2007.08097 and the
   DRUM data record (10.13020/g1gx-y834) give **Jungseok Hong**. Corrected to `Hong, Jungseok`.
2. **Uncited entry resolved.** `redmon2016yolo` was in the bibliography but never cited. Added at
   the first mention of the YOLO family in Related work; all 21 entries are now cited.
3. **AquaTax-4 companion claim removed.** The manuscript, Table 1 and README said the companion
   manuscript was under review at Journal of Hazardous Materials Advances (HAZADV-D-26-02212).
   That claim is not in the public Zenodo record (10.5281/zenodo.23023328), DataCite metadata or
   the linked GitHub repository. Removed from the reference note, Table 1 caption/row and README.
   The row now says it uses only the public dataset release; n.r. fields stay n.r.
4. **Intro attribution tightened.** The claim that recent waterborne evaluations add "more
   datasets, many corruption types, and repeated runs" now attributes datasets/corruptions to
   both Wang et al. and the degradation-aware study, and repeated runs only to Wang et al.
5. **He et al. 2026 added during the review.** A 2026 *Sustainability* method study reports a
   group-disjoint holdout, three training seeds with mean ± SD, test-time brightness/contrast
   perturbations and a TrashCan cross-dataset test. Added to Related work and Table 1, and the
   "where runs are repeated, they are averaged / neither reports the spread" sentence now names
   Wang and Raisi and then differentiates He et al.

6. **Xie et al. 2026 added (B version).** A 2026 *Journal of Hydroinformatics* study reports GBS-YOLO, a light-weight floating-garbage detector for unmanned surface vehicles, with simulated rain/occlusion test sets. Added to Related work and Table 1. Only the Abstract and a methods excerpt on the publisher page were accessible; the full text was blocked. A search snippet mentions a dataset-repartition experiment, but that detail is not used in the manuscript.

## Metadata checks

| Entry | Source checked | Result |
|---|---|---|
| Wang et al. 2024 (CAI) | Crossref 10.1109/CAI59869.2024.00180 | title, six authors, pages 985--992, 2024 match |
| Raisi 2027 (Array) | Crossref 10.1016/j.array.2026.101538; ScienceDirect | title, author, vol. 33, article 101538, 2027; online Nov 2026 match |
| Zhong et al. 2025 (Sci Rep) | Crossref 10.1038/s41598-025-31043-9; DataCite 10.5281/zenodo.15631053 | title, nine authors, vol. 16, article 1373 match; dataset title `Turbid-floater` |
| Liu et al. 2026 (ESWA) | Crossref 10.1016/j.eswa.2026.131552 | title, eight authors, vol. 313, 131552 match |
| Sumon et al. 2026 (NC&A) | Crossref 10.1007/s00521-026-12051-w; abstract | title, ten authors, vol. 38(8), April 2026; YOLO v8--v10, Faster R-CNN, RT-DETR, four ensembles confirmed |
| He et al. 2026 (Sustainability) | Crossref 10.3390/su18178986; MDPI public page | title, three authors, vol. 18(17), article 8986, 2026-09-02; group-disjoint holdout, three seeds, brightness/contrast test-time perturbations and TrashCan test confirmed on the public page |
| Xie et al. 2026 (J Hydroinformatics) | Crossref 10.2166/hydro.2026.072; OpenAlex; publisher abstract/methods excerpt | title, eight authors, vol. 28(9), pp. 1198--1218, 2026-08-14; GBS-YOLO, simulated rain/occlusion test sets and AP50 gains confirmed; full text not accessible |
| Hong et al. 2020 (TrashCan) | arXiv:2007.08097; DataCite 10.13020/g1gx-y834 | title and authors (Jungseok Hong, Michael Fulton, Junaed Sattar) match; dataset DOI resolves |
| Roboflow trashcan v2 | export `data.yaml` and dataset page | version 2, CC BY 4.0, 7,083 images; URL known; page timed out from this network |
| Banu and Pallavi 2026 (AquaTax-4) | DataCite 10.5281/zenodo.23023328; Zenodo page | title `aquatax4`; creators Shaziya Banu S and Pallavi G.B.; dataset release includes splits, per-image predictions, evaluation and bootstrap scripts |
| Deepthi et al. 2026 | DataCite 10.5281/zenodo.24467673 | title, creators and 2026 match; Zenodo report |
| Wang et al. 2024 (YOLOv10) | arXiv:2405.14458 | title and author list match |
| Tian et al. 2025 (YOLOv12) | arXiv:2502.12524 | title and authors match |
| Bouthillier et al. 2021 | arXiv:2103.03098 | title and first authors match; MLSys 2021 |
| Zhao et al. 2024 (RT-DETR) | CVPR 2024 record | title and authors match |
| Hendrycks and Dietterich 2019 | ICLR 2019 record | title and authors match |
| Lin et al. 2014 (COCO) | ECCV 2014 record | title and authors match |
| Redmon et al. 2016 | CVPR 2016 record | title and authors match |
| Jocher et al. 2023 (YOLOv8) | Ultralytics repository | software citation, URL live |
| Ultralytics YOLO11 documentation | docs URL | software documentation; note says no peer-reviewed paper at time of writing |
| Efron and Tibshirani 1993 | book record | title, publisher and year match |

## Context checks

- **AquaTax-4:** the Zenodo description explicitly lists per-image predictions of five detectors,
  split files, the leakage-audit script, and evaluation/bootstrap scripts, so the Related work
  sentence is supported. The benchmark is a dataset, not a controlled degradation study, so Table 1
  leaves degradation design, repeats and box split as n.r.
- **Raisi:** the article's highlights and abstract confirm 29 development videos, 75 held-out
  videos, seven open-vocabulary detectors, OWLv2 at 0.220 held-out AP, and SAM 3 at 1008 px at
  0.423; "source-group bootstrap" is in the paper's method. The "student: 2" cell in Table 1 is
  from the paper's two-seed student comparison.
- **Sumon et al.:** the abstract confirms the YOLO v8--v10 / Faster R-CNN / RT-DETR comparison
  and the four ensemble strategies on FloW-Img; Table 1's "single dataset" is correct.
- **Wang et al. (CAI):** the Crossref record and the paper's protocol confirm 15 corruptions, five
  levels, three datasets, five repeats and averaged relative mAP preservation.
- **Degradation-aware study:** Zenodo abstract confirms two maritime datasets, six degradation
  families at five levels, one compact detector family, and a WSODD cross-dataset test; it is a
  single-run report, so Table 1's "single run" and the no-spread statement stand.
- **Bouthillier et al.:** cited only for the general point that benchmark variance is a studied
  problem, which the paper supports.
- **He et al.:** the public page confirms a group-disjoint holdout, three seeds (42, 2026, 3407)
  reported as mean ± SD, test-time brightness/contrast perturbations and a TrashCan external test.
  It is a single-detector-family method study, not a multi-detector or split-variance benchmark;
  no numerical values from it are used in this paper. Only its public HTML page was read, not a
  full PDF.

- **Xie et al.:** the publisher abstract and a methods excerpt confirm a lightweight GBS-YOLO detector for floating garbage on USVs, with simulated rain and occlusion test sets and AP50 gains. The full text was not accessible; a search snippet mentions a dataset-repartition experiment, but that is not used in the paper. The Table 1 row leaves Repeats and Box split as n.r.

## Residual notes

- The Roboflow page did not respond through the proxy on 2026-12-15; version, image count and
  license were checked from the exported `data.yaml` and the source README, not from the live page.
- Raisi is cited with volume year 2027 while published online in November 2026; the reference note
  records the online date. This follows the journal's volume assignment.
- No citation was found to overstate its source in the checked sentences. Judgement calls would
  be listed here rather than silently rewritten.
- The He et al. evidence is from the public MDPI page (abstract and results text); no number from
  it is used in the manuscript.
- **Xie full text (2026-12-15 晚)**：出版商页面与 PDF 均被访问限制；只用了摘要、方法片段与 Crossref 元数据。split-sensitivity 的搜索片段仍未核实，正文不写该细节。
- **Xie full text unavailable 2026-12-17**：全文拿不到；保留摘要/方法片段级引用，Table 1 的 Repeats/Box split 留 n.r.，split 实验细节不写进论文；按 2026-12-17 review-8 的决定关闭待核。
- **D2 范围冻结（2026-12-15 晚）**：论文改为单域 D1 后，Turbid-floater 只在 Limitations 的排除说明中出现；D2 的数字、表格、图、r 与 2,029 前缀组不再属于论文。Zhong et al. 仍作为排除说明的引用保留。