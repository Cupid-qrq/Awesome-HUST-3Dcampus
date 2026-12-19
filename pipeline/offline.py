"""One gzip bundle per WebGL asset. Requires only Python's standard library.

Default: build from viewer/data. --restore recovers raw files for editing.
--import-html reads only the exact payloads listed in the scene manifest.
"""
import argparse
import base64
import gzip
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'viewer'
DATA = SITE / 'data'
PACKS = SITE / 'packs'
INDEX = SITE / 'scene.json'
TABLES = {'plants.bin', 'elev.bin', 'elev.json', 'catalog.json', 'walks.json', 'meshmetrics.json'}


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_suffix(path.suffix + '.partial')
    temp.write_bytes(data)
    temp.replace(path)


def manifest():
    rows = json.loads(INDEX.read_text(encoding='utf8'))
    if not TABLES.issubset(rows) or not all(re.fullmatch(r'[a-zA-Z0-9_]+\.(json|bin|hdr|glb)', k) for k in rows):
        raise ValueError('Invalid scene manifest')
    return rows


def prefix(name):
    return f'window.receiveCampusAsset("{name}","'.encode('ascii')


def decode(name, record, js):
    start = prefix(name)
    if digest(js) != record['pack'] or not js.startswith(start) or not js.endswith(b'");\n'):
        raise ValueError('Damaged or different version of ' + name)
    raw = gzip.decompress(base64.b64decode(js[len(start):-4], validate=True))
    if len(raw) != record['bytes'] or digest(raw) != record['sha256']:
        raise ValueError('Unpacked data mismatch: ' + name)
    return raw


def pack():
    inputs = sorted(p for p in DATA.iterdir() if p.name in TABLES or p.suffix in ('.hdr', '.glb'))
    if not TABLES.issubset(p.name for p in inputs) or len(inputs) < 29:
        raise RuntimeError('Incomplete viewer/data. Rebuild mesh and exchange, or run --restore.')
    index = {}
    for p in inputs:
        raw = p.read_bytes()
        b = prefix(p.name) + base64.b64encode(gzip.compress(raw, compresslevel=6, mtime=0)) + b'");\n'
        record = dict(bytes=len(raw), sha256=digest(raw), pack=digest(b))
        decode(p.name, record, b)
        write(PACKS / (p.name + '.js'), b)
        index[p.name] = record
    write(INDEX, (json.dumps(index, indent=2) + '\n').encode())
    print('Packed', len(index), 'assets')


def check(restore=False):
    rows = manifest()
    for name, record in rows.items():
        raw = decode(name, record, (PACKS / (name + '.js')).read_bytes())
        dest = DATA / name
        if dest.exists():
            if dest.read_bytes() != raw:
                raise RuntimeError('Unpacked file was modified: ' + name)
        elif restore:
            write(dest, raw)
    print('Restored' if restore else 'Verified', len(rows), 'assets')


def import_html(source):
    # Never evaluate an HTML document or copy scripts from it into the app.
    # Pin compressed AND decompressed digests to the checked-out scene version.
    rows = manifest()
    marker = b'<script>window.receiveCampusAsset("'
    found = set()
    with source.open('rb') as f:
        for line in f:
            if not line.startswith(marker):
                continue
            name = line[len(marker):].split(b'"', 1)[0].decode('ascii')
            if name not in rows or name in found:
                raise ValueError('Unexpected scene layer')
            packet = line[8:].removesuffix(b'</script>\n')
            decode(name, rows[name], packet)
            out = PACKS / (name + '.js')
            if out.exists() and digest(out.read_bytes()) != rows[name]['pack']:
                raise RuntimeError('Modified scene layer: ' + name)
            write(out, packet)
            found.add(name)
    if found != rows.keys():
        raise ValueError('Incomplete scene or portable file from another version')
    guide = SITE / 'publication.js'
    if not guide.exists():
        write(guide, b'window.CAMPUS_GUIDE=null;\n')
    print('Imported', len(found), 'verified layers')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--check', action='store_true')
    g.add_argument('--restore', action='store_true')
    g.add_argument('--import-html', type=Path)
    args = p.parse_args()
    if args.import_html:
        import_html(args.import_html)
    elif args.check or args.restore:
        check(args.restore)
    else:
        pack()
