"""Bundle the same WebGL viewer as a standalone HTML, without the media library."""
import base64
import html
import json
import re
from offline import ROOT, SITE, PACKS, manifest, decode

DEST = ROOT / 'output/HUST-3D.html'


def text(name):
    return (SITE / name).read_text(encoding='utf8')


def base64file(name, mime):
    return f'data:{mime};base64,' + base64.b64encode((SITE / name).read_bytes()).decode()


def icons(source):
    return re.sub(r'hust-seal\.svg|hust-name\.svg|locator\.svg',
                  lambda m: base64file(m[0], 'image/svg+xml'), source)


def credits():
    page = re.sub(r'<nav>.*?</nav>|<script[^>]*>.*?</script>', '', text('credits.html'), flags=re.S)
    page = page.replace('href="gallery.html"', 'href="#"').replace('回到影像馆 ↗', '返回页首')
    page = page.replace('href="vendor/THREE-LICENSE.txt"', 'href="#mit"')
    license = html.escape(text('vendor/THREE-LICENSE.txt'))
    page = page.replace('</main>', '<pre id="mit" style="white-space:pre-wrap">' + license + '</pre></main>')
    return base64.b64encode(icons(page).encode()).decode()


def build():
    pictures = {p.stem:base64file('assets/' + p.name, 'image/webp') for p in sorted((SITE / 'assets').glob('*.webp'))}
    doc = text('index.html').replace('<link rel="stylesheet" href="style.css">', '<style>'+text('style.css')+'</style>')
    doc = icons(re.sub(r'<link rel="preload"[^>]*>', '', doc)).replace('assets/cover.webp', pictures['cover'])
    doc = doc.replace('<script src="publication.js"></script>', '')
    doc = doc.replace('href="credits.html"', 'id="embeddedCredits"')
    doc = re.sub(r'<a[^>]+href="(?:gallery\.html|\.\./output/pdf/HUST-Plan\.pdf)"[^>]*>[^<]*</a>', '', doc)
    head, tail = doc.split('<script defer src="vendor/campus.js"></script>')
    script = text('vendor/campus.js').replace('</script', '<\\/script')
    DEST.parent.mkdir(exist_ok=True)
    stage = DEST.with_suffix('.html.partial')
    with stage.open('wb') as f:
        f.write(head.encode())
        f.write(b'<script>window.PACKS={};window.PICS=' + json.dumps(pictures).encode() +
                b';window.receiveCampusAsset=(k,v)=>window.PACKS[k]=v;</script>\n')
        for name, meta in manifest().items():
            data = (PACKS / (name+'.js')).read_bytes()
            decode(name, meta, data)
            f.write(b'<script>' + data + b'</script>\n')
        f.write(('''<script>
document.getElementById("embeddedCredits").href=URL.createObjectURL(
  new Blob([Uint8Array.from(atob("''' + credits() + '''"),c=>c.charCodeAt(0))],{type:"text/html;charset=utf-8"}));
</script><script>''' + script + '</script>' + tail).encode())
    stage.replace(DEST)
    print('Portable HTML', DEST.stat().st_size, 'bytes')


if __name__ == '__main__':
    build()
