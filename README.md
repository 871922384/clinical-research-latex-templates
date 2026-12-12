# Clinical Research LaTeX Templates

**Eight journal-neutral LaTeX templates for clinical research manuscripts, protocols, cover letters and point-by-point reviewer responses. Every template compiles with `pdflatex` and ships with a `Makefile`, a synthetic `references.bib` and a reporting-guideline map.**

**八套期刊中立的临床医学科研 LaTeX 模板：论文、研究方案、投稿信与逐条审稿回复。全部模板通过 `pdflatex` 实测编译，附 `Makefile`、合成示例 `references.bib` 与报告规范对照。**

[![CI](https://github.com/871922384/clinical-research-latex-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/871922384/clinical-research-latex-templates/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![TeX Live](https://img.shields.io/badge/TeX%20Live-2024%2B-008080.svg)](https://www.tug.org/texlive/)

---

## What this is / 这是什么

A small, deliberately boring template set. Each directory is a complete, self-contained LaTeX project: one `main.tex`, one `references.bib`, one `Makefile`. There is no class file to install, no custom package, no journal branding and no copyrighted macro. Copy a directory, replace the placeholders, compile.

一套刻意保持简单的模板集。每个目录都是完整、自包含的 LaTeX 工程：一个 `main.tex`、一个 `references.bib`、一个 `Makefile`。不需要安装文档类，不依赖自定义宏包，不含任何期刊品牌或版权受限内容。复制目录、替换占位符、编译即可。

The templates are **journal-neutral**. They follow the structure of the relevant reporting guideline (CONSORT, STROBE, PRISMA 2020, STARD 2015, TRIPOD, CARE, SPIRIT) but do not reproduce a publisher's house style. Always check the target journal's author instructions before submission.

模板**不绑定任何期刊**。结构遵循对应报告规范（CONSORT、STROBE、PRISMA 2020、STARD 2015、TRIPOD、CARE、SPIRIT），但不复制任何出版社的排版样式。投稿前请以目标期刊的作者指南为准。

---

## The eight templates / 八套模板

| # | Directory | Design | Reporting map | What is inside |
|---|---|---|---|---|
| 1 | [`templates/01-rct-consort`](templates/01-rct-consort/main.tex) | Randomised controlled trial | CONSORT 2010 | Participant flow, Table 1 baseline, Table 2 outcomes, randomisation and blinding paragraphs |
| 2 | [`templates/02-observational-strobe`](templates/02-observational-strobe/main.tex) | Cohort, case-control or cross-sectional | STROBE | Exposure and outcome definitions, confounding, Table 1 characteristics, adjusted model table |
| 3 | [`templates/03-systematic-review-prisma`](templates/03-systematic-review-prisma/main.tex) | Systematic review and meta-analysis | PRISMA 2020 | Flow table with conservation counts, forest-plot placeholder, RoB 2 traffic-light table |
| 4 | [`templates/04-diagnostic-stard`](templates/04-diagnostic-stard/main.tex) | Diagnostic accuracy | STARD 2015 | 2x2 table, accuracy measures, ROC and decision-curve placeholders, reference standard |
| 5 | [`templates/05-prediction-model-tripod`](templates/05-prediction-model-tripod/main.tex) | Prediction model development and validation | TRIPOD | Model coefficients, discrimination, calibration and decision-curve sections |
| 6 | [`templates/06-case-report-care`](templates/06-case-report-care/main.tex) | Case report | CARE | Timeline table, patient information placeholders, informed-consent statement |
| 7 | [`templates/07-study-protocol-spirit`](templates/07-study-protocol-spirit/main.tex) | Clinical study protocol | SPIRIT | Milestones, schedule of assessments, sample-size paragraph, ethics and dissemination |
| 8 | [`templates/08-cover-letter-and-response-to-reviewers`](templates/08-cover-letter-and-response-to-reviewers/main.tex) | Submission package | Journal-neutral | Cover letter, `longtable` point-by-point response, revision summary |

Every template uses **synthetic placeholder data** only. There are no real patients, no protected health information, no real trial registration numbers and no real institutional names.

所有模板只使用**合成占位数据**。不含真实患者、可识别健康信息、真实试验注册号或真实机构名称。

---

## Quick start / 快速开始

### Overleaf

1. Download or clone this repository.
2. Zip one template directory, e.g. `templates/01-rct-consort/`.
3. In Overleaf choose **New Project -> Upload Project** and upload the zip.
4. Set the compiler to **pdfLaTeX** and press **Recompile**.

Overleaf needs only the files in that one directory. `main.tex` is the entry point; `references.bib` is beside it.

### Local TeX Live

```bash
cd templates/01-rct-consort
make            # pdflatex -> bibtex -> pdflatex -> pdflatex
make clean      # remove aux, log, bbl, blg, out and the built PDF
```

Requirements: a TeX Live installation with `pdflatex`, `bibtex`, `booktabs`, `longtable`, `tabularx`, `xcolor`, `natbib`, `geometry`, `caption`, `setspace` and `hyperref`. These are in TeX Live `basic` plus `latex-extra` on most systems. No shell escape is needed.

### Compile every template at once

```bash
make -C templates all
```

or from the repository root:

```bash
make all
```

---

## Repository layout / 目录结构

```text
clinical-research-latex-templates/
├── templates/
│   ├── 01-rct-consort/
│   │   ├── main.tex
│   │   ├── references.bib
│   │   └── Makefile
│   ├── ... (8 directories)
├── tests/
│   └── test_templates.py
├── .github/workflows/ci.yml
├── Makefile
├── README.md
├── LICENSE
├── CITATION.cff
└── .gitignore
```

---

## Lawful open-access references / 合法 OA 引文

`references.bib` in every template starts with synthetic entries so the document compiles out of the box. To add a real open-access record, use the public Jikeyan API and keep the returned metadata unchanged:

```bash
# 1. Search 750,000 open-access biomedical papers
curl -sS --compressed "https://global.jikeyan.cn/api/v1/oa-papers/search?q=heart+failure&limit=3"

# 2. Download one record as standard BibTeX
curl -sS --compressed "https://global.jikeyan.cn/api/v1/oa-papers/SLUG.bib"
```

Replace `SLUG` with the `slug` returned by the search. The API is read-only, needs no key and returns metadata plus a lawful `oa_url`; it does not return paywalled full text. The OpenAPI document is at <https://global.jikeyan.cn/api/v1/openapi.json>.

`references.bib` 每个模板都自带合成条目，开箱即可编译。要加入真实开放获取文献，用上面的公开 API 检索并下载 BibTeX，保留返回的元数据与 `oa_url`。API 只读、免鉴权、不返回付费全文。

---

## Reporting guidelines and companion tools / 报告规范与配套工具

| Resource | What it provides |
|---|---|
| [`jikeyan-research-mcp`](https://github.com/871922384/jikeyan-research-mcp) | 27 read-only MCP tools, including reporting checklists, PRISMA 2020 flow generation and a ten-design PubMed query builder |
| [`clinical-study-protocol-generator-cli`](https://github.com/871922384/clinical-study-protocol-generator-cli) | Generates a complete protocol skeleton for ten designs in Markdown, JSON or LaTeX |
| [`medical-systematic-review-prisma-cli`](https://github.com/871922384/medical-systematic-review-prisma-cli) | PRISMA 2020 SVG flow diagram, three-level de-duplication and RoB 2 plots |
| [`clinical-biostatistics-r-templates`](https://github.com/871922384/clinical-biostatistics-r-templates) | 16 R scripts for sample size, Table 1/2, survival, competing risks, ROC/DCA, meta-analysis and more |
| [JiYan Research](https://global.jikeyan.cn/en/) | Public MeSH browser, OA paper browser, OA journal directory and methodology guides |

These links are optional. The LaTeX templates do not call any service at compile time.

这些链接是可选的。模板编译时不访问任何网络服务。

---

## Tests and CI / 测试与持续集成

```bash
python3 -m unittest discover -s tests -v
```

The suite uses only the Python standard library. It checks:

- all eight template directories and their required files exist;
- every `main.tex` has a document class, title, abstract, bibliography and at least one citation;
- braces and `\begin{...}` / `\end{...}` environments are strictly balanced;
- every citation key resolves to an entry in `references.bib`;
- the compliance scan returns zero findings;
- if `pdflatex` is installed, all eight templates compile to PDF with zero errors.

CI runs the same suite on Ubuntu with a lightweight TeX Live installation.

测试仅用 Python 标准库，覆盖目录完整性、LaTeX 括号与环境配对、引文键、合规红线扫描，以及本机存在 `pdflatex` 时对八套模板的真实编译。

---

## Scope and boundaries / 适用范围与边界

- These are **writing and formatting templates**, not medical advice, not a diagnostic tool and not a clinical decision aid.
- They are **journal-neutral**. They do not claim affiliation with, endorsement by, or compatibility with any journal, publisher, society or institution.
- They contain **no commercial citation-metric values, no journal ranking tiers and no paywall workarounds**.
- They contain **no patient data and no protected health information**. Every clinical value is a placeholder such as `[age]`, `[sex]` or `[comorbidity]`.
- They do **not** replace ethics approval, trial registration, a statistician's review or the target journal's author instructions.
- The synthetic bibliography entries are fictional and must not be cited as real evidence.

- 这些是**写作与排版模板**，不是医疗建议、诊断工具或临床决策辅助。
- 模板**不绑定期刊**，不声称与任何期刊、出版社、学会或机构存在合作、认可或兼容关系。
- 不含**商业影响因子数值、期刊分区排名或付费墙绕过方法**。
- 不含**患者数据或可识别健康信息**，所有临床数值均为 `[age]`、`[sex]`、`[comorbidity]` 一类占位符。
- 不替代伦理审批、试验注册、统计师复核或目标期刊的作者指南。
- 合成参考文献条目为虚构示例，不得作为真实证据引用。

---

## License and citation / 许可与引用

Code and templates are released under the MIT License. See [LICENSE](LICENSE). If you use the templates in teaching or tooling, cite the repository using [CITATION.cff](CITATION.cff).

代码与模板采用 MIT 许可，见 [LICENSE](LICENSE)。用于教学或工具集成时，请按 [CITATION.cff](CITATION.cff) 引用本仓库。
