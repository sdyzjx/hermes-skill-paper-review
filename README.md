# Paper Review Skill

End-to-end paper review pipeline for [Hermes Agent](https://hermes-agent.nousresearch.com): discovery → download → structured parsing → progressive deep-reading → figure extraction → Chinese LaTeX PDF report.

## Features

- 🔍 **Paper Discovery** — arXiv API + Semantic Scholar (sorted by citations)
- 📄 **Structured Parsing** — pdfnav CLI for full PDF structure extraction (TOC, sections, images)
- 🧠 **4-Layer Progressive Reading** — skeleton scan → targeted deep-read → validation → assembly
- 🖼️ **Figure Extraction** — individually extracted figures, not full page renders
- 📝 **8-Part Chinese Report** — gap logic chain structure, xelatex + ctex
- 🔄 **Parallel Execution** — multi-paper review via subagents

## Quick Start

```bash
# In Hermes Agent, just say:
"帮我精读这篇论文 https://arxiv.org/pdf/2410.07087"
"找10篇关于 UAV VLN 的热门论文"
```

## Pipeline

```
┌─────────────┐    ┌──────────────┐    ┌───────────────────┐
│  Discovery   │───▶│   Download   │───▶│  pdfnav Parsing    │
│ arXiv + S2   │    │  curl arxiv  │    │ init→render→OCR→   │
└─────────────┘    └──────────────┘    │ normalize→structure│
                                       └───────────────────┘
                                              │
                                              ▼
┌─────────────┐    ┌──────────────┐    ┌───────────────────┐
│  LaTeX PDF   │◀──│   Figure     │◀──│  4-Layer Reading   │
│  Compile     │    │  Extraction  │    │ skeleton→deep→     │
│ xelatex×2    │    │ vision_match │    │ validate→assemble  │
└─────────────┘    └──────────────┘    └───────────────────┘
```

## 8-Part Report Structure

The report uses a **gap logic chain** as its spine (sections 2→3→4→5):

1. **核心任务** — problem + why it matters
2. **现有方法与存在的不足** — existing approaches, limitations *(gap part 1)*
3. **已有研究如何解决不足** — prior attempts *(gap part 2)*
4. **又引入什么问题** — remaining problems *(gap part 3 → motivation)*
5. **本文方法** — core methodology
6. **实现路径** — implementation details
7. **实验设置** — setup and baselines
8. **实验结果** — results, ablations, summary

## Prerequisites

```bash
# Required
npm install -g pdfnav         # Structured PDF parser
brew install --cask mactex     # or: brew install texlive + tlmgr install ctex

# Optional
pip install PyMuPDF            # Fallback PDF parser
brew install poppler           # pdftoppm for page rendering
```

## Output

PDF files are always named descriptively:
```
精读报告_Towards_Realistic_UAV_VLN_2410.07087.pdf
```

Never `main.pdf`.

## File Structure

```
paper-review/
├── SKILL.md                      # Full skill documentation
├── README.md                     # This file
├── scripts/
│   └── search_papers.py          # arXiv + Semantic Scholar search helper
├── templates/
│   └── review-template.tex       # LaTeX template for reports
└── references/
    └── review-structures.md      # Analytical framework reference
```

## Usage in Hermes Agent

This skill is loaded by Hermes Agent when the user requests paper review. It provides:

- **Search commands** for paper discovery
- **pdfnav pipeline** for structured PDF parsing
- **4-layer progressive reading** strategy
- **LaTeX template** with 8-part gap logic structure
- **Figure handling** rules (individual images, not page renders)
- **Naming conventions** for output PDFs

## License

MIT
