from collections import Counter
import pytesseract
from PIL import Image
from .contrast import ratio
from .schema import Issue


def scan_screenshot(path: str):
    img = Image.open(path).convert("RGB")
    d = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    checked, issues = 0, []
    for k, word in enumerate(d["text"]):
        if not word.strip() or float(d["conf"][k]) < 60:
            continue
        x, y, w, h = d["left"][k], d["top"][k], d["width"][k], d["height"][k]
        if w < 4 or h < 4:
            continue
        px = list(img.crop((x, y, x + w, y + h)).getdata())
        bg = Counter((r // 8 * 8, g // 8 * 8, b // 8 * 8) for r, g, b in px).most_common(1)[0][0]
        fg = max(px, key=lambda c: sum(abs(a - b) for a, b in zip(c, bg)))
        r = ratio(fg, bg)
        checked += 1
        if r < 4.5:
            # estimate only: font size is unknown, so 3 to 4.5 is "review", below 3 is a fail
            issues.append(Issue(category="contrast", rule="low-contrast", wcag="1.4.3",
                                severity="serious" if r < 3 else "moderate",
                                message=f'Estimated contrast {r:.2f}:1 for "{word}" (screenshot estimate).',
                                bbox={"x": x, "y": y, "w": w, "h": h},
                                status="fail" if r < 3 else "review", source="screenshot"))
    return checked, issues