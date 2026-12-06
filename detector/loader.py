from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

HERE = Path(__file__).parent
EXTRACT_JS = (HERE / "extract.js").read_text(encoding="utf-8")

BBOX_JS = '''(id) => { const e = document.querySelector('[data-a11y-id="' + id + '"]');
  if (!e) return null; const r = e.getBoundingClientRect();
  return {x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height}; }'''

OVERLAY_JS = '''(items) => { items.forEach(it => {
  const d = document.createElement('div');
  d.style.cssText = `position:absolute;left:${it.x}px;top:${it.y}px;width:${it.w}px;height:${it.h}px;outline:3px solid #e11d48;z-index:2147483647;pointer-events:none;`;
  const l = document.createElement('span'); l.textContent = it.n;
  l.style.cssText = 'position:absolute;left:-3px;top:-18px;background:#e11d48;color:#fff;font:700 12px sans-serif;padding:1px 5px;';
  d.appendChild(l); document.body.appendChild(d); }); }'''


def to_url(source: str) -> str:
    if source.startswith(("http://", "https://")):
        return source
    return Path(source).resolve().as_uri()


def load_page(page, source: str) -> dict:
    try:
        page.goto(
            to_url(source),
            wait_until="domcontentloaded",
            timeout=60000,
        )

        # Give the page a little time to render
        page.wait_for_timeout(3000)
        return page.evaluate(EXTRACT_JS)

    except PlaywrightTimeoutError:
        raise RuntimeError(
            "The website took too long to load. "
            "Please check the URL or try another website."
        ) from None

def get_bbox(page, element_id):
    return page.evaluate(BBOX_JS, element_id)


def annotate(page, issues) -> bytes:
    items = [{"n": i.number, **i.bbox} for i in issues
             if i.bbox and i.bbox["w"] > 0 and i.status == "fail"]
    page.evaluate(OVERLAY_JS, items)
    return page.screenshot(full_page=True)