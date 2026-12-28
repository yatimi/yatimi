"""Generate the README's vector art locally. No network or publishing."""
from pathlib import Path
import math
import random
from xml.etree import ElementTree
from html import escape

AQUA = '#81e5df'
SILVER = '#c2d0d1'
FONT = "Helvetica Neue,Arial,sans-serif"
WHITE = '#f6f7f6'
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/carbon'


def gradient(name, colors, direction=''):
    stops = ''.join(f'<stop offset="{offset}" stop-color="#{rgb}"/>' for offset, rgb in colors)
    return f'<linearGradient id="{name}" {direction}>{stops}</linearGradient>'


VERTICAL = 'x2="0" y2="1"'
DIAGONAL = 'x2=".83" y2=".6"'
COMMON = ''.join([
    gradient('silver', [(0,'9ca4ab'),(.22,'e8f0f3'),(.48,'fffffc'),(.83,'dbe1e3'),(1,'acbabe')], VERTICAL),
    gradient('metal', [(0,'252c32'),(.14,'c9d1d2'),(.24,'687073'),(.4,'eef4f7'),(.49,'ffffff'),(.66,'82898d'),(.75,'43494c'),(1,'d9e3e3')], DIAGONAL),
    gradient('edge', [(0,'677679'),(.22,'f3f8f7'),(.45,'495458'),(.69,'20282d'),(1,'9ca9aa')],DIAGONAL),
    gradient('aqua', [(0,'257b7a'),(.29,'b5fff8'),(.48,'7ee4db'),(.8,'3bb2af'),(1,'19565c')],DIAGONAL),
    gradient('ribbon', [(0,'155c63'),(.27,'58d8d0'),(.43,'c7fff9'),(.59,'4fcac3'),(.82,'1b696a'),(1,'0e181a')],'x2=".98" y2=".24"'),
    gradient('fiber', [(0,'181b1e'),(.48,'b7c1c5'),(1,'0d1214')]),
    gradient('ink', [(0,'3d4549'),(.23,'191f22'),(.6,'0b1014'),(.9,'262f33'),(1,'12181b')],DIAGONAL),
    '''<pattern id="twill" width="12" height="12" patternTransform="rotate(32)" patternUnits="userSpaceOnUse">
<path d="M0 0h6v6H0zM6 6h6v6H6z" fill="url(#fiber)"/></pattern>
<radialGradient id="glow"><stop stop-color="#72eae7" stop-opacity=".55"/><stop offset="1" stop-color="#65e1d8" stop-opacity="0"/></radialGradient>
<radialGradient id="sky" cx="47%" cy="37%" r="76%"><stop stop-color="#0a0c0e"/><stop offset=".58" stop-color="#111518"/><stop offset="1" stop-color="#060809"/></radialGradient>
<style>@media (prefers-reduced-motion:no-preference){.spark{animation:shine 5s ease-in-out infinite alternate}@keyframes shine{from{opacity:.40}to{opacity:1}}}</style>'''
])


def start(w, h, title, radius=18):
    return [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<defs>{COMMON}<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="100%" height="100%" fill="url(#sky)"/>
<rect width="100%" height="100%" fill="url(#twill)" opacity=".078"/>''']


def save(name, parts):
    svg = '\n'.join(parts) + '\n</g></svg>\n'
    ElementTree.fromstring(svg)
    path = OUT / (name + '.svg')
    path.write_text(svg, encoding='utf-8')


def text(x, y, string, size, color=WHITE, spacing=0, font=FONT, anchor="start", weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{spacing}" fill="{color}">{escape(string)}</text>')


def spark(x,y,r,release=False):
    return (f'<g transform="translate({x} {y}) scale({r:.2f})"><circle r="4.3" fill="url(#glow)" opacity=".72"/>'
            f'<path class="spark" fill="{AQUA if release else WHITE}" style="animation-delay:-{int(x)%5}s" '
            'd="M0 -1.6 Q.1 -.13 1.28 0 Q.1 .1 0 1.6 Q-.1 .1 -1.28 0 Q-.1 -.13 0 -1.6"/>'
            '<circle r=".24" fill="white"/></g>')


def header(data, mobile):
    w,h = (540,303) if mobile else (1080,330)
    center = w//2
    parts = start(w,h,'Artem Zabihailo — Senior iOS Engineer · Fintech and consumer apps')
    add=parts.append
    rng=random.Random(2019)
    for _ in range(178 if mobile else 267):
        x,y=rng.randrange(w),rng.randrange(h)
        if abs(x-center)<(224 if mobile else 312) and 26<y<h-32:
            continue
        add(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.5,.65,.95,1.15])}" fill="#d7fafd" opacity="{rng.uniform(.24,.83):.2f}"/>')
    for side in (1,-1):
        offset = 0 if side==1 else w
        sx,sy=(.56,.54) if mobile else (1,1)
        add(f'<g transform="translate({offset} {h}) scale({side*sx} {sy})">')
        for i in range(43):
            t=i/42
            path=(f'M-12 {-254+260*t:.1f} '
                  f'C{85+52*t:.1f} {-245+390*t:.1f} {103+75*t:.1f} {29-221*t:.1f} 423 {13+66*t:.1f}')
            add(f'<path d="{path}" fill="none" stroke="url(#ribbon)" stroke-width="{2.1 if i==0 else .97}" opacity="{.96-.82*t:.2f}"/>')
        add('</g>')
    # Each half has five rows of three stars. Day 1 is at top left.
    peak = max(data['days'].values()) or 1
    for i,(day,commits) in enumerate(sorted(data['days'].items())):
        row,col=divmod(i%15,3)
        if mobile:
            x,y=[(40,47),(79,24),(25,87),(118,74),(181,20),
                 (36,164),(69,199),(33,232),(89,217),(205,222),
                 (59,272),(106,259),(147,278),(217,283),(181,291)][i%15]
        else:
            x=65+77*col+17*row+rng.randint(-15,15)
            y=34+54*row+rng.randint(-15,15)
        if i>=15:
            x=w-x
            y+=5 if mobile else 9
        strength=math.sqrt(commits/peak)
        release=day in data['release_days']
        add(f'<g id="day-{i+1}">')
        if commits or release:
            add(spark(x,y,3.8+3.1*strength,release))
            if release:
                add(f'<circle cx="{x}" cy="{y}" r="10" fill="none" stroke="{AQUA}" stroke-width=".9" opacity=".8"/>')
        else:
            add(f'<circle cx="{x}" cy="{y}" r="1.55" fill="#abeae6" opacity=".45"/>')
        add('</g>')
    rule=118 if mobile else 193
    add(f'<path d="M{center-rule} 48H{center-77}M{center+77} 48H{center+rule}" stroke="{AQUA}" opacity=".72"/>')
    for y,size,spacing,color,font,string in [
        (54,18,5,AQUA,FONT,'YATIMI'),
        (140 if mobile else 157,58 if mobile else 84,-1.7,'url(#silver)','Georgia,Times New Roman,serif','Artem Zabihailo'),
        (190 if mobile else 211,27 if mobile else 30,.7,AQUA,FONT,'Senior iOS Engineer'),
        (h-46,17 if mobile else 18,1.3 if mobile else 2.5,SILVER,FONT,'FINTECH   /   CONSUMER APPS')]:
        add(text(center,y,string,size,color,spacing,font,"middle"))
    save("starlight"+("-mobile" if mobile else ""),parts)


def avatar():
    parts=start(512,512,'Artem Zabihailo · AZ',0)
    parts.append('''<circle cx="256" cy="256" r="248" fill="none" stroke="#131a1c" stroke-width="16"/>
<circle cx="256" cy="256" r="231" fill="none" stroke="url(#edge)" stroke-width="2.5"/>
<circle cx="256" cy="256" r="221" fill="none" stroke="#81e5df" stroke-opacity=".65" stroke-width="1.5"/>
<ellipse cx="252" cy="414" rx="208" ry="80" fill="url(#glow)" opacity=".16"/>
<path d="M123 332H91v-6h13q11 0 19-17l89-191h8l94 192q8 16 22 16h10v6h-99v-6h15q14 0 8-14l-21-46h-93l-20 45q-6 15 9 15h13v6Zm37-76h84l-42-92Z" fill="url(#silver)" fill-rule="evenodd"/>
<path d="M255 161H417L265 365h94q30 0 46-38h6l-12 49H206l151-204h-97Z" fill="url(#aqua)" stroke="#0a1012" stroke-width="5.5" stroke-linejoin="round" paint-order="stroke"/>
<path d="M196 413H316" stroke="url(#edge)" stroke-width="2"/>''')
    parts.append(spark(256,413,8))
    save('az',parts)

# Symbols share a 200 x 180 drawing area and a common light direction.
PEEL = '''<g transform="rotate(-9 100 90)">
<rect x="26" y="21" width="146" height="146" rx="33" fill="#030609"/>
<rect x="25" y="16" width="146" height="146" rx="34" fill="url(#aqua)" stroke="#bdfaef" stroke-width="1"/>
<path d="M25 128V50Q25 16 59 16H137Q171 16 171 50V59Q162 90 132 124Q98 159 72 162H59Q25 162 25 128Z" fill="#113535" opacity=".46" transform="translate(0 3)"/>
<path id="foil" d="M25 128V50Q25 16 59 16H137Q171 16 171 50V59Q152 83 126 116T65 162H59Q25 162 25 128Z" fill="url(#ink)" stroke="url(#edge)" stroke-width="2"/>
<path d="M25 128V50Q25 16 59 16H137Q171 16 171 50V59L65 162H59Q25 162 25 128Z" fill="url(#twill)" opacity=".18"/>
<path d="M79 44C82 68 87 76 111 79C86 82 82 89 79 114C76 89 70 82 46 79C71 76 76 68 79 44Z" fill="url(#aqua)"/>
<path d="M109 38Q110 50 121 51Q110 52 109 64Q108 52 97 51Q108 50 109 38" fill="#f3fbfb"/>
<path d="M65 162C93 159 155 94 171 59C158 80 114 64 92 90C72 112 86 149 65 162Z" fill="url(#metal)" stroke="#cbd2d5" stroke-width="1"/>
<path d="M65 162Q112 134 171 59" stroke="#faffff" stroke-width=".7" fill="none"/></g>'''

CLIPBOARD = '''<g transform="rotate(-10 100 90)">
<rect x="36" y="20" width="104" height="126" rx="19" fill="url(#ink)" stroke="url(#metal)" stroke-width="2.8"/>
<rect x="49" y="31" width="104" height="126" rx="19" fill="#11171b" stroke="#698080" stroke-width="1.5"/>
<rect x="64" y="41" width="104" height="126" rx="20" fill="url(#ink)" stroke="url(#aqua)" stroke-width="3"/>
<rect x="64" y="41" width="104" height="126" rx="20" fill="url(#twill)" opacity=".1"/>
<path d="M93 48V39Q93 34 100 34H106A10 10 0 0 1 126 34H133Q139 34 139 39V48Q139 53 133 53H99Q93 53 93 48Z" fill="url(#metal)"/>
<circle cx="116" cy="33" r="3" fill="#0b1415"/>
<path d="M84 82H141M84 97H124" stroke="#d3e2e4" stroke-width="4" stroke-linecap="round"/>
<path d="M84 130H144M143 122V138" stroke="#81e5df" stroke-width="4" stroke-linecap="round" />
<circle cx="86" cy="130" r="5" fill="#a2fff5"/></g>'''


def column(x,y,w,depth,h,bright):
    right, left, top = (('#1b686d','#49b2ac','url(#aqua)') if bright else
                        ('#141b20','#303c42','url(#edge)'))
    return f'''<g transform="translate({x} {y})">
    <path d="M{-w} 0l{w} {depth}v{-h}l{-w} {-depth}Z" fill="{left}"/>
    <path d="M{w} 0l{-w} {depth}v{-h}l{w} {-depth}Z" fill="{right}"/>
    <path d="M{-w} {-h}l{w} {-depth} {w} {depth} {-w} {depth}Z" fill="{top}" stroke="{'#bbfff9' if bright else '#535e64'}" stroke-width=".75"/>
    <path d="M0 {depth-h}v{h}" stroke="#d4ffff" opacity=".32"/></g>'''


def graph():
    art = ['<path d="M-2 137L90 106L202 133L112 168Z" fill="#0b1014" stroke="#55666c"/>']
    for i,high in enumerate([41,80,54,112]):
        art.append(column(40+40*i,141-5*i,17,7,high,i in (1,3)))
    art.append('<path d="M0 128C52 126 54 74 97 96S145 81 192 55" stroke="url(#aqua)" fill="none" stroke-width="3" stroke-linecap="round"/>')
    art.append('<circle cx="192" cy="55" r="4" fill="#c2fffa"/>')
    return ''.join(art)


PROJECTS = [
    ('unveil','UnveilKit', 'Scratch cards, peelable stickers and spoilers for SwiftUI.', 'Scratch, peel and tap to reveal.', PEEL),
    ('finai','FinAI', 'Import bank statements from CSV and track spending by currency.', 'Track spending from bank CSVs.', graph()),
    ('pasteboard','ProtectedPasteboard', 'Control what gets copied, where it goes and when it expires.', 'Set rules for the iOS clipboard.', CLIPBOARD)
]


def card(info, mobile):
    slug,name,desc,short,art=info
    w,h=(540,184) if mobile else (1080,190)
    parts=start(w,h,name+' — '+desc)
    x=26 if mobile else 42
    cx,cy=(449,75) if mobile else (919,95)
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{140 if mobile else 295}" ry="153" fill="url(#glow)" opacity=".24"/>')
    # A thin, low-contrast engraving connects the illustration to the profile header.
    parts.append(f'<g transform="translate({cx} {cy}) scale({.6 if mobile else 1})">')
    for i in range(23):
        t=i/22
        parts.append(f'<path d="M-244 112C-141 {110-140*t:.1f} -35 {45+220*t:.1f} 231 {-160+176*t:.1f}" fill="none" stroke="url(#ribbon)" opacity="{.26-.16*t:.2f}" stroke-width="1"/>')
    parts.append('</g>')
    scale=.71 if mobile else .96
    parts.append(f'<g transform="translate({cx-100*scale:.1f} {cy-90*scale:.1f}) scale({scale})">{art}</g>')
    parts.append(f'<path d="M{x} {39 if mobile else 34}h47" stroke="{AQUA}" stroke-width="3" stroke-linecap="round"/>')
    size=(32 if slug=='pasteboard' else 43) if mobile else 51
    parts.append(text(x-2,99 if mobile else 101,name,size,WHITE,-.9,weight=600))
    parts.append(text(x,149 if mobile else 149,short if mobile else desc,23 if mobile else 24,SILVER))
    save(slug+('-mobile' if mobile else ''),parts)


def generate(data):
    OUT.mkdir(exist_ok=True,parents=True)
    for mobile in [False, True]:
        header(data, mobile)
        for project in PROJECTS:
            card(project,mobile)
    avatar()
