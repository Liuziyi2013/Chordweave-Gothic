# -*- coding: utf-8 -*-
"""Chordweave v1.300: five static weights per family, overlaps removed.

Sarasa Gothic / 更纱黑体 ships named weights (ExtraLight/Light/Regular/Medium/
Bold plus heavier cuts). We take the five weights the user asked for and keep
the variable font alongside them. Statics are instantiated from the verified
v1.200 variable fonts, then pathops removeOverlaps() is applied so WPS gradient
fills stop punching holes where strokes cross.
"""
import io
import json
import os
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

REPO = r'C:\Users\Administrator\Documents\cw-publish\chordweave'
SRC = os.path.join(REPO, 'fonts')
OUT = os.path.join(SRC, 'static')
REPORT = r'C:\Users\Administrator\Documents\cw-superset\report1300.json'

WEIGHTS = [(100, 'Thin'), (200, 'ExtraLight'), (300, 'Light'), (400, 'Regular'),
           (500, 'Medium'), (700, 'Bold'), (900, 'Black')]
FAMILIES = [
    ('Chordweave-VF.ttf', 'Chordweave', 'Chordweave'),
    ('ChordweaveSC-VF.ttf', 'Chordweave SC', 'ChordweaveSC'),
    ('ChordweaveTC-VF.ttf', 'Chordweave TC', 'ChordweaveTC'),
    ('ChordweaveJP-VF.ttf', 'Chordweave JP', 'ChordweaveJP'),
]


def nval(name, nid):
    for lang in (0x409, 0x804):
        r = name.getDebugName(nid)
        break
    return name.getDebugName(nid)


def setname(name, nid, val):
    name.setName(val, nid, 3, 1, 0x409)
    name.setName(val, nid, 1, 0, 0)


def main():
    os.makedirs(OUT, exist_ok=True)
    report = []
    for srcname, family, stem in FAMILIES:
        srcpath = os.path.join(SRC, srcname)
        base = TTFont(srcpath)
        srccmap = set(base.getBestCmap())
        base.close()
        for weight, style in WEIGHTS:
            dst = os.path.join(OUT, '%s-%s.ttf' % (stem, style))
            f = TTFont(srcpath)
            if 'fvar' in f:
                from fontTools.varLib.instancer import instantiateVariableFont
                instantiateVariableFont(f, {'wght': weight}, inplace=True)
            n = f['name']
            setname(n, 1, family if style == 'Regular' else family + ' ' + style)
            setname(n, 2, 'Regular' if style == 'Regular' else 'Regular')
            setname(n, 3, '%s-%s;1.300' % (stem, style))
            setname(n, 4, '%s %s' % (family, style))
            setname(n, 6, '%s-%s' % (stem, style))
            setname(n, 16, family)
            setname(n, 17, style)
            f['head'].macStyle = 1 if weight == 700 else 0
            f['OS/2'].usWeightClass = weight
            f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~0x21) | (0x40 if weight == 400 else 0) | (0x20 if weight == 700 else 0)
            changed = removeOverlaps(f, removeHinting=True, ignoreErrors=False)
            f.save(dst)
            g = TTFont(dst)
            missing = sorted(srccmap - set(g.getBestCmap()))
            entry = {
                'file': os.path.basename(dst),
                'family': family,
                'style': style,
                'weight': g['OS/2'].usWeightClass,
                'bytes': os.path.getsize(dst),
                'glyphs': len(g.getGlyphOrder()),
                'missing_cmap': len(missing),
                'has_fvar': 'fvar' in g,
                'deoverlapped_glyphs': (len(changed) if changed is not None else -1),
                'ps': nval(g['name'], 6),
                'fullname': nval(g['name'], 4),
            }
            report.append(entry)
            print(json.dumps(entry, ensure_ascii=False), flush=True)
            g.close()
    with io.open(REPORT, 'w', encoding='utf-8') as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
