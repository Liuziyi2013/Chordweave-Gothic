# -*- coding: utf-8 -*-
"""Verify, package and document Chordweave v1.300 after build1300.py."""
import io
import json
import os
import zipfile
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.pens.areaPen import AreaPen

WORK = r'C:\Users\Administrator\Documents\cw-superset'
REPO = r'C:\Users\Administrator\Documents\cw-publish\chordweave'
STATIC = os.path.join(REPO, 'fonts', 'static')
DL = r'C:\Users\Administrator\Downloads'
FAMS = [('Chordweave', 'Chordweave', 'Chordweave-VF.ttf'),
        ('Chordweave SC', 'ChordweaveSC', 'ChordweaveSC-VF.ttf'),
        ('Chordweave TC', 'ChordweaveTC', 'ChordweaveTC-VF.ttf'),
        ('Chordweave JP', 'ChordweaveJP', 'ChordweaveJP-VF.ttf')]
WEIGHTS = [(100, 'Thin'), (200, 'ExtraLight'), (300, 'Light'), (400, 'Regular'),
           (500, 'Medium'), (700, 'Bold'), (900, 'Black')]

out = []


def log(s):
    print(s, flush=True)
    out.append(s)


def setname(n, nid, val):
    n.setName(val, nid, 3, 1, 0x409)
    n.setName(val, nid, 1, 0, 0)


# 1. Bold legacy naming: family + Bold, not "Chordweave Bold" + Regular.
for family, stem, vf in FAMS:
    p = os.path.join(STATIC, stem + '-Bold.ttf')
    f = TTFont(p)
    setname(f['name'], 1, family)
    setname(f['name'], 2, 'Bold')
    f.save(p)
    f.close()
log('bold legacy names fixed')

# 2. Verify every static: weight metadata, cmap parity, real outlines.
report = json.load(io.open(os.path.join(WORK, 'report1300.json'), encoding='utf-8'))
for family, stem, vf in FAMS:
    base = TTFont(os.path.join(REPO, 'fonts', vf))
    basecmap = set(base.getBestCmap())
    base.close()
    areas = []
    for w, style in WEIGHTS:
        p = os.path.join(STATIC, '%s-%s.ttf' % (stem, style))
        f = TTFont(p)
        cmap = f.getBestCmap()
        missing = len(basecmap - set(cmap))
        gs = f.getGlyphSet()
        gname = cmap.get(0x6C38) or cmap.get(0x9ED1)
        pen = AreaPen(gs)
        gs[gname].draw(pen)
        area = abs(pen.value)
        areas.append((w, round(area, 1)))
        assert f['OS/2'].usWeightClass == w, (p, f['OS/2'].usWeightClass)
        assert 'fvar' not in f
        assert missing == 0, (p, missing)
        assert area > 0
        f.close()
    mono = all(areas[i][1] <= areas[i + 1][1] for i in range(len(areas) - 1))
    log('%s areas=%s monotonic=%s' % (stem, areas, mono))

# 3. Overlap removal idempotency on a glyph subset (Thin/Regular/Black).
for family, stem, vf in FAMS:
    for style in ('Thin', 'Regular', 'Black'):
        p = os.path.join(STATIC, '%s-%s.ttf' % (stem, style))
        f = TTFont(p)
        cmap = f.getBestCmap()
        cps = sorted(cmap)
        sample = [c for c in cps if 0x4E00 <= c <= 0x9FFF][::37][:120]
        sample += [c for c in cps if c < 0x2500][:40]
        names = [cmap[c] for c in sample if c in cmap]
        glyf = f['glyf']
        before = {n: glyf[n].compile(glyf) for n in names}
        removeOverlaps(f, glyphNames=names, removeHinting=False, ignoreErrors=False)
        diff = [n for n in names if glyf[n].compile(glyf) != before[n]]
        log('idempotency %s-%s sampled=%d changed=%d' % (stem, style, len(names), len(diff)))
        f.close()

# 4. Per-family zip of the seven statics.
zips = []
for family, stem, vf in FAMS:
    zpath = os.path.join(DL, '%s-static-v1.300.zip' % stem)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for w, style in WEIGHTS:
            fn = '%s-%s.ttf' % (stem, style)
            z.write(os.path.join(STATIC, fn), arcname=fn)
    zips.append(zpath)
    log('zip %s %d' % (os.path.basename(zpath), os.path.getsize(zpath)))

# 5. Sample image: four families x seven weights.
from PIL import Image, ImageDraw, ImageFont
TEXT = {'Chordweave': '织弦黑体 永 黑 龙 真实 123',
        'ChordweaveSC': '织弦黑体 永 黑 龙 真实 123',
        'ChordweaveTC': '織弦黑體 永 龍 真實 123',
        'ChordweaveJP': '黒体 永 あア 龍 真実 123'}
W = 1500
ROW = 74
BLOCK = ROW * 7 + 92
img = Image.new('RGB', (W, BLOCK * 4 + 40), 'white')
d = ImageDraw.Draw(img)
y = 24
for family, stem, vf in FAMS:
    d.text((36, y), '%s  |  v1.300  |  Thin 100 - Black 900' % family, fill='black')
    y += 44
    for w, style in WEIGHTS:
        fp = os.path.join(STATIC, '%s-%s.ttf' % (stem, style))
        ft = ImageFont.truetype(fp, 46)
        d.text((36, y), '%s %d' % (style, w), fill=(120, 120, 120))
        d.text((330, y - 6), TEXT[stem], font=ft, fill='black')
        y += ROW
    y += 48
sp = os.path.join(REPO, 'docs', 'Chordweave-weights-v1.300.png')
img.save(sp)
log('sample %s %d' % (sp, os.path.getsize(sp)))
img.save(os.path.join(WORK, 'weights1300.png'))

# 6. README / CHANGELOG.
sec = io.open(os.path.join(WORK, 'readme1300.md'), encoding='utf-8').read()
rp = os.path.join(REPO, 'README.md')
rd = io.open(rp, encoding='utf-8').read()
if 'v1.300' not in rd:
    lines = rd.split('\n')
    i = 1
    while i < len(lines) and not lines[i].startswith('## '):
        i += 1
    rd = '\n'.join(lines[:i]) + '\n' + sec + '\n' + '\n'.join(lines[i:])
    io.open(rp, 'w', encoding='utf-8').write(rd)
    log('README updated %d' % len(rd.encode('utf-8')))
ce = io.open(os.path.join(WORK, 'changelog1300.md'), encoding='utf-8').read()
cp = os.path.join(REPO, 'CHANGELOG.md')
cd = io.open(cp, encoding='utf-8').read()
if '[1.300]' not in cd:
    lines = cd.split('\n')
    i = 0
    while i < len(lines) and not lines[i].startswith('## ['):
        i += 1
    cd = '\n'.join(lines[:i]) + '\n' + ce + '\n' + '\n'.join(lines[i:])
    io.open(cp, 'w', encoding='utf-8').write(cd)
    log('CHANGELOG updated %d' % len(cd.encode('utf-8')))

io.open(os.path.join(WORK, 'finalize1300.txt'), 'w', encoding='utf-8').write('\n'.join(out))
log('DONE')
