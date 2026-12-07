#!/usr/bin/env python3
"""Extract lecture material slide by slide (or page by page) into plain text.

usage: python3 extract.py lecture.pptx|lecture.ppt|lecture.pdf|notes.docx|notes.txt [out.txt]\n(.ppt/.odp are converted to .pptx with LibreOffice first)
Output marks every unit as "=== 슬라이드 N ===" (pptx) or "=== 페이지 N ===" (pdf),
including speaker notes and table text, so the script can cite "슬라이드 N".
"""
import pathlib, subprocess, sys


def pptx_text(p):
    from pptx import Presentation
    prs = Presentation(p)
    out = []
    for i, slide in enumerate(prs.slides, 1):
        parts = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                t = "\n".join(par.text for par in sh.text_frame.paragraphs if par.text.strip())
                if t.strip():
                    parts.append(t)
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    parts.append(" | ".join(c.text for c in row.cells))
            if sh.shape_type == 13:
                parts.append("[그림]")
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        out.append(f"=== 슬라이드 {i} ===\n" + "\n".join(parts) + (f"\n[발표자 노트] {notes}" if notes else ""))
    return "\n\n".join(out)


def convert_to_pptx(p):
    """Old .ppt (and .odp etc.) -> .pptx with LibreOffice."""
    import shutil, tempfile
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit(f"{p.suffix} 파일을 바꿀 LibreOffice가 없어요. PowerPoint에서 .pptx나 PDF로 저장해 주세요.")
    out = pathlib.Path(tempfile.mkdtemp())
    r = subprocess.run([soffice, "--headless", "--convert-to", "pptx", "--outdir", str(out), str(p)],
                       capture_output=True, text=True, timeout=180)
    conv = out / (p.stem + ".pptx")
    if not conv.exists():
        sys.exit(f"{p.name} 변환 실패: {r.stderr.strip()[:200]} — PowerPoint에서 .pptx나 PDF로 저장해 주세요.")
    return conv


def pdf_text(p):
    n = int(next(l.split()[-1] for l in subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages:")))
    out = []
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), str(p), "-"], capture_output=True, text=True).stdout
        out.append(f"=== 페이지 {i} ===\n{t.strip()}")
    return "\n\n".join(out)


def docx_text(p):
    import docx
    return "\n".join(par.text for par in docx.Document(p).paragraphs)


def main():
    p = pathlib.Path(sys.argv[1])
    ext = p.suffix.lower()
    if ext == ".pptx":
        try:
            text = pptx_text(p)
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "python-pptx"], check=True)
            text = pptx_text(p)
    elif ext == ".pdf":
        text = pdf_text(p)
    elif ext == ".docx":
        text = docx_text(p)
    elif ext in (".ppt", ".pps", ".odp", ".key"):
        text = pptx_text(convert_to_pptx(p))
    else:
        text = p.read_text(encoding="utf-8", errors="replace")
    if len(sys.argv) > 2:
        pathlib.Path(sys.argv[2]).write_text(text, encoding="utf-8")
        print(f"wrote {sys.argv[2]} ({len(text)} chars)")
    else:
        print(text)


if __name__ == "__main__":
    main()
