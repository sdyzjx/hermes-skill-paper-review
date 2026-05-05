---
name: paper-review
description: "End-to-end paper review pipeline: discovery → download → pdfnav parsing → 4-layer progressive reading → figure extraction → Chinese LaTeX report → PDF output."
version: 3.0.0
author: t0ryam
license: MIT
metadata:
  hermes:
    tags: [research, papers, pdfnav, latex, review, arxiv, academic]
    related_skills: [pdfnav, arxiv]
---

# Paper Review Pipeline

Complete end-to-end workflow for academic paper review: from discovery to polished Chinese PDF report. Combines paper search, structured PDF parsing, progressive deep-reading, figure extraction, and LaTeX compilation into a single reusable pipeline.

## When to Use

- User asks to "精读" (close-read / deep-read) a paper and produce a summary PDF
- User asks to find and review papers on a topic
- User asks to organize a paper's content into an analytical structure
- User asks to extract figures and combine them with analysis

## Prerequisites

```bash
# Required
pdfnav                          # Structured PDF parser (npm)
xelatex + ctex + xeCJK          # LaTeX compilation
node >= 24                      # For pdfnav

# Optional
brew install poppler             # pdftoppm for PDF rendering
pip install PyMuPDF              # Fallback if pdfnav unavailable
```

## Quick Start

```bash
# Single paper review
curl -L -o /tmp/paper.pdf "https://arxiv.org/pdf/2410.07087"
# → follow 4-layer pipeline below → output 精读报告_Title_ID.pdf
```

---

## Phase 1: Paper Discovery

### arXiv Search

```bash
# By keyword (latest)
curl -s "https://export.arxiv.org/api/query?search_query=all:QUERY&max_results=10&sortBy=submittedDate&sortOrder=descending"

# By category
curl -s "https://export.arxiv.org/api/query?search_query=cat:cs.CV&sortBy=submittedDate&sortOrder=descending&max_results=10"

# By ID
curl -s "https://export.arxiv.org/api/query?id_list=2410.07087"
```

Parse XML output:
```bash
curl -s "URL" | python3 -c "
import sys, xml.etree.ElementTree as ET
ns = {'a': 'http://www.w3.org/2005/Atom'}
root = ET.parse(sys.stdin).getroot()
for i, entry in enumerate(root.findall('a:entry', ns)):
    title = entry.find('a:title', ns).text.strip().replace('\n', ' ')
    arxiv_id = entry.find('a:id', ns).text.strip().split('/abs/')[-1]
    published = entry.find('a:published', ns).text[:10]
    authors = ', '.join(a.find('a:name', ns).text for a in entry.findall('a:author', ns)[:3])
    if len(entry.findall('a:author', ns)) > 3: authors += ' et al.'
    summary = entry.find('a:summary', ns).text.strip().replace('\n', ' ')[:250]
    print(f'{i+1}. [{arxiv_id}] {title}')
    print(f'   {authors} | {published}')
    print(f'   {summary}...')
    print()
"
```

### Semantic Scholar (Citations + Relevance Sort)

```bash
# Search with citation counts
curl -s "https://api.semanticscholar.org/graph/v1/paper/search?query=QUERY&limit=20&fields=title,authors,year,citationCount,externalIds,abstract" | python3 -c "
import sys, json
data = json.load(sys.stdin)
papers = sorted(data.get('data', []), key=lambda x: x.get('citationCount', 0), reverse=True)
for i, p in enumerate(papers[:10]):
    title = p.get('title', 'N/A')
    year = p.get('year', 'N/A')
    cites = p.get('citationCount', 0)
    arxiv_id = p.get('externalIds', {}).get('ArXiv', 'N/A')
    authors = ', '.join(a['name'] for a in p.get('authors', [])[:3])
    if len(p.get('authors', [])) > 3: authors += ' et al.'
    abstract = (p.get('abstract') or '')[:250]
    print(f'{i+1}. [{cites} cites] {title}')
    print(f'   {authors} | {year} | arXiv: {arxiv_id}')
    print(f'   {abstract}...')
    print()
"
```

### Domain Disambiguation Pitfall

For engineering/applied topics, use `ti:` (title) prefix to avoid physics noise:
```bash
# GOOD: Title-based search
curl -s "https://export.arxiv.org/api/query?search_query=ti:insulator+AND+ti:defect+detection&max_results=20"

# BAD: all: floods with irrelevant results
curl -s "https://export.arxiv.org/api/query?search_query=all:insulator+AND+all:defect+detection"
```

---

## Phase 2: PDF Download & Parsing

### Download

```bash
curl -L -o /tmp/paper.pdf "https://arxiv.org/pdf/ARXIV_ID"
```

### pdfnav Pipeline

```bash
# 1. Initialize workspace
pdfnav init /tmp/paper.pdf -o /tmp/out_TITLE
# Returns JSON: {"outputDir": "/tmp/out_TITLE/doc-XXXX", ...}
WORKDIR="/tmp/out_TITLE/doc-XXXX"

# 2. Render pages
pdfnav render-pages $WORKDIR

# 3. OCR parse
pdfnav parse-pages $WORKDIR

# 4. Normalize (REQUIRED: --batch and --pages flags)
BATCH=$(ls $WORKDIR/raw/ocr/batch-*.json | head -1)
PAGES=$(ls $WORKDIR/assets/page_renders/page-*.png | wc -l)
pdfnav normalize-pages $WORKDIR --batch $BATCH --pages 1-$PAGES

# 5. Build structure
pdfnav build-structure $WORKDIR

# 6. Extract images
pdfnav extract-images $WORKDIR

# 7. Inspect TOC
pdfnav inspect-toc $WORKDIR
```

**Pitfall**: `normalize-pages` requires both `--batch` and `--pages` flags. Always pass them explicitly.

### Fallback: PyMuPDF (if pdfnav unavailable)

```python
import fitz
doc = fitz.open("/tmp/paper.pdf")
for i, page in enumerate(doc):
    text = page.get_text()
```

---

## Phase 3: Progressive 4-Layer Reading

**Core principle**: Don't dump all sections at once. Read progressively to build understanding layer by layer.

### Focus Priorities (ordered)

1. **Gap洞察与Gap逻辑链** — limitation → prior attempt → remaining problem → motivation
2. **Motivation导出** — evidence → insight → design choice
3. **核心Methodology与实现** — core technical contribution, key design choices
4. **实验结果** — supporting evidence, ablations

### Layer 1: Skeleton Scan

```bash
pdfnav query $WORKDIR --section sec-1  # abstract + intro
```

Extract text:
```bash
pdfnav query $WORKDIR --section sec-1 2>&1 | python3 -c "
import sys, json
data = json.load(sys.stdin)
for match in data.get('matches', []):
    node = match.get('node', {})
    text = node.get('text', '')
    ntype = node.get('type', '')
    if text and ntype in ('paragraph', 'heading'):
        print(f'[{ntype}] {text}')
        print()
"
```

**Must output**:
- 核心任务 (1-2 sentences)
- 方法概述 (1 sentence)
- 关键贡献 (bullet list)
- **Gap逻辑链初判** — which sections contain the gap story
- **Decision**: section priority list for Layer 2

### Layer 2: Targeted Deep-Read

Query sections by priority (adjust based on Layer 1):
```bash
pdfnav query $WORKDIR --section sec-X  # Gap/motivation
pdfnav query $WORKDIR --section sec-Y  # Method details
```

**Per section must output**:
- Role in gap chain (limitation / attempt / remaining problem)
- Key formulas and design choices
- Decision: do we need adjacent sections?

### Layer 3: Supplementary Validation

Only if needed:
```bash
pdfnav query $WORKDIR --section sec-Z  # ablation, numbers, limitations
```

**Must output**: specific experiment numbers, ablation findings, limitations

### Layer 4: LaTeX Assembly

See Phase 5 below.

### Handling Long Papers (40+ pages)

- **Layer 1 is critical** — `inspect-toc` will be long. Focus on main body's 5-8 key sections.
- **Section count ≠ content density** — many sections are short (background, notation).
- **Token budget**: ~1.8K tokens/page average. Plan Layer 2 queries accordingly.
- **Typical priority**: Introduction → Method(s) → Experiments main results → Ablation → Conclusion.

---

## Phase 4: Figure Extraction & Identification

### Source: pdfnav extracted images

Key figures are in `$WORKDIR/assets/images/pNNNN-img-MM.png`. Full page renders (for tables) are in `$WORKDIR/assets/page_renders/page-NNNN.png`.

### Identify figures with vision_analyze

Batch 3-4 images at a time:
```bash
# For each extracted image, ask vision_analyze:
"What figure is this? Is it Figure N showing [expected description]?"
```

### Rules

- **Use individually extracted images** (`assets/images/`) for figures — NEVER insert full page renders for figures
- **Full page renders** are ONLY acceptable for tables (which can't be extracted as separate images)
- **Filter small images**: images < 100px width/height are icons/logos, skip them
- **Subfigures**: use `\subcaption` package for multi-panel figures (Figure 2a, 2b, etc.)

### Fallback for complex figures

If a figure isn't captured by individual image extraction, render the full page:
```python
from pdf2image import convert_from_path
imgs = convert_from_path("paper.pdf", first_page=N, last_page=N, dpi=200)
imgs[0].save(f"/tmp/figures/page_{N}.png")
```

---

## Phase 5: LaTeX Report Assembly

### 8-Part Chinese Academic Structure

Sections restructured to emphasize gap logic chain (sections 2→3→4→5 must form a coherent chain):

1. **核心任务** — problem + why it matters
2. **现有方法与存在的不足** — existing approaches, specific limitations (gap part 1)
3. **已有研究如何解决不足** — prior attempts (gap part 2)
4. **又引入什么问题** — remaining problems (gap part 3 → motivation emerges)
5. **本文方法** — core methodology addressing the gap
6. **实现路径** — implementation details
7. **实验设置** — setup and baselines
8. **实验结果** — results, ablations, analysis + 总结

### LaTeX Template

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[UTF8,fontset=mac]{ctex}
\usepackage[margin=2.2cm]{geometry}
\usepackage{graphicx,booktabs,amsmath,hyperref,enumitem,caption,float,xcolor,titlesec,subcaption}
\usepackage[backgroundcolor=blue!5,linewidth=0pt,innerleftmargin=8pt,innerrightmargin=8pt]{mdframed}
\graphicspath{{figures/}}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small 精读报告：PAPER_TITLE}
\fancyhead[R]{\small \thepage}
\renewcommand{\headrulewidth}{0.4pt}

\title{\LARGE\textbf{论文精读报告}\\[6pt]
\large FULL_PAPER_TITLE\\[4pt]
\normalsize arXiv: ARXIV_ID | YEAR | 引用数: CITATIONS}
\author{精读生成 by Hermes Agent}
\date{\today}

\newmdenv[backgroundcolor=blue!5,linewidth=0pt,innerleftmargin=8pt,innerrightmargin=8pt]{keybox}

\begin{document}
\maketitle
\thispagestyle{fancy}

\noindent\textbf{摘要：}REVIEW_SUMMARY

\tableofcontents
\newpage

%% Section 1: 核心任务
%% Section 2: 现有方法与存在的不足 (Gap Part 1)
%% Section 3: 已有研究如何解决不足 (Gap Part 2)
%% Section 4: 又引入什么问题 (Gap Part 3 → Motivation)
%% Section 5: 本文方法 (Core Methodology)
%% Section 6: 实现路径 (Implementation)
%% Section 7: 实验设置 (Experimental Setup)
%% Section 8: 实验结果 + 总结 (Results + Conclusion)

\end{document}
```

### Writing Rules

- `xelatex` + `ctex` with `[UTF8,fontset=mac]` (macOS) or `[UTF8]` (Linux)
- **NO** `\begin{abstract}`, use `\noindent\textbf{摘要：}` instead
- **Target**: ~12 pages, high info density, continuous prose
- **Figures**: use individually extracted images, NOT full page renders
- **Tables**: use `booktabs` for programmatic tables; full page renders acceptable only for complex tables
- **keybox**: use `\begin{keybox}...\end{keybox}` for key contributions/insights
- **Gap chain**: sections 2→3→4→5 must form a coherent logical chain
- **Chinese output** by default; English technical terms inline

### Figure Integration in LaTeX

```latex
% Single figure
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{fig1_platform_overview.png}
    \caption{Figure caption}
    \label{fig:overview}
\end{figure}

% Subfigures (panel a, b)
\begin{figure}[H]
    \centering
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{fig2a.png}
        \caption{Panel A}
    \end{subfigure}
    \hfill
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{fig2b.png}
        \caption{Panel B}
    \end{subfigure}
    \caption{Overall caption}
    \label{fig:data}
\end{figure}
```

### Compile

```bash
mkdir -p /tmp/out_review
# Copy figures to /tmp/out_review/figures/
# Write .tex file as review.tex (NOT main.tex)
cd /tmp/out_review
xelatex -interaction=nonstopmode review.tex
xelatex -interaction=nonstopmode review.tex  # second pass for cross-refs

# Rename output
cp review.pdf "精读报告_Title_ArxivID.pdf"
```

**Run twice** to resolve cross-references and page numbers.

### Output Naming

**ALWAYS** use descriptive names: `精读报告_TitleShort_ArxivID.pdf`
**NEVER** use `main.pdf` or generic names.

---

## Parallel Execution (Multiple Papers)

When reviewing multiple papers:

1. Launch subagents in batches of 3 (max_concurrent)
2. Each subagent runs the full pipeline autonomously
3. Each subagent's summary MUST include Layer 1 skeleton + Layer 2 gap analysis + PDF path
4. No user interaction during pipeline — report intermediate results in final output
5. If any subagent fails, retry individually

### Subagent Final Summary Template

```
## Layer 1: 骨架扫描
- 核心任务: ...
- 方法概述: ...
- 关键贡献: ...
- Gap逻辑链初判: ...

## Layer 2: 定向深读
- Section X (gap角色): ...
- Section Y (method细节): ...

## Layer 3: 补充验证
- 关键数据: ...
- 局限性: ...

## 输出
- PDF路径: /tmp/out_review/精读报告_Title_ID.pdf
- 页数: N页
```

---

## Pitfalls

1. **Comprehensive coverage**: Do NOT skip appendix, ablations, discussion, or supplementary. User expects thorough coverage.
2. **Chinese output**: Always Chinese for reviews. `xelatex` + `ctex`.
3. **Image extraction**: Use individual extracted images for figures, full page renders ONLY for tables.
4. **Small images**: Filter out < 100px — these are icons/logos.
5. **LaTeX CJK**: Use `[UTF8,fontset=mac]` on macOS. Do NOT set `\setCJKmainfont{Noto Sans CJK SC}` — produces garbled output.
6. **abstract environment**: Can cause `\end{document}` errors. Use `\noindent\textbf{摘要：}` instead.
7. **Output naming**: Always `精读报告_Title_ArxivID.pdf`, never `main.pdf`.
8. **pdfnav normalize**: Requires `--batch` and `--pages` flags explicitly.
9. **OCR costs**: ~1.8K tokens/page. Budget for long papers.
10. **Gap chain**: Sections 2→3→4→5 must form a coherent logical chain. If reader can't follow, the review fails.
11. **vision_analyze batching**: Batch 3-4 images at a time for figure identification.
12. **xelatex twice**: Run twice for cross-references and page numbers.
