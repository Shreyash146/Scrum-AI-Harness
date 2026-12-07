"""Zero-dependency VishwaGuru QMS .docx generator for Stage 4 & Stage 4.5 Scrum artifacts."""

from __future__ import annotations

import re
import struct
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

DOC_TYPES: dict[str, dict[str, str]] = {
    "backlog": {
        "doc_id": "QMS-WP-SC-001-PB",
        "title": "PRODUCT BACKLOG SPECIFICATION",
        "subtitle": "Consolidated Epic, Feature & Execution Story Baseline",
        "purpose": "Establish a single, controlled Stage 4 Product Backlog baseline for Product, Engineering, QA, and Management verification and OpenProject synchronization.",
    },
    "sprint-plan": {
        "doc_id": "QMS-WP-SC-002-SP",
        "title": "SPRINT PLANNING PROPOSAL",
        "subtitle": "Stage 4.5 Candidate Sprint Backlog & Capacity Baseline",
        "purpose": "Provide a structured Sprint Planning proposal derived from verified Product Backlog items for Scrum Master, Team Lead, and team commitment review.",
    },
    "sprint-daily": {
        "doc_id": "QMS-WP-SC-003-DS",
        "title": "DAILY SPRINT PROGRESS REPORT",
        "subtitle": "Live Sprint Execution Status, Blockers & Carryover Risk",
        "purpose": "Track daily Sprint progress, active blockers, and carryover risks directly from OpenProject work packages.",
    },
    "sprint-closure": {
        "doc_id": "QMS-WP-SC-004-SC",
        "title": "SPRINT CLOSURE & RETROSPECTIVE REPORT",
        "subtitle": "Completed Deliverables, Carryover Items & QMS Evidence Summary",
        "purpose": "Consolidate completed vs. incomplete Sprint work packages and evidence references for Scrum Master and team closure review.",
    },
}

_CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-package.extended-properties+xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>"""

_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""

_DOC_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
  <Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/>
</Relationships>"""

_SETTINGS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:defaultTabStop w:val="720"/>
  <w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>
</w:settings>"""

_FONT_TABLE_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:fonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:font w:name="Calibri"><w:family w:val="swiss"/><w:pitch w:val="variable"/></w:font>
  <w:font w:name="Consolas"><w:family w:val="modern"/><w:pitch w:val="fixed"/></w:font>
</w:fonts>"""

_APP_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">
  <Application>VishwaGuru Agentic SDLC QMS Generator</Application>
</Properties>"""

_HEADER_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image1.png"/>
</Relationships>"""

_STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="21"/>
        <w:color w:val="1E293B"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr><w:spacing w:after="100" w:line="264" w:lineRule="auto"/></w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="280" w:after="120"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1B365D"/><w:sz w:val="32"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="220" w:after="90"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="2C5282"/><w:sz w:val="26"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="160" w:after="60"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1E40AF"/><w:sz w:val="23"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading4">
    <w:name w:val="heading 4"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="120" w:after="40"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="334155"/><w:sz w:val="21"/></w:rPr>
  </w:style>
</w:styles>"""

_INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


def _inline_runs(text: str, *, base_color: str = "1E293B", base_sz: int = 21, force_bold: bool = False) -> str:
    parts: list[str] = []
    for chunk in _INLINE_TOKEN_RE.split(text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            inner = escape(chunk[2:-2])
            parts.append(f'<w:r><w:rPr><w:b/><w:color w:val="{base_color}"/><w:sz w:val="{base_sz}"/></w:rPr><w:t xml:space="preserve">{inner}</w:t></w:r>')
        elif chunk.startswith("`") and chunk.endswith("`") and len(chunk) > 2:
            inner = escape(chunk[1:-1])
            parts.append(
                f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:color w:val="0F172A"/>'
                f'<w:sz w:val="{max(base_sz - 2, 16)}"/><w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/></w:rPr>'
                f'<w:t xml:space="preserve">{inner}</w:t></w:r>'
            )
        else:
            b_xml = "<w:b/>" if force_bold else ""
            parts.append(f'<w:r><w:rPr>{b_xml}<w:color w:val="{base_color}"/><w:sz w:val="{base_sz}"/></w:rPr><w:t xml:space="preserve">{escape(chunk)}</w:t></w:r>')
    return "".join(parts) or '<w:r><w:t xml:space="preserve"></w:t></w:r>'


def _p(text: str, *, style: str = "", align: str = "", before: int | None = None, after: int | None = None,
       color: str = "1E293B", sz: int = 21, bold: bool = False, left_indent: int = 0) -> str:
    ppr: list[str] = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    if before is not None or after is not None:
        sp = "".join([
            f' w:before="{before}"' if before is not None else "",
            f' w:after="{after}"' if after is not None else "",
        ])
        ppr.append(f"<w:spacing{sp}/>")
    if left_indent:
        ppr.append(f'<w:ind w:left="{left_indent}"/>')
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    if style.startswith("Heading"):
        return f"<w:p>{ppr_xml}<w:r><w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r></w:p>"
    return f"<w:p>{ppr_xml}{_inline_runs(text, base_color=color, base_sz=sz, force_bold=bold)}</w:p>"


_STATUS_BADGE_MAP: dict[str, tuple[str, str]] = {
    "closed": ("DCFCE7", "166534"),
    "pass": ("DCFCE7", "166534"),
    "passed": ("DCFCE7", "166534"),
    "sent": ("DCFCE7", "166534"),
    "completed": ("DCFCE7", "166534"),
    "in progress": ("DBEAFE", "1E40AF"),
    "testing": ("DBEAFE", "1E40AF"),
    "developed": ("DBEAFE", "1E40AF"),
    "active": ("DBEAFE", "1E40AF"),
    "ready": ("DBEAFE", "1E40AF"),
    "on hold": ("FEE2E2", "991B1B"),
    "blocked": ("FEE2E2", "991B1B"),
    "failed": ("FEE2E2", "991B1B"),
    "deny": ("FEE2E2", "991B1B"),
    "new": ("FEF3C7", "92400E"),
    "pending": ("FEF3C7", "92400E"),
    "draft": ("FEF3C7", "92400E"),
    "unsent_draft": ("FEF3C7", "92400E"),
}


def _status_cell_style(val: str) -> tuple[str, str] | None:
    key = val.strip().strip("`").strip().lower()
    return _STATUS_BADGE_MAP.get(key)


def _table(rows: list[list[str]], *, header_row: bool = True, col_widths: list[int] | None = None) -> str:
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    widths = col_widths if col_widths and len(col_widths) == ncols else [int(9360 / max(ncols, 1))] * ncols
    tbl_xml = [
        '<w:tbl><w:tblPr>'
        '<w:tblW w:w="9360" w:type="dxa"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:left w:w="110" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
        '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths) + '</w:tblGrid>'
    ]
    for r_idx, row in enumerate(rows):
        is_hdr = header_row and r_idx == 0
        tr_pr = "<w:trPr><w:tblHeader/></w:trPr>" if is_hdr else ""
        cells_xml: list[str] = []
        for c_idx in range(ncols):
            val = row[c_idx] if c_idx < len(row) else ""
            w = widths[c_idx]
            fill = "1B365D" if is_hdr else ("F8FAFC" if r_idx % 2 == 1 else "FFFFFF")
            txt_color = "FFFFFF" if is_hdr else "1E293B"
            cell_bold = is_hdr
            if not is_hdr:
                badge = _status_cell_style(val)
                if badge is not None:
                    fill, txt_color = badge
                    cell_bold = True
            p_xml = _p(val, before=0, after=0, color=txt_color, sz=19, bold=cell_bold)
            cells_xml.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>{p_xml}</w:tc>'
            )
        tbl_xml.append(f"<w:tr>{tr_pr}{''.join(cells_xml)}</w:tr>")
    tbl_xml.append("</w:tbl>")
    return "".join(tbl_xml)


def _is_table_sep(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and set(stripped.replace("|", "").replace("-", "").replace(":", "").strip()) == set()


def _parse_table_row(line: str) -> list[str]:
    parts = [c.strip() for c in line.strip().strip("|").split("|")]
    return parts


def _markdown_to_xml(md_text: str) -> str:
    lines = md_text.splitlines()
    blocks: list[str] = []
    i = 0
    in_code = False
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            blocks.append(_p(raw, before=0, after=20, sz=18, color="334155", left_indent=360))
            i += 1
            continue
        if not stripped:
            i += 1
            continue
        if stripped in ("---", "***", "___"):
            blocks.append('<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="CBD5E1"/></w:pBdr><w:spacing w:before="80" w:after="120"/></w:pPr></w:p>')
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            rows = [_parse_table_row(stripped)]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_parse_table_row(lines[i]))
                i += 1
            blocks.append(_table(rows, header_row=True))
            continue
        m = re.match(r"^(#{1,5})\s+(.*)$", stripped)
        if m:
            lvl = min(len(m.group(1)), 4)
            blocks.append(_p(m.group(2).strip(), style=f"Heading{lvl}"))
            i += 1
            continue
        if stripped.startswith("- [ ] "):
            blocks.append(_p("\u2610 " + stripped[6:], before=20, after=40, left_indent=360))
            i += 1
            continue
        if stripped.startswith("- [x] ") or stripped.startswith("- [X] "):
            blocks.append(_p("\u2611 " + stripped[6:], before=20, after=40, left_indent=360))
            i += 1
            continue
        if re.match(r"^[-*]\s+", stripped):
            blocks.append(_p("\u2022 " + re.sub(r"^[-*]\s+", "", stripped), before=20, after=40, left_indent=360))
            i += 1
            continue
        if re.match(r"^\d+\.\s+", stripped):
            blocks.append(_p(stripped, before=20, after=40, left_indent=360))
            i += 1
            continue
        if stripped.startswith("> "):
            quote_text = stripped[2:].strip()
            blocks.append(
                f'<w:p><w:pPr><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="1B365D"/></w:pBdr>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/>'
                f'<w:spacing w:before="60" w:after="100"/><w:ind w:left="240" w:right="160"/></w:pPr>'
                f'{_inline_runs(quote_text, base_color="1E293B", base_sz=20)}</w:p>'
            )
            i += 1
            continue
        blocks.append(_p(stripped))
        i += 1
    return "".join(blocks)


def _logo_drawing_xml(cx: int, cy: int, doc_pr_id: int = 1) -> str:
    return (
        '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{doc_pr_id}" name="VishwaGuru Logo"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{doc_pr_id}" name="logo.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
    )


def _header_xml(project: str, doc_id: str, logo_size: tuple[int, int] | None) -> str:
    logo_run = _logo_drawing_xml(logo_size[0], logo_size[1], doc_pr_id=1) if logo_size is not None else ""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
        '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="1B365D"/></w:pBdr></w:pPr>'
        f'{logo_run}<w:r><w:rPr><w:b/><w:color w:val="1B365D"/><w:sz w:val="18"/></w:rPr>'
        f'<w:t xml:space="preserve">   {escape(project.upper())}  |  {escape(doc_id)}</w:t></w:r></w:p></w:hdr>'
    )


def _footer_xml(version: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:jc w:val="center"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="64748B"/><w:sz w:val="17"/></w:rPr>'
        f'<w:t xml:space="preserve">CONFIDENTIAL  \u2022  VishwaGuru Infotech Pvt. Ltd.  \u2022  VERSION {escape(version)}  \u2022  Page </w:t></w:r>'
        '<w:r><w:fldSimple w:instr="PAGE"/></w:r>'
        '</w:p></w:ftr>'
    )


def convert_markdown_to_qms_docx(
    *,
    md_path: Path,
    docx_path: Path | None = None,
    doc_type: str = "backlog",
    project: str = "Agent Demo",
    version: str = "V1.0",
    status: str = "Draft",
    reviewed_by: str = "Pending",
    workspace_root: Path | None = None,
) -> Path:
    """Convert a Stage 4 / Stage 4.5 Markdown document into a VishwaGuru QMS .docx file."""
    meta = DOC_TYPES.get(doc_type, DOC_TYPES["backlog"])
    out_path = docx_path or md_path.with_suffix(".docx")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    today_str = datetime.now().strftime("%d %B %Y")

    logo_bytes: bytes | None = None
    logo_size: tuple[int, int] | None = None
    if workspace_root is not None:
        templates_dir = workspace_root / "scrum-harness" / "knowledge" / "templates"
        for name in ("Vishwaguru Infotech Logo.png", "vishwaguru-logo.png"):
            logo_candidate = templates_dir / name
            if logo_candidate.is_file():
                data = logo_candidate.read_bytes()
                if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 24:
                    _w, _h = struct.unpack(">II", data[16:24])
                    if _w > 0 and _h > 0:
                        logo_bytes = data
                        cy = 590000
                        cx = max(int(cy * (_w / _h)), 150000)
                        logo_size = (cx, cy)
                        break

    cover_xml = "".join([
        _p("VISHWAGURU INFOTECH PVT. LTD.", before=200, after=40, color="64748B", sz=20, bold=True),
        _p(project.upper(), before=0, after=60, color="1B365D", sz=40, bold=True),
        _p(meta["title"], before=0, after=40, color="2C5282", sz=32, bold=True),
        _p(meta["subtitle"], before=0, after=180, color="475569", sz=22),
        _p("DOCUMENT PURPOSE", before=80, after=40, color="1B365D", sz=20, bold=True),
        _p(meta["purpose"], before=0, after=220, color="334155", sz=20),
        _p("Document Control", style="Heading2"),
        _table(
            [
                ["Field", "Details"],
                ["Organization", "VishwaGuru Infotech Pvt. Ltd."],
                ["Product / Project", project],
                ["Document ID", meta["doc_id"]],
                ["Version", version],
                ["Status", status],
                ["Prepared / Updated", today_str],
                ["Author", "Scrum Agent (Agentic SDLC)"],
                ["Reviewed / Approved By", reviewed_by],
            ],
            header_row=True,
            col_widths=[2800, 6560],
        ),
        _p("Revision History", style="Heading2"),
        _table(
            [
                ["Version", "Date", "Author", "Summary of Changes", "Approved By"],
                [version, today_str, "Scrum Agent", f"{meta['title'].title()} generated for {project}", reviewed_by],
            ],
            header_row=True,
            col_widths=[1100, 1500, 1500, 3560, 1700],
        ),
        '<w:p><w:r><w:br w:type="page"/></w:r></w:p>',
    ])

    body_xml = _markdown_to_xml(md_path.read_text(encoding="utf-8"))
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<w:body>{cover_xml}{body_xml}"
        '<w:sectPr>'
        '<w:headerReference w:type="default" r:id="rId2"/>'
        '<w:footerReference w:type="default" r:id="rId3"/>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>'
        '</w:sectPr></w:body></w:document>'
    )

    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f'<dc:title>{escape(meta["title"])}</dc:title>'
        '<dc:creator>Scrum Agent (VishwaGuru Infotech Pvt. Ltd.)</dc:creator>'
        '</cp:coreProperties>'
    )

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", _RELS_XML)
        zf.writestr("docProps/core.xml", core_xml)
        zf.writestr("docProps/app.xml", _APP_XML)
        zf.writestr("word/_rels/document.xml.rels", _DOC_RELS_XML)
        zf.writestr("word/styles.xml", _STYLES_XML)
        zf.writestr("word/settings.xml", _SETTINGS_XML)
        zf.writestr("word/fontTable.xml", _FONT_TABLE_XML)
        zf.writestr("word/header1.xml", _header_xml(project, meta["doc_id"], logo_size))
        zf.writestr("word/footer1.xml", _footer_xml(version))
        if logo_bytes is not None:
            zf.writestr("word/_rels/header1.xml.rels", _HEADER_RELS_XML)
            zf.writestr("word/media/image1.png", logo_bytes)
        zf.writestr("word/document.xml", document_xml)
    return out_path

