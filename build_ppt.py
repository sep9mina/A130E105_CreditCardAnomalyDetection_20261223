# -*- coding: utf-8 -*-
"""Generate D:\\A130E105_AGY\\executionA.pptx (4:3, 14 slides) using pure Python stdlib OOXML."""

import os
import zipfile
from xml.sax.saxutils import escape

EMU_PER_INCH = 914400
SLIDE_W = 10 * EMU_PER_INCH       # 9144000 (4:3)
SLIDE_H = int(7.5 * EMU_PER_INCH) # 6858000 (4:3)

def emu(inches):
    return int(round(inches * EMU_PER_INCH))

def hex_color(h):
    return h.lstrip("#").upper()

# Color Palette
C_NAVY     = "0F172A"
C_SLATE800 = "1E293B"
C_SLATE700 = "334155"
C_BLUE     = "2563EB"
C_BLUE_LT  = "DBEAFE"
C_SKY      = "38BDF8"
C_GREEN    = "059669"
C_GREEN_LT = "D1FAE5"
C_AMBER    = "D97706"
C_AMBER_LT = "FEF3C7"
C_ROSE     = "E11D48"
C_ROSE_LT  = "FFE4E6"
C_BG       = "F8FAFC"
C_WHITE    = "FFFFFF"
C_BORDER   = "CBD5E1"
C_BORDER_LT= "E2E8F0"
C_TEXT     = "0F172A"
C_TEXT2    = "475569"
C_MUTED    = "64748B"
C_CODE_TXT = "E2E8F0"
C_CODE_CMT = "94A3B8"
C_ROW_ALT  = "F1F5F9"

FONT_EA    = "Microsoft JhengHei"
FONT_LATIN = "Segoe UI"
FONT_MONO  = "Consolas"


class SlideBuilder:
    def __init__(self, slide_num, bg_color=C_BG):
        self.slide_num = slide_num
        self.bg_color = hex_color(bg_color)
        self.shapes = []
        self.next_id = 2  # 1 is reserved for group shape

    def _new_id(self):
        i = self.next_id
        self.next_id += 1
        return i

    def _run_xml(self, text, size_pt=12, color=C_TEXT, bold=False, italic=False,
                 mono=False, font_latin=None, font_ea=None):
        sz = int(round(size_pt * 100))
        b = ' b="1"' if bold else ''
        it = ' i="1"' if italic else ''
        fl = font_latin or (FONT_MONO if mono else FONT_LATIN)
        fe = font_ea or FONT_EA
        t = escape(text)
        return (
            f'<a:r>'
            f'<a:rPr lang="zh-TW" sz="{sz}"{b}{it} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{hex_color(color)}"/></a:solidFill>'
            f'<a:latin typeface="{fl}"/>'
            f'<a:ea typeface="{fe}"/>'
            f'<a:cs typeface="{fl}"/>'
            f'</a:rPr>'
            f'<a:t>{t}</a:t>'
            f'</a:r>'
        )

    def _para_xml(self, runs, align="l", space_after_pt=0, space_before_pt=0, line_spc_pct=115):
        """runs: list of (text, kwargs_dict) or plain str."""
        algn_map = {"l": "l", "c": "ctr", "r": "r", "j": "just"}
        algn = algn_map.get(align, "l")
        pPr_children = []
        if line_spc_pct is not None:
            pPr_children.append(f'<a:lnSpc><a:spcPct val="{int(line_spc_pct * 1000)}"/></a:lnSpc>')
        if space_before_pt:
            pPr_children.append(f'<a:spcBef><a:spcPts val="{int(space_before_pt * 100)}"/></a:spcBef>')
        if space_after_pt:
            pPr_children.append(f'<a:spcAft><a:spcPts val="{int(space_after_pt * 100)}"/></a:spcAft>')
        pPr = f'<a:pPr algn="{algn}">{"".join(pPr_children)}</a:pPr>'

        inner = []
        for r in runs:
            if isinstance(r, tuple):
                inner.append(self._run_xml(r[0], **r[1]))
            else:
                inner.append(self._run_xml(r))
        if not inner:
            inner.append('<a:endParaRPr lang="zh-TW" sz="1000"/>')
        return f'<a:p>{pPr}{"".join(inner)}</a:p>'

    def add_rect(self, x, y, w, h, fill=None, line=None, line_pt=1.0,
                 rounded=False, radius=0.06, shadow=False):
        sid = self._new_id()
        geom = 'roundRect' if rounded else 'rect'
        avLst = f'<a:avLst><a:gd name="adj" fmla="val {int(radius * 100000)}"/></a:avLst>' if rounded else '<a:avLst/>'
        fill_xml = f'<a:solidFill><a:srgbClr val="{hex_color(fill)}"/></a:solidFill>' if fill else '<a:noFill/>'
        if line:
            ln_w = int(round(line_pt * 12700))
            line_xml = f'<a:ln w="{ln_w}"><a:solidFill><a:srgbClr val="{hex_color(line)}"/></a:solidFill></a:ln>'
        else:
            line_xml = '<a:ln><a:noFill/></a:ln>'
        eff_xml = ''
        if shadow:
            eff_xml = (
                '<a:effectLst>'
                '<a:outerShdw blurRad="63500" dist="25400" dir="5400000" algn="tl" rotWithShape="0">'
                '<a:srgbClr val="0F172A"><a:alpha val="12000"/></a:srgbClr>'
                '</a:outerShdw>'
                '</a:effectLst>'
            )
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr>'
            f'<p:cNvPr id="{sid}" name="Shape {sid}"/>'
            f'<p:cNvSpPr/>'
            f'<p:nvPr/>'
            f'</p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}">{avLst}</a:prstGeom>'
            f'{fill_xml}{line_xml}{eff_xml}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-TW"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_textbox(self, x, y, w, h, paras, valign="t",
                    margin=(0.04, 0.03, 0.04, 0.03), wrap=True):
        """paras: list of paragraph XML strings (from _para_xml)."""
        sid = self._new_id()
        anc = {"t": "t", "m": "ctr", "b": "b"}.get(valign, "t")
        l_ins, t_ins, r_ins, b_ins = [emu(v) for v in margin]
        wmode = 'square' if wrap else 'none'
        body = "".join(paras)
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr>'
            f'<p:cNvPr id="{sid}" name="TextBox {sid}"/>'
            f'<p:cNvSpPr txBox="1"/>'
            f'<p:nvPr/>'
            f'</p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f'<a:noFill/><a:ln><a:noFill/></a:ln>'
            f'</p:spPr>'
            f'<p:txBody>'
            f'<a:bodyPr wrap="{wmode}" lIns="{l_ins}" tIns="{t_ins}" rIns="{r_ins}" bIns="{b_ins}" anchor="{anc}">'
            f'<a:noAutofit/>'
            f'</a:bodyPr>'
            f'<a:lstStyle/>'
            f'{body}'
            f'</p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_text(self, x, y, w, h, text, size_pt=12, color=C_TEXT, bold=False,
                 italic=False, align="l", valign="t", mono=False,
                 margin=(0.04, 0.02, 0.04, 0.02), line_spc_pct=118):
        lines = text.split("\n")
        paras = [
            self._para_xml(
                [(line, dict(size_pt=size_pt, color=color, bold=bold, italic=italic, mono=mono))],
                align=align, line_spc_pct=line_spc_pct
            ) for line in lines
        ]
        self.add_textbox(x, y, w, h, paras, valign=valign, margin=margin)

    def add_badge(self, x, y, w, h, text, bg=C_BLUE, fg=C_WHITE, size_pt=9, bold=True, radius=0.45):
        self.add_rect(x, y, w, h, fill=bg, rounded=True, radius=radius)
        self.add_text(x, y, w, h, text, size_pt=size_pt, color=fg, bold=bold,
                      align="c", valign="m", margin=(0.02, 0.0, 0.02, 0.0))

    def add_code_box(self, x, y, w, h, title, code_text, font_pt=8.2,
                     header_bg=C_NAVY, body_bg=C_SLATE800, line_spc_pct=108):
        # Outer dark rounded container
        self.add_rect(x, y, w, h, fill=body_bg, line=C_SLATE700, line_pt=0.75,
                      rounded=True, radius=0.025, shadow=True)
        # Header bar
        hh = 0.28
        self.add_rect(x, y, w, hh, fill=header_bg, rounded=False)
        # Traffic dots
        for i, dc in enumerate(["EF4444", "F59E0B", "10B981"]):
            self.add_rect(x + 0.12 + i * 0.16, y + 0.095, 0.09, 0.09, fill=dc, rounded=True, radius=0.5)
        self.add_text(x + 0.66, y + 0.02, w - 0.78, hh - 0.04, title,
                      size_pt=8.5, color="CBD5E1", bold=True, mono=True, valign="m",
                      margin=(0.02, 0, 0.02, 0))
        # Code lines
        lines = code_text.rstrip("\n").split("\n")
        paras = []
        for ln in lines:
            stripped = ln.lstrip()
            if stripped.startswith("#"):
                col = C_CODE_CMT
            elif stripped.startswith("Write-Output") or stripped.startswith("==="):
                col = "7DD3FC"
            else:
                col = C_CODE_TXT
            paras.append(self._para_xml(
                [(ln if ln else " ", dict(size_pt=font_pt, color=col, mono=True))],
                align="l", line_spc_pct=line_spc_pct
            ))
        self.add_textbox(x + 0.06, y + hh + 0.04, w - 0.12, h - hh - 0.08, paras,
                         valign="t", margin=(0.08, 0.04, 0.08, 0.04))

    def add_table(self, x, y, w, h, col_widths, headers, rows,
                  font_pt=9.5, header_pt=9.5, mono_cols=None,
                  align_cols=None, row_heights=None, header_bg=C_NAVY):
        """Add native OOXML PowerPoint table."""
        sid = self._new_id()
        mono_cols = set(mono_cols or [])
        align_cols = align_cols or {}
        total_cw = sum(col_widths)
        grid_cols = "".join(
            f'<a:gridCol w="{emu(cw / total_cw * w)}"/>' for cw in col_widths
        )
        n_rows = len(rows) + 1
        if row_heights is None:
            rh_list = [h / n_rows] * n_rows
        else:
            rh_list = row_heights

        def border_xml(color=C_BORDER_LT, w_pt=0.6):
            lw = int(round(w_pt * 12700))
            return (
                f'<a:lnL w="0"><a:noFill/></a:lnL>'
                f'<a:lnR w="0"><a:noFill/></a:lnR>'
                f'<a:lnT w="{lw}"><a:solidFill><a:srgbClr val="{hex_color(color)}"/></a:solidFill></a:lnT>'
                f'<a:lnB w="{lw}"><a:solidFill><a:srgbClr val="{hex_color(color)}"/></a:solidFill></a:lnB>'
            )

        def cell_xml(text, bg, fg, sz_pt, bold=False, mono=False, align="l", bcol=C_BORDER_LT):
            algn = {"l": "l", "c": "ctr", "r": "r"}.get(align, "l")
            r = self._run_xml(text, size_pt=sz_pt, color=fg, bold=bold, mono=mono)
            return (
                f'<a:tc>'
                f'<a:txBody><a:bodyPr/><a:lstStyle/>'
                f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="110000"/></a:lnSpc></a:pPr>{r}</a:p>'
                f'</a:txBody>'
                f'<a:tcPr marL="{emu(0.08)}" marR="{emu(0.08)}" marT="{emu(0.04)}" marB="{emu(0.04)}" anchor="ctr">'
                f'{border_xml(bcol, 0.55)}'
                f'<a:solidFill><a:srgbClr val="{hex_color(bg)}"/></a:solidFill>'
                f'</a:tcPr>'
                f'</a:tc>'
            )

        tr_list = []
        # Header row
        h_cells = "".join(
            cell_xml(hd, header_bg, C_WHITE, header_pt, bold=True,
                     align=align_cols.get(ci, "l"), bcol=header_bg)
            for ci, hd in enumerate(headers)
        )
        tr_list.append(f'<a:tr h="{emu(rh_list[0])}">{h_cells}</a:tr>')

        # Data rows
        for ri, row in enumerate(rows):
            bg = C_WHITE if ri % 2 == 0 else C_ROW_ALT
            cells = []
            for ci, val in enumerate(row):
                # Allow tuple (text, color, bold, optional_bg)
                if isinstance(val, tuple):
                    txt = val[0]
                    fg = val[1]
                    bld = val[2] if len(val) > 2 else False
                    cbg = val[3] if len(val) > 3 and val[3] else bg
                else:
                    txt, fg, bld, cbg = str(val), C_TEXT, False, bg
                cells.append(cell_xml(
                    txt, cbg, fg, font_pt, bold=bld,
                    mono=(ci in mono_cols), align=align_cols.get(ci, "l")
                ))
            tr_list.append(f'<a:tr h="{emu(rh_list[ri + 1])}">{"".join(cells)}</a:tr>')

        xml = (
            f'<p:graphicFrame>'
            f'<p:nvGraphicFramePr>'
            f'<p:cNvPr id="{sid}" name="Table {sid}"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr>'
            f'<p:nvPr/>'
            f'</p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl>'
            f'<a:tblPr firstRow="1" bandRow="1"><a:tableStyleId>{{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}}</a:tableStyleId></a:tblPr>'
            f'<a:tblGrid>{grid_cols}</a:tblGrid>'
            f'{"".join(tr_list)}'
            f'</a:tbl>'
            f'</a:graphicData></a:graphic>'
            f'</p:graphicFrame>'
        )
        self.shapes.append(xml)

    def add_header_footer(self, tag, title, total_slides, subtitle=None):
        # Top subtle accent bar
        self.add_rect(0, 0, 10.0, 0.08, fill=C_BLUE)
        self.add_rect(0, 0, 2.2, 0.08, fill=C_AMBER)
        # Badge / tag
        self.add_badge(0.45, 0.24, 1.45, 0.27, tag, bg=C_BLUE_LT, fg=C_BLUE, size_pt=8.5, radius=0.45)
        # Title
        self.add_text(0.45, 0.54, 9.1, 0.45, title, size_pt=20.5, color=C_NAVY, bold=True,
                      margin=(0.0, 0.0, 0.0, 0.0))
        if subtitle:
            self.add_text(0.45, 0.96, 9.1, 0.26, subtitle, size_pt=10, color=C_MUTED,
                          margin=(0.0, 0.0, 0.0, 0.0))
            line_y = 1.24
        else:
            line_y = 1.04
        # Thin divider
        self.add_rect(0.45, line_y, 9.1, 0.018, fill=C_BORDER)
        # Footer divider + text
        self.add_rect(0.45, 7.06, 9.1, 0.012, fill=C_BORDER_LT)
        self.add_text(0.45, 7.12, 7.0, 0.26,
                      "本機 Python 環境盤點｜完整原始輸出詳見 executionA.md",
                      size_pt=8, color=C_MUTED, valign="m", margin=(0, 0, 0, 0))
        self.add_text(8.45, 7.12, 1.1, 0.26,
                      f"{self.slide_num} / {total_slides}",
                      size_pt=8.5, color=C_TEXT2, bold=True, align="r", valign="m", margin=(0, 0, 0, 0))

    def to_xml(self):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld>'
            f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg_color}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
            '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{"".join(self.shapes)}'
            '</p:spTree>'
            '</p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
            '</p:sld>'
        )


def build_slides():
    TOTAL = 14
    slides = []

    # ── SLIDE 1: 封面 ────────────────────────────────────────────────────────
    s = SlideBuilder(1, bg_color=C_NAVY)
    # Decorative geometric stripes
    s.add_rect(0, 0, 0.22, 7.5, fill=C_BLUE)
    s.add_rect(0, 5.2, 0.22, 2.3, fill=C_AMBER)
    s.add_rect(7.85, 0, 2.15, 7.5, fill="1E293B")
    s.add_rect(7.85, 0, 0.04, 7.5, fill=C_SKY)
    # Right decorative minimal info panel
    s.add_badge(8.18, 1.35, 1.48, 0.3, "ENVIRONMENT", bg=C_BLUE, fg=C_WHITE, size_pt=8)
    s.add_text(8.18, 1.82, 1.5, 0.4, "Python 3.10.6", size_pt=14, color=C_SKY, bold=True, mono=True, margin=(0,0,0,0))
    s.add_text(8.18, 2.22, 1.5, 0.3, "64-bit AMD64", size_pt=9.5, color="CBD5E1", margin=(0,0,0,0))
    s.add_rect(8.18, 2.75, 1.42, 0.015, fill="334155")
    s.add_text(8.18, 2.95, 1.5, 0.25, "EXECUTED BY", size_pt=8, color=C_CODE_CMT, bold=True, margin=(0,0,0,0))
    s.add_text(8.18, 3.22, 1.5, 0.35, "PowerShell 5.1", size_pt=11, color=C_WHITE, mono=True, margin=(0,0,0,0))
    s.add_rect(8.18, 3.78, 1.42, 0.015, fill="334155")
    s.add_text(8.18, 3.98, 1.5, 0.25, "EXIT STATUS", size_pt=8, color=C_CODE_CMT, bold=True, margin=(0,0,0,0))
    s.add_text(8.18, 4.25, 1.5, 0.35, "3 / 3 Passed", size_pt=11, color="34D399", bold=True, margin=(0,0,0,0))
    s.add_rect(8.18, 4.82, 1.42, 0.015, fill="334155")
    s.add_text(8.18, 5.02, 1.5, 0.25, "ASPECT RATIO", size_pt=8, color=C_CODE_CMT, bold=True, margin=(0,0,0,0))
    s.add_text(8.18, 5.29, 1.5, 0.35, "4 : 3  (14 頁)", size_pt=11, color="FBBF24", bold=True, margin=(0,0,0,0))

    # Main title block
    s.add_badge(0.75, 1.75, 2.25, 0.32, "EXECUTION SUMMARY", bg="1E3A8A", fg=C_SKY, size_pt=9, radius=0.4)
    s.add_text(0.75, 2.35, 6.7, 1.05, "本機 Python 環境盤點", size_pt=36, color=C_WHITE, bold=True, margin=(0,0,0,0))
    s.add_text(0.75, 3.35, 6.6, 0.65, "執行過程、完整指令與關鍵結果摘要", size_pt=19, color="CBD5E1", margin=(0,0,0,0))
    s.add_rect(0.75, 4.22, 1.8, 0.06, fill=C_AMBER)
    s.add_text(0.75, 4.65, 6.6, 0.9,
               "記錄日期：2026-12-23\n工作目錄：D:\\A130E105_AGY\n對照文件：executionA.md ｜ MyPythonPackages.md",
               size_pt=11.5, color="94A3B8", line_spc_pct=145, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 2: 執行總覽與核心結論 ──────────────────────────────────────────
    s = SlideBuilder(2)
    s.add_header_footer("OVERVIEW", "執行總覽與核心結論", TOTAL,
                        "透過 3 組 PowerShell 指令完整盤點系統 Python 環境與套件狀態")

    # 4 KPI Cards
    kpis = [
        ("3.10.6", "Python 唯一版本", "64-bit AMD64 (MSC v.1932)", C_BLUE),
        ("2 個套件", "已安裝套件數", "pip 22.2.1 / setuptools 63.2.0", C_AMBER),
        ("0 個", "額外環境 / Conda", "無 Anaconda、venv 或其他版本", C_ROSE),
        ("Exit 0", "3 組指令全數成功", "已輸出 Markdown 與本簡報", C_GREEN),
    ]
    cw, gap = 2.12, 0.206
    for i, (num, lbl, sub, col) in enumerate(kpis):
        kx = 0.45 + i * (cw + gap)
        s.add_rect(kx, 1.50, cw, 1.55, fill=C_WHITE, line=C_BORDER_LT, rounded=True, radius=0.05, shadow=True)
        s.add_rect(kx, 1.50, cw, 0.08, fill=col)
        s.add_text(kx + 0.14, 1.72, cw - 0.28, 0.52, num, size_pt=23, color=col, bold=True, align="l", margin=(0,0,0,0))
        s.add_text(kx + 0.14, 2.28, cw - 0.28, 0.30, lbl, size_pt=11, color=C_NAVY, bold=True, margin=(0,0,0,0))
        s.add_text(kx + 0.14, 2.58, cw - 0.28, 0.38, sub, size_pt=8.5, color=C_MUTED, margin=(0,0,0,0))

    # 4-Step Workflow diagram
    s.add_text(0.45, 3.35, 9.1, 0.32, "執行流程（4 步驟）", size_pt=13, color=C_NAVY, bold=True, margin=(0,0,0,0))
    steps = [
        ("STEP 1", "環境與套件盤點", "查詢 py -0p、PATH、\nsys/site 資訊、pip list\n與 Scripts 執行檔", C_BLUE),
        ("STEP 2", "跨路徑與 Conda 排查", "掃描 24 組常見路徑、\nRoaming、C:/D: 槽、\nProgramData 與使用者目錄", C_SKY),
        ("STEP 3", "目錄與登錄檔複核", "補齊 site-packages 名稱\n並查詢 Windows 解除\n安裝登錄檔清單", C_AMBER),
        ("STEP 4", "報告與文件整理", "建立 MyPythonPackages.md\n與完整記錄 executionA.md\n並產出 4:3 簡報", C_GREEN),
    ]
    sw = 2.08
    sgap = 0.26
    for i, (st, ttl, desc, col) in enumerate(steps):
        sx = 0.45 + i * (sw + sgap)
        s.add_rect(sx, 3.76, sw, 1.90, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.05, shadow=True)
        s.add_badge(sx + 0.14, 3.92, 0.85, 0.25, st, bg=col, fg=C_WHITE, size_pt=8)
        s.add_text(sx + 0.14, 4.26, sw - 0.28, 0.34, ttl, size_pt=11, color=C_NAVY, bold=True, margin=(0,0,0,0))
        s.add_text(sx + 0.14, 4.66, sw - 0.28, 0.88, desc, size_pt=9, color=C_TEXT2, line_spc_pct=130, margin=(0,0,0,0))
        if i < 3:
            s.add_text(sx + sw + 0.02, 4.50, 0.22, 0.36, "▶", size_pt=12, color=C_MUTED, align="c", valign="m", margin=(0,0,0,0))

    # Bottom conclusion bar
    s.add_rect(0.45, 5.95, 9.1, 0.82, fill=C_BLUE_LT, line="93C5FD", rounded=True, radius=0.04)
    s.add_rect(0.45, 5.95, 0.09, 0.82, fill=C_BLUE)
    s.add_text(0.68, 6.08, 8.7, 0.56,
               "核心結論：目前環境為乾淨的官方 Python 3.10.6 初始安裝，尚未安裝任何第三方資料科學或網頁套件；工作區 D:\\A130E105_AGY 內目前僅有資料檔 creditcard.csv。",
               size_pt=10.5, color=C_NAVY, bold=False, valign="m", line_spc_pct=132, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 3: STEP 1 指令重點 ─────────────────────────────────────────────
    s = SlideBuilder(3)
    s.add_header_footer("STEP 1 / 4", "步驟 1：環境與套件盤點（指令重點）", TOTAL,
                        "涵蓋啟動器、PATH 指令、工作區檔案、sys/site 路徑與 pip 套件清單（完整指令見附錄 A）")

    # Top 4 mini cards summarizing what Step 1 checks
    chk = [
        ("1. 啟動器檢查", "py -0p 列出已註冊版本", C_BLUE),
        ("2. PATH 指令掃描", "python*, pip*, conda*, uv*", C_SKY),
        ("3. 工作區內容", "列出 D:\\A130E105_AGY 檔案", C_AMBER),
        ("4. 套件與 Scripts", "pip list 與 Scripts/*.exe", C_GREEN),
    ]
    for i, (t, d, c) in enumerate(chk):
        cx = 0.45 + i * 2.31
        s.add_rect(cx, 1.46, 2.17, 0.82, fill=C_WHITE, line=C_BORDER_LT, rounded=True, radius=0.05)
        s.add_rect(cx, 1.46, 0.07, 0.82, fill=c)
        s.add_text(cx + 0.16, 1.56, 1.92, 0.28, t, size_pt=10, color=C_NAVY, bold=True, margin=(0,0,0,0))
        s.add_text(cx + 0.16, 1.88, 1.92, 0.30, d, size_pt=8.5, color=C_TEXT2, mono=False, margin=(0,0,0,0))

    step1_core = (
        '# 1. 檢查 py 啟動器與 PATH 內的執行檔\n'
        'if (Get-Command py -ErrorAction SilentlyContinue) { py -0p }\n'
        'Get-Command python*, pip*, conda*, uv*, poetry* -All -ErrorAction SilentlyContinue |\n'
        '    Select-Object Name, CommandType, Source | Format-Table -AutoSize\n'
        '\n'
        '# 2. 檢查工作區內容\n'
        'Get-ChildItem -Path "D:\\A130E105_AGY" -Force -ErrorAction SilentlyContinue |\n'
        '    Select-Object Name, Mode\n'
        '\n'
        '# 3. 篩選出非 WindowsApps 的 python.exe，查詢路徑與版本資訊\n'
        '& $exe -c "import sys, site, os; print(\'Version:\', sys.version);\n'
        '    print(\'Executable:\', sys.executable); print(\'Prefix:\', sys.prefix);\n'
        '    print(\'BasePrefix:\', sys.base_prefix); print(\'SitePackages:\', site.getsitepackages());\n'
        '    print(\'UserSite:\', site.getusersitepackages())"\n'
        '\n'
        '# 4. 列出已安裝套件與 Scripts 執行檔\n'
        '& $exe -m pip list 2>&1\n'
        'Get-ChildItem (Join-Path (Split-Path $exe -Parent) "Scripts") -File |\n'
        '    Select-Object Name, FullName | Format-Table -AutoSize'
    )
    s.add_code_box(0.45, 2.48, 9.1, 4.30, "PowerShell — Step 1 核心指令摘要（Exit code: 0）", step1_core, font_pt=9.1, line_spc_pct=122)
    slides.append(s)

    # ── SLIDE 4: STEP 1 結果 — 啟動器與 PATH ────────────────────────────────
    s = SlideBuilder(4)
    s.add_header_footer("STEP 1 / 4", "步驟 1 結果：啟動器與 PATH 執行檔", TOTAL,
                        "僅註冊 Python 3.10-64，未偵測到 conda、uv 或 poetry")

    # py -0p highlight box
    s.add_rect(0.45, 1.48, 9.1, 0.72, fill=C_NAVY, rounded=True, radius=0.04)
    s.add_badge(0.62, 1.66, 0.92, 0.34, "py -0p", bg=C_BLUE, fg=C_WHITE, size_pt=9, radius=0.35)
    s.add_text(1.70, 1.59, 7.65, 0.50,
               "-3.10-64    C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310\\python.exe",
               size_pt=10.5, color=C_SKY, bold=True, mono=True, valign="m", margin=(0,0,0,0))

    # Get-Command Table
    s.add_text(0.45, 2.38, 9.1, 0.30, "Get-Command 偵測結果（共 7 筆）", size_pt=11.5, color=C_NAVY, bold=True, margin=(0,0,0,0))
    headers = ["名稱", "類型", "完整路徑 (Source)", "性質"]
    rows = [
        ["pip.exe",     "Application", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip.exe",     ("套件工具", C_GREEN, True, C_GREEN_LT)],
        ["pip3.10.exe", "Application", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.10.exe", ("套件工具", C_GREEN, True, C_GREEN_LT)],
        ["pip3.exe",    "Application", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.exe",    ("套件工具", C_GREEN, True, C_GREEN_LT)],
        ["python.exe",  "Application", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe",          ("實際主程式", C_BLUE, True, C_BLUE_LT)],
        ["pythonw.exe", "Application", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\pythonw.exe",         ("無視窗版", C_BLUE, True, C_BLUE_LT)],
        ["python.exe",  "Application", r"C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python.exe",              ("系統別名*", C_ROSE, True, C_ROSE_LT)],
        ["python3.exe", "Application", r"C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python3.exe",             ("系統別名*", C_ROSE, True, C_ROSE_LT)],
    ]
    s.add_table(0.45, 2.74, 9.1, 3.12, [1.22, 1.05, 5.75, 1.08], headers, rows,
                font_pt=8.4, header_pt=9.2, mono_cols={0, 2}, align_cols={1: "c", 3: "c"})

    # Warning callout
    s.add_rect(0.45, 6.08, 9.1, 0.72, fill=C_AMBER_LT, line="FCD34D", rounded=True, radius=0.04)
    s.add_rect(0.45, 6.08, 0.09, 0.72, fill=C_AMBER)
    s.add_text(0.68, 6.18, 8.7, 0.52,
               "* 注意：WindowsApps 目錄下的 python.exe 與 python3.exe 為 Microsoft Store 應用程式別名（佔位檔），並非實際安裝的 Python 直譯器；指令中已排除此路徑進行套件盤點。",
               size_pt=9.5, color="78350F", valign="m", line_spc_pct=128, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 5: STEP 1 結果 — Python 資訊、pip list、工作區 ─────────────────
    s = SlideBuilder(5)
    s.add_header_footer("STEP 1 / 4", "步驟 1 結果：環境資訊、pip list 與工作區", TOTAL,
                        "確認安裝為乾淨初始狀態，尚未安裝第三方套件")

    # Left Card: Python sys / site info
    s.add_rect(0.45, 1.48, 5.25, 4.30, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(0.45, 1.48, 5.25, 0.38, fill=C_NAVY)
    s.add_text(0.62, 1.53, 4.9, 0.28, "Python 直譯器與路徑資訊 (sys / site)", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))

    info_rows = [
        ("Version", "3.10.6 (tags/v3.10.6:9c7b4bd, Aug 1 2022)\n[MSC v.1932 64 bit (AMD64)]"),
        ("Executable", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe"),
        ("Prefix / Base", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310"),
        ("SitePackages", r"...\Python310\lib\site-packages  （另含根目錄）"),
        ("UserSite", r"C:\Users\KSUEDU\AppData\Roaming\Python\Python310\site-packages"),
        ("ScriptsDirs", r"...\Python310\Scripts  與  ...\Roaming\Python310\Scripts"),
    ]
    iy = 2.00
    for k, v in info_rows:
        s.add_text(0.62, iy, 1.25, 0.28, k, size_pt=9, color=C_BLUE, bold=True, mono=True, margin=(0,0,0,0))
        s.add_text(1.88, iy, 3.68, 0.50, v, size_pt=8.2, color=C_TEXT, mono=True, line_spc_pct=122, margin=(0,0,0,0))
        iy += 0.60
        if iy < 5.4:
            s.add_rect(0.62, iy - 0.08, 4.90, 0.01, fill=C_BORDER_LT)

    # Right Top Card: pip list
    s.add_rect(5.95, 1.48, 3.60, 2.08, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(5.95, 1.48, 3.60, 0.38, fill=C_GREEN)
    s.add_text(6.12, 1.53, 3.2, 0.28, "已安裝套件（pip list）", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))
    s.add_table(6.12, 1.98, 3.26, 0.98, [1.86, 1.40],
                ["Package", "Version"],
                [["pip", "22.2.1"], ["setuptools", "63.2.0"]],
                font_pt=9.5, header_pt=9, mono_cols={0, 1}, align_cols={1: "c"}, header_bg=C_SLATE700)
    s.add_text(6.12, 3.04, 3.26, 0.42,
               "pip 可更新提示：22.2.1 → 26.3.1\n指令：python.exe -m pip install --upgrade pip",
               size_pt=8, color=C_AMBER, bold=True, line_spc_pct=125, margin=(0,0,0,0))

    # Right Bottom Card: Workspace & Scripts
    s.add_rect(5.95, 3.74, 3.60, 2.04, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(5.95, 3.74, 3.60, 0.38, fill=C_SLATE800)
    s.add_text(6.12, 3.79, 3.2, 0.28, "工作區與 Scripts 目錄", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))
    s.add_text(6.12, 4.24, 3.26, 0.26, "D:\\A130E105_AGY", size_pt=9, color=C_BLUE, bold=True, mono=True, margin=(0,0,0,0))
    s.add_text(6.12, 4.50, 3.26, 0.28, "• creditcard.csv  (-a----)  無虛擬環境", size_pt=8.8, color=C_TEXT, margin=(0,0,0,0))
    s.add_rect(6.12, 4.86, 3.26, 0.012, fill=C_BORDER_LT)
    s.add_text(6.12, 4.96, 3.26, 0.26, "...\\Python310\\Scripts", size_pt=9, color=C_BLUE, bold=True, mono=True, margin=(0,0,0,0))
    s.add_text(6.12, 5.22, 3.26, 0.44, "• pip.exe\n• pip3.exe   • pip3.10.exe", size_pt=8.8, color=C_TEXT, mono=True, line_spc_pct=128, margin=(0,0,0,0))

    # Bottom technical note
    s.add_rect(0.45, 6.02, 9.1, 0.72, fill=C_ROW_ALT, line=C_BORDER, rounded=True, radius=0.04)
    s.add_text(0.65, 6.12, 8.7, 0.52,
               "輸出說明：pip list 的 [notice] 更新訊息係由 stderr 輸出，經 PowerShell 2>&1 合併管線後顯示為 NativeCommandError 包裝格式，實際指令正常完成（Exit code: 0）。",
               size_pt=9, color=C_TEXT2, valign="m", line_spc_pct=130, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 6: STEP 2 排查範圍與指令重點 ───────────────────────────────────
    s = SlideBuilder(6)
    s.add_header_footer("STEP 2 / 4", "步驟 2：跨路徑與 Conda 排查（指令重點）", TOTAL,
                        "防止遺漏未加入 PATH 的 Python、Anaconda、Miniconda 或其他工具（完整指令見附錄 B）")

    # Left: 24 patterns grouped
    s.add_rect(0.45, 1.48, 4.25, 5.24, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(0.45, 1.48, 4.25, 0.38, fill=C_BLUE)
    s.add_text(0.62, 1.53, 3.9, 0.28, "24 組搜尋樣式與檢查項目", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))

    groups = [
        ("系統槽 Python", r"C:\Python*, Program Files\Python*, (x86)"),
        ("ProgramData Conda", "Anaconda*, Miniconda*, mambaforge*, miniforge*"),
        ("使用者目錄 Conda", r"%USERPROFILE%\anaconda*, miniconda*, .conda\envs\*"),
        ("LocalAppData", r"Programs\Python\*, Programs\*, anaconda*, miniconda*"),
        ("D 槽常見目錄", r"D:\Python*, Anaconda*, Miniconda*"),
        ("Roaming 與頂層目錄", r"%APPDATA%\Python, C:\ / D:\ / ProgramData 關鍵字"),
    ]
    gy = 2.02
    for title, desc in groups:
        s.add_badge(0.62, gy, 1.52, 0.25, title, bg=C_BLUE_LT, fg=C_BLUE, size_pt=8, radius=0.3)
        s.add_text(0.62, gy + 0.28, 3.90, 0.38, desc, size_pt=8.4, color=C_TEXT2, mono=False, line_spc_pct=120, margin=(0,0,0,0))
        gy += 0.76

    # Right: Key PowerShell snippet
    step2_core = (
        '# 搜尋 24 組常見 python.exe 路徑\n'
        'Get-Item $patterns -ErrorAction SilentlyContinue |\n'
        '    Select-Object -ExpandProperty FullName -Unique\n'
        '\n'
        '# 檢查使用者 Roaming Python 目錄\n'
        'if (Test-Path "$env:APPDATA\\Python") {\n'
        '    Get-ChildItem "$env:APPDATA\\Python" -Depth 2\n'
        '} else {\n'
        '    Write-Output "Not found: $env:APPDATA\\Python"\n'
        '}\n'
        '\n'
        '# 篩選 C:\\, D:\\ 與 ProgramData 關鍵字目錄\n'
        'Get-ChildItem C:\\, D:\\ -Directory |\n'
        "    Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv' }\n"
        '\n'
        '# 檢查 LocalAppData\\Programs 與使用者隱藏資料夾\n'
        'Get-ChildItem "$env:LOCALAPPDATA\\Programs" -Directory\n'
        'Get-ChildItem $env:USERPROFILE -Force -Directory |\n'
        "    Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv|pip|poetry' }"
    )
    s.add_code_box(4.95, 1.48, 4.60, 5.24, "PowerShell — Step 2 核心指令摘要", step2_core, font_pt=8.0, line_spc_pct=122)
    slides.append(s)

    # ── SLIDE 7: STEP 2 執行結果 ─────────────────────────────────────────────
    s = SlideBuilder(7)
    s.add_header_footer("STEP 2 / 4", "步驟 2 結果：額外環境排查結論", TOTAL,
                        "確認未安裝其他 Python 發行版或 Conda 環境（Exit code: 0）")

    headers2 = ["檢查區塊", "實際輸出結果", "判定"]
    rows2 = [
        ["OTHER LOCATIONS\n(24 組樣式)", r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe", ("僅此 1 筆", C_BLUE, True, C_BLUE_LT)],
        ["USER ROAMING PYTHON", r"Not found: C:\Users\KSUEDU\AppData\Roaming\Python", ("未建立", C_MUTED, True, C_ROW_ALT)],
        [r"TOP LEVEL C:\ AND D:\\", "（無輸出）", ("無相關目錄", C_GREEN, True, C_GREEN_LT)],
        ["PROGRAMDATA CONDA/PY", "（無輸出）", ("無相關目錄", C_GREEN, True, C_GREEN_LT)],
        ["LOCALAPPDATA PROGRAMS", r"...\Programs\Common  、  ...\Programs\Python", ("僅見 Python", C_BLUE, True, C_BLUE_LT)],
        ["USERPROFILE DOT DIRS", "（無輸出）", ("無相關目錄", C_GREEN, True, C_GREEN_LT)],
        ["SITE-PACKAGES CHECK", "（顯示 8 個空白列 — 格式衝突，見下方說明）", ("待步驟 3 複核", C_AMBER, True, C_AMBER_LT)],
    ]
    s.add_table(0.45, 1.52, 9.1, 4.18, [2.25, 5.45, 1.40], headers2, rows2,
                font_pt=8.8, header_pt=9.5, mono_cols={1}, align_cols={2: "c"},
                row_heights=[0.42, 0.56, 0.54, 0.50, 0.50, 0.56, 0.50, 0.60])

    # Explanation callout
    s.add_rect(0.45, 5.95, 9.1, 0.86, fill=C_AMBER_LT, line="FCD34D", rounded=True, radius=0.04)
    s.add_rect(0.45, 5.95, 0.09, 0.86, fill=C_AMBER)
    s.add_text(0.68, 6.06, 8.7, 0.64,
               "格式異常說明：PowerShell 在同一管線階段中，前段 Select-Object FullName 先決定了表格欄位定義，導致後段 Select-Object Name 顯示空白列（但筆數為 8 筆）。因此於步驟 3 改用 (...).Name 直接輸出字串陣列確認。",
               size_pt=9.3, color="78350F", valign="m", line_spc_pct=130, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 8: STEP 3 完整指令與 site-packages ─────────────────────────────
    s = SlideBuilder(8)
    s.add_header_footer("STEP 3 / 4", "步驟 3：目錄與登錄檔複核（完整指令）", TOTAL,
                        "確認 site-packages 實際 8 項內容與 Windows 解除安裝登錄檔（完整 100% 指令）")

    step3_full = (
        'Write-Output "=== SITE-PACKAGES ==="\n'
        '(Get-ChildItem "C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310\\Lib\\site-packages").Name\n'
        '\n'
        'Write-Output "=== PYTHON DIR ==="\n'
        '(Get-ChildItem "C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python").Name\n'
        '\n'
        'Write-Output "=== UNINSTALL REGISTRY (PYTHON/CONDA) ==="\n'
        '$regPaths = @(\n'
        '    "HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*",\n'
        '    "HKLM:\\Software\\Wow6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*",\n'
        '    "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*"\n'
        ')\n'
        'Get-ItemProperty $regPaths -ErrorAction SilentlyContinue |\n'
        "    Where-Object { $_.DisplayName -match 'Python|Anaconda|Miniconda|Mamba|PyCharm|Spyder|Jupyter|Thonny' } |\n"
        '    Select-Object DisplayName, DisplayVersion, InstallLocation | Format-Table -AutoSize'
    )
    s.add_code_box(0.45, 1.46, 9.1, 3.00, "PowerShell — Step 3 完整執行指令（Exit code: 0）", step3_full, font_pt=8.1, line_spc_pct=116)

    # Bottom split result cards
    s.add_rect(0.45, 4.68, 5.45, 2.12, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(0.45, 4.68, 5.45, 0.36, fill=C_GREEN)
    s.add_text(0.62, 4.72, 5.1, 0.28, "site-packages 實際項目（共 8 項）", size_pt=9.8, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))
    sp_left  = "• pip\n• pip-22.2.1.dist-info\n• pkg_resources\n• setuptools"
    sp_right = "• setuptools-63.2.0.dist-info\n• _distutils_hack\n• distutils-precedence.pth\n• README.txt"
    s.add_text(0.66, 5.16, 2.35, 1.48, sp_left,  size_pt=9.3, color=C_TEXT, mono=True, line_spc_pct=148, margin=(0,0,0,0))
    s.add_text(3.05, 5.16, 2.75, 1.48, sp_right, size_pt=9.3, color=C_TEXT, mono=True, line_spc_pct=148, margin=(0,0,0,0))

    s.add_rect(6.15, 4.68, 3.40, 2.12, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(6.15, 4.68, 3.40, 0.36, fill=C_BLUE)
    s.add_text(6.32, 4.72, 3.0, 0.28, "Python 安裝目錄", size_pt=9.8, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))
    s.add_text(6.32, 5.20, 3.05, 0.42, r"Local\Programs\Python", size_pt=9, color=C_MUTED, mono=True, margin=(0,0,0,0))
    s.add_badge(6.32, 5.62, 1.48, 0.38, "Python310", bg=C_BLUE_LT, fg=C_BLUE, size_pt=11, radius=0.3)
    s.add_text(6.32, 6.12, 3.05, 0.52, "僅存在單一版本資料夾，\n無 Python 3.11 / 3.12 / 3.13。", size_pt=9, color=C_TEXT2, line_spc_pct=130, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 9: STEP 3 結果 — Windows 登錄檔 ────────────────────────────────
    s = SlideBuilder(9)
    s.add_header_footer("STEP 3 / 4", "步驟 3 結果：Windows 解除安裝登錄檔", TOTAL,
                        "掃描 HKLM、Wow6432Node 與 HKCU Uninstall，共計 12 筆均屬 Python 3.10.6 官方安裝元件")

    reg_rows = [
        ["Python 3.10.6 Development Libraries (64-bit)", "3.10.6150.0", "—"],
        ["Python 3.10.6 Test Suite (64-bit)",            "3.10.6150.0", "—"],
        ["Python 3.10.6 Utility Scripts (64-bit)",       "3.10.6150.0", "—"],
        ["Python 3.10.6 pip Bootstrap (64-bit)",         "3.10.6150.0", "—"],
        ["Python 3.10.6 Documentation (64-bit)",         "3.10.6150.0", "—"],
        ["Python 3.10.6 Add to Path (64-bit)",           "3.10.6150.0", "—"],
        ["Python 3.10.6 Executables (64-bit)",           "3.10.6150.0", "—"],
        ["Python 3.10.6 Tcl/Tk Support (64-bit)",        "3.10.6150.0", "—"],
        ["Python 3.10.6 Standard Library (64-bit)",      "3.10.6150.0", "—"],
        ["Python 3.10.6 Core Interpreter (64-bit)",      "3.10.6150.0", "—"],
        [("Python Launcher", C_BLUE, True, C_BLUE_LT),   ("3.10.7882.0", C_BLUE, True, C_BLUE_LT), ("—", C_BLUE, False, C_BLUE_LT)],
        [("Python 3.10.6 (64-bit)", C_GREEN, True, C_GREEN_LT), ("3.10.6150.0", C_GREEN, True, C_GREEN_LT), ("—", C_GREEN, False, C_GREEN_LT)],
    ]
    s.add_table(0.45, 1.48, 9.1, 4.50, [5.45, 1.85, 1.80],
                ["DisplayName", "DisplayVersion", "InstallLocation"],
                reg_rows, font_pt=8.7, header_pt=9.5, mono_cols={1}, align_cols={1: "c", 2: "c"})

    s.add_rect(0.45, 6.14, 9.1, 0.68, fill=C_GREEN_LT, line="6EE7B7", rounded=True, radius=0.04)
    s.add_rect(0.45, 6.14, 0.09, 0.68, fill=C_GREEN)
    s.add_text(0.68, 6.22, 8.7, 0.52,
               "確認結果：登錄檔內未見 Anaconda、Miniconda、Mamba、PyCharm、Spyder、Jupyter 或 Thonny 等其他發行版與 IDE。",
               size_pt=9.8, color="065F46", bold=True, valign="m", margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 10: 執行檔與目錄總覽地圖 ───────────────────────────────────────
    s = SlideBuilder(10)
    s.add_header_footer("PATH MAP", "執行檔與目錄總覽地圖", TOTAL,
                        "一頁式速查表：整理本機所有已確認的 Python 相關路徑與狀態")

    map_rows = [
        ["Python 主執行檔",   r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe",            ("已存在", C_GREEN, True, C_GREEN_LT)],
        ["無視窗版執行檔",    r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\pythonw.exe",           ("已存在", C_GREEN, True, C_GREEN_LT)],
        ["Python 啟動器",     r"C:\Windows\py.exe",                                                               ("已存在", C_GREEN, True, C_GREEN_LT)],
        ["pip 工具 (3 個)",   r"...\Python\Python310\Scripts\{pip, pip3, pip3.10}.exe",                           ("已存在", C_GREEN, True, C_GREEN_LT)],
        ["安裝根目錄",        r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310",                       ("已存在", C_BLUE, True, C_BLUE_LT)],
        ["套件目錄",          r"C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Lib\site-packages",     ("已存在", C_BLUE, True, C_BLUE_LT)],
        ["使用者套件目錄",    r"C:\Users\KSUEDU\AppData\Roaming\Python\Python310\site-packages",                ("尚未建立", C_MUTED, True, C_ROW_ALT)],
        ["使用者腳本目錄",    r"C:\Users\KSUEDU\AppData\Roaming\Python\Python310\Scripts",                      ("尚未建立", C_MUTED, True, C_ROW_ALT)],
        ["Windows 別名檔",    r"C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\{python, python3}.exe",     ("系統佔位", C_ROSE, True, C_ROSE_LT)],
    ]
    s.add_table(0.45, 1.52, 9.1, 4.68, [1.80, 6.10, 1.20],
                ["用途 / 類別", "完整路徑", "狀態"],
                map_rows, font_pt=8.3, header_pt=9.3, mono_cols={1}, align_cols={2: "c"})

    s.add_text(0.45, 6.38, 9.1, 0.36,
               "提示：所有實際 Python 套件安裝與 pip 指令均指向 Local\\Programs\\Python\\Python310 下的直譯器，避免誤用 WindowsApps 別名。",
               size_pt=9.2, color=C_TEXT2, align="c", valign="m", margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 11: STEP 4 輸出成果與後續建議 ──────────────────────────────────
    s = SlideBuilder(11)
    s.add_header_footer("STEP 4 / 4", "輸出成果與後續環境建議", TOTAL,
                        "工作區 D:\\A130E105_AGY 產出檔案與針對資料分析專案的建議步驟")

    # Left: Output files
    s.add_rect(0.45, 1.48, 4.35, 3.65, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(0.45, 1.48, 4.35, 0.38, fill=C_NAVY)
    s.add_text(0.62, 1.53, 4.0, 0.28, "產出檔案清單（D:\\A130E105_AGY）", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))

    files = [
        ("MyPythonPackages.md", "結構化環境與套件清單報告", "步驟 4 (write_file)", C_BLUE),
        ("executionA.md",       "完整原始 PowerShell 指令與輸出", "後續記錄整理", C_GREEN),
        ("executionA.pptx",     "本簡報：4:3 重點摘要（14 頁）", "本次簡報產出", C_AMBER),
    ]
    fy = 2.08
    for fn, fd, ft, fc in files:
        s.add_rect(0.62, fy, 4.00, 0.84, fill=C_BG, line=C_BORDER_LT, rounded=True, radius=0.05)
        s.add_rect(0.62, fy, 0.08, 0.84, fill=fc)
        s.add_text(0.80, fy + 0.09, 3.70, 0.28, fn, size_pt=10.5, color=C_NAVY, bold=True, mono=True, margin=(0,0,0,0))
        s.add_text(0.80, fy + 0.38, 3.70, 0.22, fd, size_pt=8.7, color=C_TEXT2, margin=(0,0,0,0))
        s.add_text(0.80, fy + 0.59, 3.70, 0.20, ft, size_pt=7.8, color=fc, bold=True, margin=(0,0,0,0))
        fy += 0.98

    # Right: Next steps
    s.add_rect(5.05, 1.48, 4.50, 3.65, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
    s.add_rect(5.05, 1.48, 4.50, 0.38, fill=C_BLUE)
    s.add_text(5.22, 1.53, 4.1, 0.28, "後續建議（搭配 creditcard.csv）", size_pt=10, color=C_WHITE, bold=True, valign="m", margin=(0,0,0,0))

    recs = [
        ("1", "更新 pip 工具版本", "python -m pip install --upgrade pip", C_AMBER),
        ("2", "建立獨立專案虛擬環境", "python -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1", C_BLUE),
        ("3", "安裝常用資料分析套件", "pip install pandas numpy scikit-learn matplotlib", C_GREEN),
    ]
    ry = 2.08
    for num, ttl, cmd, col in recs:
        s.add_badge(5.24, ry + 0.06, 0.32, 0.32, num, bg=col, fg=C_WHITE, size_pt=10, radius=0.5)
        s.add_text(5.68, ry + 0.04, 3.68, 0.28, ttl, size_pt=10.5, color=C_NAVY, bold=True, margin=(0,0,0,0))
        s.add_rect(5.68, ry + 0.34, 3.68, 0.46, fill=C_SLATE800, rounded=True, radius=0.06)
        s.add_text(5.78, ry + 0.38, 3.48, 0.38, cmd, size_pt=7.8, color=C_SKY, mono=True, valign="m", line_spc_pct=118, margin=(0,0,0,0))
        ry += 0.98

    # Bottom takeaway strip
    s.add_rect(0.45, 5.42, 9.1, 1.32, fill=C_NAVY, rounded=True, radius=0.04)
    s.add_text(0.75, 5.58, 8.5, 0.32, "附錄索引", size_pt=10.5, color=C_AMBER, bold=True, margin=(0,0,0,0))
    s.add_text(0.75, 5.92, 8.5, 0.68,
               "• 附錄 A（第 12 頁）：步驟 1 完整 PowerShell 指令原始碼（49 行，Exit code: 0）\n"
               "• 附錄 B（第 13 頁）：步驟 2 完整 PowerShell 指令原始碼（48 行，Exit code: 0）\n"
               "• 附錄 C（第 14 頁）：執行輸出異常說明與驗證備註（完整原始輸出請見 executionA.md）",
               size_pt=9.5, color="E2E8F0", line_spc_pct=138, margin=(0,0,0,0))
    slides.append(s)

    # ── SLIDE 12: 附錄 A — 步驟 1 完整指令 ───────────────────────────────────
    s = SlideBuilder(12)
    s.add_header_footer("APPENDIX A", "附錄 A：步驟 1 完整 PowerShell 指令", TOTAL,
                        "原汁原味保留實際執行腳本（無刪節，Exit code: 0）")

    step1_full = (
        'Write-Output "=== PY LAUNCHER ==="\n'
        'if (Get-Command py -ErrorAction SilentlyContinue) { py -0p } else { Write-Output "py launcher not found" }\n'
        'Write-Output "=== WHERE PYTHON / PIP / CONDA / UV ==="\n'
        'Get-Command python*, pip*, conda*, uv*, poetry* -All -ErrorAction SilentlyContinue | Select-Object Name, CommandType, Source | Format-Table -AutoSize\n'
        'Write-Output "=== CHECK WORKSPACE / COMMON LOCATIONS ==="\n'
        'Get-ChildItem -Path "D:\\A130E105_AGY" -Force -ErrorAction SilentlyContinue | Select-Object Name, Mode\n'
        'Write-Output "=== PYTHON INFO & SITES ==="\n'
        '$pyExes = @()\n'
        'if (Get-Command python -ErrorAction SilentlyContinue) { $pyExes += (Get-Command python -All | Where-Object { $_.Source -like "*.exe" } | Select-Object -ExpandProperty Source) }\n'
        'if (Get-Command py -ErrorAction SilentlyContinue) {\n'
        '    $lines = py -0p 2>$null\n'
        '    foreach ($l in $lines) {\n'
        "        if ($l -match '([A-Za-z]:\\\\.+?python\\.exe)') { $pyExes += $matches[1].Trim() }\n"
        '    }\n'
        '}\n'
        '$pyExes = $pyExes | Where-Object { $_ -and $_ -notlike "*WindowsApps*" } | Select-Object -Unique\n'
        'if ($pyExes.Count -eq 0) {\n'
        '    Write-Output "No non-WindowsApps python.exe found via PATH or py launcher."\n'
        '    $common = @(\n'
        '        "$env:LOCALAPPDATA\\Programs\\Python\\*\\python.exe", "C:\\Python*\\python.exe",\n'
        '        "C:\\Program Files\\Python*\\python.exe", "C:\\ProgramData\\Anaconda*\\python.exe",\n'
        '        "C:\\ProgramData\\Miniconda*\\python.exe", "$env:USERPROFILE\\Anaconda*\\python.exe",\n'
        '        "$env:USERPROFILE\\Miniconda*\\python.exe", "$env:USERPROFILE\\miniconda*\\python.exe",\n'
        '        "$env:USERPROFILE\\.venv\\Scripts\\python.exe", "D:\\Python*\\python.exe",\n'
        '        "D:\\Anaconda*\\python.exe", "D:\\Miniconda*\\python.exe"\n'
        '    )\n'
        '    $pyExes = Get-Item $common -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName -Unique\n'
        '}\n'
        'foreach ($exe in $pyExes) {\n'
        '    Write-Output "`n--- EXECUTABLE: $exe ---"\n'
        '    & $exe -c "import sys, site, os; print(\'Version:\', sys.version); print(\'Executable:\', sys.executable); print(\'Prefix:\', sys.prefix); print(\'BasePrefix:\', sys.base_prefix); print(\'SitePackages:\', site.getsitepackages()); print(\'UserSite:\', site.getusersitepackages()); print(\'ScriptsDirs:\', [os.path.join(sys.prefix, \'Scripts\'), os.path.join(os.path.dirname(site.getusersitepackages()), \'Scripts\')])"\n'
        '    Write-Output "--- PACKAGES ---"\n'
        '    & $exe -m pip list 2>&1\n'
        '    Write-Output "--- SCRIPTS EXECUTABLES ---"\n'
        '    $scriptsDir = Join-Path (Split-Path $exe -Parent) "Scripts"\n'
        '    if (Test-Path $scriptsDir) {\n'
        '        Get-ChildItem $scriptsDir -File | Select-Object Name, FullName | Format-Table -AutoSize\n'
        '    }\n'
        '}'
    )
    s.add_code_box(0.45, 1.44, 9.1, 5.42, "step1_inspect_python.ps1  (完整指令，Exit code: 0)", step1_full, font_pt=6.7, line_spc_pct=112)
    slides.append(s)

    # ── SLIDE 13: 附錄 B — 步驟 2 完整指令 ───────────────────────────────────
    s = SlideBuilder(13)
    s.add_header_footer("APPENDIX B", "附錄 B：步驟 2 完整 PowerShell 指令", TOTAL,
                        "涵蓋 24 組搜尋樣式與系統/使用者目錄排查（Exit code: 0）")

    step2_full = (
        '$patterns = @(\n'
        '    "C:\\Python*\\python.exe",\n'
        '    "C:\\Program Files\\Python*\\python.exe",\n'
        '    "C:\\Program Files (x86)\\Python*\\python.exe",\n'
        '    "C:\\ProgramData\\Anaconda*\\python.exe",\n'
        '    "C:\\ProgramData\\Miniconda*\\python.exe",\n'
        '    "C:\\ProgramData\\anaconda*\\python.exe",\n'
        '    "C:\\ProgramData\\miniconda*\\python.exe",\n'
        '    "C:\\ProgramData\\mambaforge*\\python.exe",\n'
        '    "C:\\ProgramData\\miniforge*\\python.exe",\n'
        '    "$env:LOCALAPPDATA\\Programs\\Python\\*\\python.exe",\n'
        '    "$env:LOCALAPPDATA\\anaconda*\\python.exe",\n'
        '    "$env:LOCALAPPDATA\\miniconda*\\python.exe",\n'
        '    "$env:USERPROFILE\\anaconda*\\python.exe",\n'
        '    "$env:USERPROFILE\\miniconda*\\python.exe",\n'
        '    "$env:USERPROFILE\\mambaforge*\\python.exe",\n'
        '    "$env:USERPROFILE\\miniforge*\\python.exe",\n'
        '    "$env:USERPROFILE\\.conda\\envs\\*\\python.exe",\n'
        '    "D:\\Python*\\python.exe", "D:\\Anaconda*\\python.exe", "D:\\Miniconda*\\python.exe",\n'
        '    "D:\\anaconda*\\python.exe", "D:\\miniconda*\\python.exe",\n'
        '    "C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\*\\python.exe",\n'
        '    "C:\\Users\\KSUEDU\\AppData\\Roaming\\Python\\Python*\\Scripts\\*"\n'
        ')\n'
        'Write-Output "=== OTHER LOCATIONS ==="\n'
        'Get-Item $patterns -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName -Unique\n'
        'Write-Output "=== USER ROAMING PYTHON ==="\n'
        'if (Test-Path "$env:APPDATA\\Python") {\n'
        '    Get-ChildItem "$env:APPDATA\\Python" -Depth 2 -ErrorAction SilentlyContinue | Select-Object FullName\n'
        '} else { Write-Output "Not found: $env:APPDATA\\Python" }\n'
        'Write-Output "=== TOP LEVEL C:\\ AND D:\\ ==="\n'
        "Get-ChildItem C:\\, D:\\ -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv' } | Select-Object FullName\n"
        'Write-Output "=== PROGRAMDATA CONDA/PYTHON ==="\n'
        "Get-ChildItem C:\\ProgramData -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder' } | Select-Object FullName\n"
        'Write-Output "=== LOCALAPPDATA PROGRAMS ==="\n'
        'Get-ChildItem "$env:LOCALAPPDATA\\Programs" -Directory -ErrorAction SilentlyContinue | Select-Object FullName\n'
        'Write-Output "=== SITE-PACKAGES CHECK ==="\n'
        'Get-ChildItem "C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310\\Lib\\site-packages" -ErrorAction SilentlyContinue | Select-Object Name\n'
        'Write-Output "=== CHECK CONDA ENVS / USERPROFILE DOTS ==="\n'
        "Get-ChildItem $env:USERPROFILE -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv|pip|poetry' } | Select-Object FullName"
    )
    s.add_code_box(0.45, 1.44, 9.1, 5.42, "step2_scan_other_envs.ps1  (完整指令，Exit code: 0)", step2_full, font_pt=6.7, line_spc_pct=112)
    slides.append(s)

    # ── SLIDE 14: 附錄 C — 輸出異常說明與驗證備註 ────────────────────────────
    s = SlideBuilder(14)
    s.add_header_footer("APPENDIX C", "附錄 C：執行輸出說明與驗證備註", TOTAL,
                        "記錄原始輸出中出現的 3 個 PowerShell 顯示現象與因應處理")

    notes = [
        ("1. pip list 出現 NativeCommandError",
         "現象：步驟 1 中執行 & $exe -m pip list 2>&1 時，顯示 [notice] A new release of pip available: 22.2.1 -> 26.3.1 並被 PowerShell 標示為 NativeCommandError。",
         "原因與處理：pip 將版本更新提示寫入 stderr，經 2>&1 導向後在 PowerShell 5.1 會以錯誤記錄格式呈現；實際套件清單已完整輸出且 Exit code 為 0，非執行失敗。",
         C_AMBER, C_AMBER_LT),
        ("2. stdout / stderr 輸出順序交叉",
         "現象：步驟 1 原始文字輸出中，Python 版本資訊與 pip list 表格出現在 === PYTHON INFO & SITES === 標頭之前。",
         "原因與處理：PowerShell 的表格格式化管線與外部執行檔（python.exe）直接寫入主控台緩衝區不同步所致；內容完全正確，簡報中已依邏輯分頁整理。",
         C_BLUE, C_BLUE_LT),
        ("3. SITE-PACKAGES CHECK 顯示空白列",
         "現象：步驟 2 的 SITE-PACKAGES CHECK 區段僅列出 8 行空白。",
         "原因與處理：前段 Select-Object FullName 已建立表格格式欄位，導致後段 Select-Object Name 無法顯示該欄；已於步驟 3 改用 (...).Name 單獨查詢並確認完整 8 項內容。",
         C_GREEN, C_GREEN_LT),
    ]
    ny = 1.56
    for ttl, phen, cause, col, bg in notes:
        s.add_rect(0.45, ny, 9.1, 1.38, fill=C_WHITE, line=C_BORDER, rounded=True, radius=0.04, shadow=True)
        s.add_rect(0.45, ny, 0.10, 1.38, fill=col)
        s.add_text(0.72, ny + 0.12, 8.6, 0.30, ttl, size_pt=12, color=col, bold=True, margin=(0,0,0,0))
        s.add_text(0.72, ny + 0.46, 8.6, 0.40, phen, size_pt=9.2, color=C_TEXT, line_spc_pct=124, margin=(0,0,0,0))
        s.add_rect(0.72, ny + 0.88, 8.6, 0.38, fill=bg, rounded=True, radius=0.06)
        s.add_text(0.84, ny + 0.90, 8.36, 0.34, cause, size_pt=8.7, color=C_NAVY, valign="m", line_spc_pct=118, margin=(0,0,0,0))
        ny += 1.58

    # Footer summary
    s.add_rect(0.45, 6.32, 9.1, 0.52, fill=C_NAVY, rounded=True, radius=0.04)
    s.add_text(0.65, 6.38, 8.7, 0.40,
               "所有指令均於 2026-12-23 實機執行完畢（3 組指令 Exit code 皆為 0）｜未刪節完整輸出詳見 D:\\A130E105_AGY\\executionA.md",
               size_pt=9.2, color="E2E8F0", align="c", valign="m", margin=(0,0,0,0))
    slides.append(s)

    return slides


# ── OOXML Package Boilerplate ────────────────────────────────────────────────

def content_types_xml(n_slides):
    overrides = "\n".join(
        f'  <Override PartName="/ppt/slides/slide{i}.xml" '
        f'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, n_slides + 1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="xml" ContentType="application/xml"/>\n'
        '  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>\n'
        '  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>\n'
        '  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>\n'
        '  <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>\n'
        '  <Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>\n'
        '  <Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>\n'
        '  <Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>\n'
        '  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>\n'
        '  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>\n'
        f'{overrides}\n'
        '</Types>'
    )


ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>\n'
    '  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>\n'
    '  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>\n'
    '</Relationships>'
)


def pres_xml(n_slides):
    sld_ids = "\n".join(
        f'    <p:sldId id="{255 + i}" r:id="rId{i + 1}"/>'
        for i in range(1, n_slides + 1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" saveSubsetFonts="1">\n'
        '  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>\n'
        f'  <p:sldIdLst>\n{sld_ids}\n  </p:sldIdLst>\n'
        f'  <p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen4x3"/>\n'
        f'  <p:notesSz cx="{SLIDE_H}" cy="{SLIDE_W}"/>\n'
        '  <p:defaultTextStyle/>\n'
        '</p:presentation>'
    )


def pres_rels(n_slides):
    rels = [
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
    ]
    for i in range(1, n_slides + 1):
        rels.append(
            f'  <Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
    rels.append(f'  <Relationship Id="rId{n_slides + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>')
    rels.append(f'  <Relationship Id="rId{n_slides + 3}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>')
    rels.append(f'  <Relationship Id="rId{n_slides + 4}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>')
    rels.append(f'  <Relationship Id="rId{n_slides + 5}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        + "\n".join(rels) + '\n</Relationships>'
    )


SLIDE_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>\n'
    '</Relationships>'
)

SLIDE_MASTER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
    '<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
    '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
    '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
    '</p:spTree></p:cSld>'
    '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
    'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
    '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
    '<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>'
    '</p:sldMaster>'
)

SLIDE_MASTER_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>\n'
    '  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>\n'
    '</Relationships>'
)

SLIDE_LAYOUT = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
    '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
    '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
    '</p:spTree></p:cSld>'
    '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
    '</p:sldLayout>'
)

SLIDE_LAYOUT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>\n'
    '</Relationships>'
)

THEME_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="CustomTheme">'
    '<a:themeElements>'
    '<a:clrScheme name="Custom">'
    '<a:dk1><a:srgbClr val="0F172A"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
    '<a:dk2><a:srgbClr val="1E293B"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2>'
    '<a:accent1><a:srgbClr val="2563EB"/></a:accent1><a:accent2><a:srgbClr val="D97706"/></a:accent2>'
    '<a:accent3><a:srgbClr val="059669"/></a:accent3><a:accent4><a:srgbClr val="38BDF8"/></a:accent4>'
    '<a:accent5><a:srgbClr val="E11D48"/></a:accent5><a:accent6><a:srgbClr val="64748B"/></a:accent6>'
    '<a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="7C3AED"/></a:folHlink>'
    '</a:clrScheme>'
    '<a:fontScheme name="Custom">'
    '<a:majorFont><a:latin typeface="Segoe UI"/><a:ea typeface="Microsoft JhengHei"/><a:cs typeface="Segoe UI"/></a:majorFont>'
    '<a:minorFont><a:latin typeface="Segoe UI"/><a:ea typeface="Microsoft JhengHei"/><a:cs typeface="Segoe UI"/></a:minorFont>'
    '</a:fontScheme>'
    '<a:fmtScheme name="Custom">'
    '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
    '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="25400"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
    '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
    '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
    '</a:fmtScheme>'
    '</a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/>'
    '</a:theme>'
)

PRES_PROPS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<p:presentationPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>'
)

VIEW_PROPS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<p:viewPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
    '<p:normalViewPr><p:restoredLeft sz="15620"/><p:restoredTop sz="94660"/></p:normalViewPr>'
    '<p:slideViewPr/><p:notesTextViewPr/><p:gridSpacing cx="72008" cy="72008"/>'
    '</p:viewPr>'
)

TABLE_STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>'
)

CORE_PROPS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" '
    'xmlns:dcterms="http://purl.org/dc/terms/" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    '<dc:title>本機 Python 環境盤點 — 執行過程與結果摘要</dc:title>'
    '<dc:creator>Antigravity</dc:creator>'
    '<dcterms:created xsi:type="dcterms:W3CDTF">2026-12-23T02:35:00Z</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-23T02:35:00Z</dcterms:modified>'
    '</cp:coreProperties>'
)

APP_PROPS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
    'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    '<Application>Microsoft Office PowerPoint</Application>'
    '<PresentationFormat>On-screen Show (4:3)</PresentationFormat>'
    '<Slides>14</Slides>'
    '</Properties>'
)


def write_pptx(out_path):
    slides = build_slides()
    n = len(slides)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types_xml(n))
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("docProps/core.xml", CORE_PROPS)
        z.writestr("docProps/app.xml", APP_PROPS)
        z.writestr("ppt/presentation.xml", pres_xml(n))
        z.writestr("ppt/_rels/presentation.xml.rels", pres_rels(n))
        z.writestr("ppt/presProps.xml", PRES_PROPS)
        z.writestr("ppt/viewProps.xml", VIEW_PROPS)
        z.writestr("ppt/tableStyles.xml", TABLE_STYLES)
        z.writestr("ppt/theme/theme1.xml", THEME_XML)
        z.writestr("ppt/slideMasters/slideMaster1.xml", SLIDE_MASTER)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", SLIDE_MASTER_RELS)
        z.writestr("ppt/slideLayouts/slideLayout1.xml", SLIDE_LAYOUT)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", SLIDE_LAYOUT_RELS)
        for i, sb in enumerate(slides, start=1):
            z.writestr(f"ppt/slides/slide{i}.xml", sb.to_xml())
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", SLIDE_RELS)
    print(f"Generated {out_path} with {n} slides ({os.path.getsize(out_path):,} bytes).")


if __name__ == "__main__":
    write_pptx(r"D:\A130E105_AGY\executionA.pptx")
