#!/usr/bin/env python3
"""Build the PLOS ONE submission manuscript (single .tex, no embedded figures)."""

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
    # inline table inputs
    def table_repl(m):
        p = PAPER / m.group(1)
        if not p.exists() and p.suffix != ".tex":
            p = p.with_suffix(".tex")
        return p.read_text().rstrip()
    text = re.sub(r"\\input\{(tables/[^}]+)\}", table_repl, text)
    # PLOS: figures are uploaded separately, captions stay in the manuscript
    text = re.sub(r"^[ \t]*\\includegraphics(\[[^]]*\])?\{[^}]*\}[ \t]*\n", "", text, flags=re.M)
    return text


def abstract_text():
    s = (PAPER / "sections" / "00_abstract.tex").read_text()
    s = s.replace("\\begin{abstract}", "").replace("\\end{abstract}", "")
    s = s.split("\\vspace{0.5em}")[0]
    s = s.replace("\\noindent", "").strip()
    return s


def main():
    body = []
    for name in MAIN_SECTIONS:
        body.append(transform_section((PAPER / "sections" / name).read_text().strip()))
    app = (PAPER / "sections" / "90_appendix.tex").read_text().strip()
    body.append("\\appendix" )
    body.append(transform_section(app, numbered=True))

    title = ("Where robustness claims break: a two-domain, box-level evaluation of "
             "aquatic debris detectors under controlled image degradation")

    front = r"""\begin{document}
\vspace*{0.2in}

\begin{flushleft}
{\Large
\textbf{Where robustness claims break: a two-domain, box-level evaluation of aquatic debris detectors under controlled image degradation}
}
\newline
\\
Wentao Kang\textsuperscript{1*}
\\
\bigskip
\textbf{1} Leshan Vocational and Technical College, Leshan, Sichuan, China
\\
\bigskip
* Corresponding author. E-mail: kylinsmail@gmail.com
\end{flushleft}

\section*{Abstract}
"""

    tail = r"""\bibliography{refs}
\end{document}
"""

    out = []
    out.append((PLOS / "preamble.tex").read_text().rstrip())
    out.append("" )
    out.append(front)
    out.append(abstract_text())
    out.append("" )
    out.append("\\clearpage")
    out.append("\\newgeometry{top=0.85in,left=1in,right=1in,footskip=0.75in}")
    out.append("\\linenumbers")
    out.append("" )
    out.append("\n\n".join(body))
    out.append("" )
    out.append(tail)
    target = PLOS / "manuscript.tex"
    target.write_text("\n".join(out) + "\n")
    print("wrote", target)


if __name__ == "__main__":
    main()
