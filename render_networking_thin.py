#!/usr/bin/env python3
"""Thin-line side-by-side SrIT/Greg concept; original tagline unchanged."""
import argparse
import json
from pathlib import Path
from render import blank, dot, rows, tall_text
from render_networking import png
from render_networking_slide import tagline, slide_up


def identity():
    f=blank()
    # 18-pixel logo + three-pixel gap + 21-pixel name; centered as a unit.
    left=3
    for x in range(18): dot(f,left+x,round(abs(x-8.5)*3/8.5))
    for x,y in [(7,2),(9,2),(7,4),(9,4)]: dot(f,left+x,y)
    glyphs=[
        (1,5,['011','100','100','010','001','001','110']),
        (5,7,['110','101','100','100','100']),
        (9,5,['1']*7),
        (11,5,['111','010','010','010','010','010','010']),
    ]
    for x,y,glyph in glyphs:
        for yy,row in enumerate(glyph):
            for xx,value in enumerate(row):
                if value=='1': dot(f,left+x+xx,y+yy)
    name=tall_text('Greg',wide=False,x=24)
    for y in range(12):
        for x in range(48): f[y][x]|=name[y][x]
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--preview',type=Path)
    a=p.parse_args()
    title,tag=identity(),tagline()
    frames=[rows(title)]*70
    frames.extend(rows(slide_up(title,tag,i)) for i in range(1,13))
    frames.extend([rows(tag)]*50)
    frames.extend(rows(slide_up(tag,title,i)) for i in range(1,13))
    assert all(len(f)==12 and all(len(r)==48 and set(r)<={'0','1'} for r in f) for f in frames)
    a.out.write_text(json.dumps(dict(width=48,height=12,frameMs=100,packing='column16',frames=frames)))
    if a.preview: png(a.preview,[title,tag])
    print(f'Wrote {a.out}: side-by-side SrIT/Greg concept; tagline unchanged. Not uploaded.')


if __name__=='__main__': main()
