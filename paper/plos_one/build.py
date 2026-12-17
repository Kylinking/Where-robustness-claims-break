#!/usr/bin/env python3
"""Build the PLOS ONE main manuscript and the S1 Appendix (SI) PDF source."""

import re
from pathlib import Path

PLOS = Path(__file__).resolve().parent
PAPER = PLOS.parent

MAIN_SECTIONS = [
    "01_intro.tex",
    "02_related.tex",
    "03_method.tex",
    "04_experiments.tex",
    "05_discussion.tex",
    "06_conclusion.tex",
    "07_declarations.tex",
]


def transform_section(text, numbered=False):
    if not numbered:
        text = re.sub(r"\\(section|subsection|subsubsection)\{", r"\\\1*{", text)
    def table_repl(m):
        p = PAPER / m.group(1)
        if not p.exists() and p.suffix != ".tex":
            p = p.with_suffix(".tex")
        return p.read_text().rstrip()
    text = re.sub(r"\\input\{(tables/[^}]+)\}", table_repl, text)
    text = re.sub(r"^[ \t]*\\includegraphics(\[[^]]*\])?\{[^}]*\}[ \t]*\n", "", text, flags=re.M)
    return text


def si_tables(text):
    """Keep SI tables in source order and prevent them floating above the S1 title."""
    text = re.sub(r"\\begin\{table\*?\}\[[^\]]*\]", r"\\begin{table}[H]", text)
    text = text.replace("\\end{table*}", "\\end{table}")
    return text


def abstract_text():
    s = (PAPER / "sections" / "00_abstract.tex").read_text()
    s = s.replace("\\begin{abstract}", "").replace("\\end{abstract}", "")
    s = s.split("\\vspace{0.5em}")[0]
    s = s.replace("\\noindent", "").strip()
    return s


def check_refs(text, where):
    """Fail the build if any local reference has no label in the same document."""
    labels = set(re.findall(r"\\label\{([^}]+)\}", text))
    refs = set(re.findall(r"\\(?:ref|eqref)\{([^}]+)\}", text))
    missing = sorted(refs - labels)
    if missing:
        raise SystemExit("unresolved references in %s: %s" % (where, ", ".join(missing)))


SI_PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{booktabs}
\usepackage{float}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage[hidelinks]{hyperref}
\usepackage{xurl}
\usepackage[numbers,sort&compress]{natbib}
\begin{document}
"""


def main():
    body = []
    for name in MAIN_SECTIONS:
        body.append(transform_section((PAPER / "sections" / name).read_text().strip()))
    main_text = "\n\n".join(body)
    # The PLOS main file carries no appendix; its data statement points to S1 Appendix.
    main_text = main_text.replace("Appendix~\\ref{app:reproducibility}", "S1 Appendix")
    # The S1 tables keep their own numbering: Table 1=tab:full, Table 2=tab:f1,
    # Table 3=tab:ci. Rewrite main-text references to those tables before compiling.
    main_text = main_text.replace("Table~\\ref{tab:f1}", "S1 Table 2")
    main_text = main_text.replace("Table~\\ref{tab:ci}", "S1 Table 3")
    check_refs(main_text, "PLOS main manuscript")

    title = ("Where robustness claims break: a box-level evaluation of "
             "aquatic debris detectors under controlled image degradation")

    front = r"""\begin{document}
\vspace*{0.2in}

\begin{flushleft}
{\Large
\textbf{Where robustness claims break: a box-level evaluation of underwater debris detectors under controlled image degradation}
}
\newline
\\
Wentao Kang\textsuperscript{1*}
\\
\small ORCID: \url{https://orcid.org/0009-0004-6815-7888}
\\
\bigskip
\textbf{1} Leshan Vocational and Technical College, Leshan, Sichuan, China
\\
\bigskip
* Corresponding author. E-mail: kangwentao@lszyxy.edu.cn
\end{flushleft}

\section*{Abstract}
"""

    backmatter = r"""
\section*{Supporting information}
\paragraph*{S1 Appendix.} \textbf{Supplementary tables and reproducibility details.}
Full degradation matrix, group and split provenance, threshold sensitivity, and paired bootstrap intervals.
"""

    tail = r"""\bibliography{refs}
"""

    out = []
    out.append((PLOS / "preamble.tex").read_text().rstrip())
    out.append("")
    out.append(front)
    out.append(abstract_text())
    out.append("")
    out.append("\\clearpage")
    out.append("\\newgeometry{top=0.85in,left=1in,right=1in,footskip=0.75in}")
    out.append("\\linenumbers")
    out.append("")
    out.append(main_text)
    out.append("")
    out.append(tail)
    out.append(backmatter)
    out.append("\\end{document}")
    target = PLOS / "manuscript.tex"
    target.write_text("\n".join(out) + "\n")
    print("wrote", target)

    app = (PAPER / "sections" / "90_appendix.tex").read_text().strip()
    app_body = si_tables(transform_section(app, numbered=True))
    check_refs(app_body, "S1 Appendix")
    si = [
        SI_PREAMBLE.rstrip(),
        "",
        "\\section*{S1 Appendix. Supplementary tables and reproducibility details}",
        "",
        "\\appendix",
        "",
        app_body,
        "",
        "\\bibliographystyle{plos2025}",
        "\\bibliography{refs}",
        "\\end{document}",
        "",
    ]
    si_target = PLOS / "S1_Appendix.tex"
    si_target.write_text("\n".join(si))
    print("wrote", si_target)


if __name__ == "__main__":
    main()