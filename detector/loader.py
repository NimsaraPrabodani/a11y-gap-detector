import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import Error as PlaywrightError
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

MAX_SHOT_HEIGHT = 12000     # px; taller pages are clipped so the PDF/UI stay usable


def is_url(source: str) -> bool:
    return source.startswith(("http://", "https://"))


def to_url(source: str) -> str:
    return source if is_url(source) else Path(source).resolve().as_uri()


def check_public_url(url: str) -> None:
    """Refuse localhost / private-network targets (SSRF guard for a hosted app).

    Note: this checks the address the host name resolves to now; it does not
    stop a public site from redirecting to a private address afterwards.
    """
    host = urlparse(url).hostname
    if not host:
        raise RuntimeError("That does not look like a valid URL.")
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise RuntimeError(f"Could not resolve '{host}'. Check the address.") from None
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise RuntimeError("Scanning local or private network addresses is not allowed.")


def load_page(page, source: str) -> dict:
    try:
        page.goto(to_url(source), wait_until="domcontentloaded", timeout=60000)
        try:    # let scripts/fonts settle, but never fail just because a site keeps polling
            page.wait_for_load_state("networkidle", timeout=8000)
        except PlaywrightTimeoutError:
            pass
        page.wait_for_timeout(500)
        return page.evaluate(EXTRACT_JS)
    except PlaywrightTimeoutError:
        raise RuntimeError("The website took too long to load. "
                           "Please check the URL or try another website.") from None
    except PlaywrightError as e:
        raise RuntimeError(f"Could not open the page: {str(e).splitlines()[0]}") from None


def get_bbox(page, element_id):
    return page.evaluate(BBOX_JS, element_id)


def annotate(page, issues) -> bytes:
    items = [{"n": i.number, **i.bbox} for i in issues
             if i.bbox and i.bbox["w"] > 0 and i.status == "fail"]
    page.evaluate(OVERLAY_JS, items)
    height = page.evaluate("Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)")
    if height > MAX_SHOT_HEIGHT:
        return page.screenshot(full_page=True, clip={"x": 0, "y": 0, "width": 1280, "height": MAX_SHOT_HEIGHT})
    return page.screenshot(full_page=True)
