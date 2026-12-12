"""Standard-library verification for the clinical-research-latex-templates repo.

Run with:

    python3 -m unittest discover -s tests -v

The suite is offline. When ``pdflatex`` is available, every template is copied
to a temporary directory and compiled with pdflatex + bibtex; the compiled PDF
is never written into the repository.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = sorted(path for path in (ROOT / "templates").iterdir() if path.is_dir())

EXPECTED_DIRS = [
    "01-rct-consort",
    "02-observational-strobe",
    "03-systematic-review-prisma",
    "04-diagnostic-stard",
    "05-prediction-model-tripod",
    "06-case-report-care",
    "07-study-protocol-spirit",
    "08-cover-letter-and-response-to-reviewers",
]

TEXT_SUFFIXES = {".tex", ".bib", ".md", ".cff", ".yml", ".yaml", ".txt"}

COMPLIANCE_RULES = [
    ("metric-value", re.compile(r"(?i)\bimpact\s+factor\b[^.\n]{0,20}?\d+(?:\.\d+)?")),
    ("metric-value-zh", re.compile(r"影响因子[^。\n]{0,20}?\d")),
    (
        "rank-tier",
        re.compile(
            r"(?i)\bJCR\b|\bjournal\s+citation\s+reports?\b|\bSCI\s*[一二三四]区"
            r"|中科院\s*(?:分区|[一二三四]区)|\bCAS\s*Q[1-4]"
        ),
    ),
    ("quartile", re.compile(r"(?i)\bQ[1-4]\s*(?:journal|分区)\b|\btop[- ]quartile\b|\bfirst[- ]quartile\b")),
    (
        "endorsement",
        re.compile(
            r"(?i)(?:zotero|endnote|mendeley)[^.\n]{0,25}(?:official|官方|endors|认证|背书|推荐)"
            r"|(?:官方|official)[^.\n]{0,25}(?:zotero|endnote|mendeley)"
        ),
    ),
    (
        "paywall",
        re.compile(r"(?i)(?:bypass|circumvent|破解|绕过)[^.\n]{0,40}(?:paywall|付费墙|subscription|订阅)"),
    ),
    ("shadow-library", re.compile(r"(?i)sci-?hub|\blibgen\b|z-librar")),
    (
        "medical-advice",
        re.compile(
            r"(?i)(?:provide|offer|give|generate)[^.\n]{0,25}(?:medical|clinical)\s+"
            r"(?:advice|diagnosis|treatment\s+recommendation)"
            r"|(?:给出|提供|生成)[^。\n]{0,20}(?:诊断建议|用药建议|处方建议|治疗方案建议)"
        ),
    ),
    (
        "patient-identifier",
        re.compile(r"(?i)\bMRN\b\s*[:：]|(?:患者姓名|身份证号|住院号|手机号)\s*[:：]|(?<!\d)\d{17}[\dXx](?!\d)"),
    ),
    (
        "remuneration",
        re.compile(
            r"(?i)(?:salary|wage|payroll|overtime|加班费|工资|薪资|时薪|夜班费|津贴)"
            r"[^.\n]{0,25}[¥$€￥]\s*\d"
            r"|(?:salary|wage|payroll|加班费|工资|薪资|时薪)[^.\n]{0,15}(?:per\s+hour|每小时|/h\b|/小时)"
        ),
    ),
    ("placeholder", re.compile(r"(?i)\bTODO\b|\bFIXME\b|lorem\s+ipsum")),
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def strip_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        escaped = False
        kept = []
        for char in line:
            if char == "\\":
                escaped = not escaped
                kept.append(char)
                continue
            if char == "%" and not escaped:
                break
            escaped = False
            kept.append(char)
        lines.append("".join(kept))
    return "\n".join(lines)


def scan_text(text: str, label: str) -> list[tuple[str, str, int]]:
    findings = []
    for rule, regex in COMPLIANCE_RULES:
        for match in regex.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append((rule, label, line))
    return findings


def iter_scanned_files():
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("tests/"):
            continue
        yield path


def main_tex(name: str) -> Path:
    return ROOT / "templates" / name / "main.tex"


class TestRepositoryLayout(unittest.TestCase):
    def test_readme_exists(self):
        self.assertTrue((ROOT / "README.md").is_file())

    def test_readme_is_bilingual(self):
        text = read(ROOT / "README.md")
        self.assertIn("What this is", text)
        self.assertRegex(text, r"[\u4e00-\u9fff]")
        self.assertIn("clinical research", text.lower())

    def test_readme_lists_every_template(self):
        text = read(ROOT / "README.md")
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                self.assertIn(name, text)

    def test_readme_links_the_ecosystem(self):
        text = read(ROOT / "README.md")
        for repo in (
            "jikeyan-research-mcp",
            "clinical-study-protocol-generator-cli",
            "medical-systematic-review-prisma-cli",
            "clinical-biostatistics-r-templates",
        ):
            with self.subTest(repo=repo):
                self.assertIn(f"https://github.com/871922384/{repo}", text)
        self.assertIn("https://global.jikeyan.cn/en/", text)

    def test_license_is_mit(self):
        text = read(ROOT / "LICENSE")
        self.assertIn("MIT License", text)
        self.assertIn("Permission is hereby granted", text)

    def test_citation_cff_exists(self):
        text = read(ROOT / "CITATION.cff")
        self.assertIn("cff-version:", text)
        self.assertIn("clinical-research-latex-templates", text)

    def test_gitignore_ignores_build_artefacts(self):
        text = read(ROOT / ".gitignore")
        for pattern in ("*.aux", "*.log", "*.pdf", "__pycache__/"):
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, text)

    def test_ci_workflow_exists_and_runs_tests(self):
        text = read(ROOT / ".github" / "workflows" / "ci.yml")
        self.assertIn("unittest discover", text)
        self.assertIn("texlive", text)
        self.assertIn("pdflatex", text.lower())

    def test_top_level_makefile_exists(self):
        text = read(ROOT / "Makefile")
        self.assertIn("templates", text)
        self.assertIn("unittest discover", text)


class TestTemplateFiles(unittest.TestCase):
    def test_eight_template_directories(self):
        self.assertEqual([path.name for path in TEMPLATES], EXPECTED_DIRS)

    def test_each_template_has_main_tex(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                path = main_tex(name)
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertGreater(path.stat().st_size, 2000)

    def test_each_template_has_references_bib(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                path = ROOT / "templates" / name / "references.bib"
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertGreater(path.stat().st_size, 1000)

    def test_each_template_has_makefile(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                path = ROOT / "templates" / name / "Makefile"
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertIn("pdflatex", read(path))

    def test_each_main_tex_has_documentclass(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                self.assertIn("\\documentclass", read(main_tex(name)))

    def test_each_main_tex_has_begin_and_end_document(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(main_tex(name))
                self.assertIn("\\begin{document}", text)
                self.assertIn("\\end{document}", text)

    def test_each_main_tex_has_a_title(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                self.assertIn("\\title{", read(main_tex(name)))

    def test_each_main_tex_has_a_bibliography(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(main_tex(name))
                self.assertIn("\\bibliography{references}", text)
                self.assertIn("\\bibliographystyle{plainnat}", text)

    def test_each_main_tex_has_at_least_one_citation(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                self.assertRegex(read(main_tex(name)), r"\\cite[pt]?\{")

    def test_templates_one_to_seven_have_an_abstract(self):
        for name in EXPECTED_DIRS[:7]:
            with self.subTest(template=name):
                text = read(main_tex(name))
                self.assertIn("\\begin{abstract}", text)
                self.assertIn("\\end{abstract}", text)

    def test_braces_are_balanced(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = strip_comments(read(main_tex(name)))
                text = text.replace("\\{", "").replace("\\}", "")
                self.assertEqual(text.count("{"), text.count("}"), f"unbalanced braces in {name}")

    def test_environments_are_balanced(self):
        begin = re.compile(r"\\begin\{([^}]+)\}")
        end = re.compile(r"\\end\{([^}]+)\}")
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = strip_comments(read(main_tex(name)))
                events = [(m.start(), "begin", m.group(1)) for m in begin.finditer(text)]
                events += [(m.start(), "end", m.group(1)) for m in end.finditer(text)]
                events.sort()
                stack = []
                for _, kind, env in events:
                    if kind == "begin":
                        stack.append(env)
                    else:
                        self.assertTrue(stack, f"unmatched \\end{{{env}}} in {name}")
                        opened = stack.pop()
                        self.assertEqual(opened, env, f"mismatched {opened} / {env} in {name}")
                self.assertEqual(stack, [], f"unclosed environments in {name}: {stack}")

    def test_no_unicode_in_tex(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(main_tex(name))
                bad = [(i, ch) for i, ch in enumerate(text) if ord(ch) > 127]
                self.assertEqual(bad, [], f"non-ASCII characters in {name}: {bad[:5]}")

    def test_every_template_marks_synthetic_content(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                self.assertIn("synthetic", read(main_tex(name)).lower())

    def test_consort_template_structure(self):
        text = read(main_tex("01-rct-consort"))
        for token in ("CONSORT", "Randomisation", "Sample size", "baseline", "Harms"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_strobe_template_structure(self):
        text = read(main_tex("02-observational-strobe"))
        for token in ("STROBE", "confounder", "Bias", "Sensitivity analysis"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_prisma_template_structure(self):
        text = read(main_tex("03-systematic-review-prisma"))
        for token in ("PRISMA 2020", "Identification", "Screening", "Included", "RoB 2"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_stard_template_structure(self):
        text = read(main_tex("04-diagnostic-stard"))
        for token in ("STARD 2015", "2x2", "Sensitivity", "ROC", "Decision-curve"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_tripod_template_structure(self):
        text = read(main_tex("05-prediction-model-tripod"))
        for token in ("TRIPOD", "discrimination", "Calibration", "Decision-curve"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_care_template_structure(self):
        text = read(main_tex("06-case-report-care"))
        for token in ("CARE", "Timeline", "Informed consent", "Follow-up"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_spirit_template_structure(self):
        text = read(main_tex("07-study-protocol-spirit"))
        for token in ("SPIRIT", "Sample size", "Milestones", "schedule of assessments"):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_cover_letter_template_structure(self):
        text = read(main_tex("08-cover-letter-and-response-to-reviewers"))
        for token in ("Cover letter", "Point-by-point response", "longtable", "Revision summary"):
            with self.subTest(token=token):
                self.assertIn(token, text)


class TestBibliography(unittest.TestCase):
    def test_bib_entries_parse(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(ROOT / "templates" / name / "references.bib")
                entries = re.findall(r"@\w+\{([^,]+),", text)
                self.assertGreaterEqual(len(entries), 9)
                self.assertEqual(len(entries), len(set(entries)), f"duplicate keys in {name}")

    def test_every_bib_entry_has_required_fields(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(ROOT / "templates" / name / "references.bib")
                for block in re.split(r"\n@", text):
                    if not block.strip().startswith("article"):
                        continue
                    for field in ("author", "title", "journal", "year", "note"):
                        with self.subTest(template=name, field=field):
                            self.assertIn(field, block)

    def test_citation_keys_resolve(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                tex = read(main_tex(name))
                bib = read(ROOT / "templates" / name / "references.bib")
                cited = set()
                for group in re.findall(r"\\cite[pt]?\{([^}]+)\}", tex):
                    cited.update(key.strip() for key in group.split(","))
                available = set(re.findall(r"@\w+\{([^,]+),", bib))
                self.assertTrue(cited, f"no citations in {name}")
                self.assertEqual(cited - available, set(), f"missing keys in {name}")

    def test_bibliography_is_marked_synthetic(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                text = read(ROOT / "templates" / name / "references.bib")
                self.assertIn("Synthetic", text)
                self.assertIn("fictional", text.lower())

    def test_bibliography_documents_lawful_oa_source(self):
        text = read(ROOT / "templates" / "01-rct-consort" / "references.bib")
        self.assertIn("global.jikeyan.cn/api/v1/oa-papers", text)


class TestCompliance(unittest.TestCase):
    def test_repository_scan_is_clean(self):
        findings = []
        for path in iter_scanned_files():
            try:
                text = read(path)
            except UnicodeDecodeError:
                continue
            findings.extend(scan_text(text, path.relative_to(ROOT).as_posix()))
        self.assertEqual(findings, [], f"compliance findings: {findings[:10]}")

    def test_scanner_catches_metric_claim(self):
        findings = scan_text("This journal has an impact factor of 12.4.", "x.md")
        self.assertTrue(any(item[0] == "metric-value" for item in findings))

    def test_scanner_catches_patient_identifier(self):
        findings = scan_text("住院号：A12345", "x.md")
        self.assertTrue(any(item[0] == "patient-identifier" for item in findings))

    def test_scanner_catches_paywall_bypass(self):
        findings = scan_text("A tool to bypass the paywall.", "x.md")
        self.assertTrue(any(item[0] == "paywall" for item in findings))

    def test_scanner_allows_negative_statement(self):
        findings = scan_text("No impact factor values are published here.", "x.md")
        self.assertEqual(findings, [])


@unittest.skipUnless(shutil.which("pdflatex"), "pdflatex is not installed")
class TestCompilation(unittest.TestCase):
    def test_pdflatex_is_available(self):
        self.assertIsNotNone(shutil.which("pdflatex"))

    def test_every_template_compiles_to_pdf(self):
        for name in EXPECTED_DIRS:
            with self.subTest(template=name):
                source = ROOT / "templates" / name
                with tempfile.TemporaryDirectory() as tmp:
                    target = Path(tmp)
                    for filename in ("main.tex", "references.bib"):
                        shutil.copy2(source / filename, target / filename)
                    for command in (
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                        ["bibtex", "main"],
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                    ):
                        result = subprocess.run(
                            command,
                            cwd=target,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            timeout=180,
                        )
                        self.assertEqual(
                            result.returncode,
                            0,
                            f"{name}: {' '.join(command)} failed\n{result.stdout.decode('utf-8', 'replace')[-2000:]}",
                        )
                    pdf = target / "main.pdf"
                    self.assertTrue(pdf.is_file(), f"{name}: no PDF produced")
                    self.assertGreater(pdf.stat().st_size, 1000, f"{name}: PDF looks empty")
                    log = (target / "main.log").read_text(encoding="utf-8", errors="replace")
                    self.assertNotRegex(log, r"(?m)^! ", f"{name}: LaTeX error in log")


if __name__ == "__main__":
    unittest.main(verbosity=2)
