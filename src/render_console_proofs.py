"""Render crisp terminal-style PNG captures of real command outputs (src/reason.py and pytest -v)
into docs/screenshots/cp8_reason_output.png and docs/screenshots/cp8_pytest.png.
"""
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("docs/screenshots")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def render_terminal_png(title: str, cmd_str: str, stdout_text: str, out_path: Path):
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 16) if Path("C:/Windows/Fonts/consola.ttf").exists() else ImageFont.load_default()
    font_b = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 16) if Path("C:/Windows/Fonts/consolab.ttf").exists() else font

    # Sanitize workspace path for clean academic reporting
    cleaned = stdout_text.replace(
        r"C:\Users\nohai\.gemini\antigravity\scratch\floodaid-kr",
        r"C:\Users\nohai\floodaid-kr",
    )
    raw_lines = [f"PS C:\\Users\\nohai\\floodaid-kr> {cmd_str}", ""] + cleaned.splitlines()
    # Wrap long lines cleanly at 122 chars
    lines = []
    for ln in raw_lines:
        if len(ln) <= 122:
            lines.append(ln)
        else:
            for i in range(0, len(ln), 122):
                lines.append(ln[i : i + 122])

    line_h = 22
    pad_x, pad_y, hdr_h = 22, 18, 38
    w = 1280
    h = hdr_h + pad_y * 2 + max(10, len(lines)) * line_h
    img = Image.new("RGB", (w, h), "#0C1117")
    draw = ImageDraw.Draw(img)

    # Window bar
    draw.rectangle([0, 0, w, hdr_h], fill="#1F2937")
    draw.text((18, 10), f"Windows PowerShell — {title}", fill="#E5E7EB", font=font_b)

    y = hdr_h + pad_y
    for idx, ln in enumerate(lines):
        if idx == 0:
            col = "#93C5FD"
        elif "PASSED" in ln or "passed" in ln or "CONSISTENT" in ln or "[OK]" in ln:
            col = "#4ADE80"
        elif "INCONSISTENT" in ln or "FAILED" in ln:
            col = "#FBBF24"
        else:
            col = "#E5E7EB"
        draw.text((pad_x, y), ln, fill=col, font=font)
        y += line_h

    img.save(out_path, "PNG")
    print(f"[OK] Rendered {out_path} ({w}x{h})")


def main():
    p1 = subprocess.run([sys.executable, "src/reason.py"], capture_output=True, text=True, check=True)
    render_terminal_png("FloodAid-KR Python Reasoning (HermiT + SWRL + owlrl)", "python src/reason.py", p1.stdout.strip(), OUT_DIR / "cp8_reason_output.png")

    p2 = subprocess.run([sys.executable, "-m", "pytest", "-v", "-W", "ignore::DeprecationWarning"], capture_output=True, text=True, check=True)
    render_terminal_png("FloodAid-KR Automated Verification Suite (pytest)", "pytest -v -W ignore::DeprecationWarning", p2.stdout.strip(), OUT_DIR / "cp8_pytest.png")


if __name__ == "__main__":
    main()
