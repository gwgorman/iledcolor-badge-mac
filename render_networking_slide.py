#!/usr/bin/env python3
"""SrIT → Greg → two-line tagline, with upward page transitions."""
import argparse
import json
from pathlib import Path
from render import blank, dot, rows, tall_text
from render_networking import logo, png

# Compact mixed-case glyphs, with full wording and punctuation retained.
GLYPHS = {
 'S':['011','100','010','001','110'],
 'T':['111','010','010','010','010'],
 'L':['100','100','100','100','111'],
 'm':['00000','11010','10101','10101','10101'],
 'a':['000','011','101','101','011'],
 'r':['000','110','101','100','100'],
 't':['010','111','010','010','011'],
 'e':['000','010','101','110','011'],
 'c':['000','011','100','100','011'],
 'h':['100','100','110','101','101'],
 'i':['1','0','1','1','1'],
 'v':['000','101','101','101','010'],
 'n':['000','110','101','101','101'],
 'g':['000','011','101','011','110'],
 '.':['0','0','0','0','1'],
 ' ':['000']*5,
}


def line(f, phrase, y):
    width=sum(len(GLYPHS[c][0])+1 for c in phrase)-1
    if width>48: raise ValueError(f'Text exceeds badge width: {phrase}')
    x=(48-width)//2
    for c in phrase:
        glyph=GLYPHS[c]
        for yy,row in enumerate(glyph):
            for xx,value in enumerate(row):
                if value=='1': dot(f,x+xx,y+yy)
        x+=len(glyph[0])+1


def tagline():
    f=blank()
    line(f,'Smart Tech.',0)
    line(f,'Smart Living.',6)
    return f


def slide_up(current, following, offset):
    assert 1<=offset<=12
    return [current[y+offset][:] if y+offset<12 else following[y+offset-12][:] for y in range(12)]


def animation():
    pages=[logo(),tall_text('Greg',wide=True),tagline()]
    frames=[]
    for i,hold in enumerate([40,60,50]):
        frames.extend([rows(pages[i])]*hold)
        frames.extend(rows(slide_up(pages[i],pages[(i+1)%3],offset)) for offset in range(1,13))
    assert len(frames)==186
    assert all(len(f)==12 and all(len(r)==48 and set(r)<={'0','1'} for r in f) for f in frames)
    for i in range(3): assert slide_up(pages[i],pages[(i+1)%3],12)==pages[(i+1)%3]
    return pages,frames


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--preview',type=Path)
    a=p.parse_args()
    pages,frames=animation()
    a.out.write_text(json.dumps(dict(width=48,height=12,frameMs=100,packing='column16',frames=frames)))
    if a.preview: png(a.preview,pages)
    print(f'Wrote {a.out}: 186 frames, requested 18.6s loop; 1.2s upward transitions.')


if __name__=='__main__': main()
