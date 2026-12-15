"""Gerador de posts @concurseiroemateriais — modelo "caderno" (folha pautada + quadros desenhados à mão).
Uso: python3 gerar.py lote.json pasta_saida/
"""
import re, asyncio, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from icons import svg
from playwright.async_api import async_playwright

OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
FK = os.path.join(HERE, 'fonts') + '/'
D = json.load(open(sys.argv[1], encoding='utf-8'))

# categoria: (cor principal, cor clara da etiqueta, nome no cabeçalho)
COL = {
    'PT':   ('#2449b8', '#dbe6fb', 'Português'),
    'RLM':  ('#c95a12', '#fde3cf', 'Raciocínio Lógico'),
    'DIR':  ('#1f7a4c', '#d6efe1', 'Direito'),
    'DICA': ('#5b3fc4', '#e5defb', 'Dica de estudo'),
    'NEWS': ('#c0264f', '#fbd9e3', 'Notícia de concurso'),
    'INFO': ('#0f7f95', '#d3eef3', 'Informática'),
    'MAT':  ('#c95a12', '#fde3cf', 'Matemática'),
    'CT':   ('#1f7a4c', '#d6efe1', 'Conhecimentos Técnicos'),
    'IBGE': ('#0f7f95', '#d3eef3', 'IBGE Recenseador'),
}

def star(s, c):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 40 40"><path d="M20 4 L24 15 L36 15.5 L26.5 23 L30 35 L20 28 '
            f'L10 35 L13.5 23 L4 15.5 L16 15 Z" fill="none" stroke="{c}" stroke-width="2.6" stroke-linejoin="round"/></svg>')

def dash(c):
    return (f'<svg width="70" height="60" viewBox="0 0 70 60"><path d="M10 40 L34 10 M28 46 L60 30 M30 56 L62 54" '
            f'stroke="{c}" stroke-width="5" stroke-linecap="round" fill="none"/></svg>')

def md(s, ring=False):
    """**negrito**, {y:marca-texto}, [[destaque azul]]; em `ring=True`, {y:} vira círculo vermelho."""
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[\[(.+?)\]\]', r'<u>\1</u>', s)
    s = re.sub(r'\{y:(.+?)\}', r'<span class="ring">\1</span>' if ring else r'<span class="hl">\1</span>', s)
    return s

def hook(s):
    return re.sub(r'\{y:(.+?)\}', r'<em class="hl">\1</em>', s)

RADII = ['22px 30px 26px 34px / 30px 22px 34px 26px', '30px 22px 34px 24px / 24px 32px 22px 30px',
         '26px 34px 22px 30px / 32px 24px 30px 22px', '34px 24px 30px 22px / 22px 30px 26px 34px']
ROT = [-0.6, 0.5, 0.4, -0.5]

CSS = """
@font-face{font-family:Mali;font-weight:700;src:url(FK/mali-latin-700-normal.woff2)}
@font-face{font-family:Mali;font-weight:700;src:url(FK/mali-latin-ext-700-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:PH;src:url(FK/patrick-hand-latin-400-normal.woff2)}
@font-face{font-family:PH;src:url(FK/patrick-hand-latin-ext-400-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:Cav;font-weight:400;src:url(FK/caveat-latin-400-normal.woff2)}
@font-face{font-family:Cav;font-weight:700;src:url(FK/caveat-latin-700-normal.woff2)}
@font-face{font-family:Brush;src:url(FK/caveat-brush-latin-400-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#cdbfa8;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/><feColorMatrix values='0 0 0 0 .35  0 0 0 0 .28  0 0 0 0 .2  0 0 0 .18 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")}
.page{position:absolute;left:50px;top:46px;width:980px;height:1222px;transform:rotate(-0.8deg);background-color:#fdfcf7;
 background-image:linear-gradient(90deg,transparent 84px,#ec9a9a 84px,#ec9a9a 86px,transparent 86px),repeating-linear-gradient(transparent 0 46px,#d3dff0 46px 48px);
 box-shadow:0 2px 3px rgba(0,0,0,.12),0 24px 40px -12px rgba(60,40,10,.45);color:#1b1d27;font-family:PH}
#c{padding:34px 44px 0 116px}
.tape{position:absolute;width:190px;height:50px;background:rgba(238,214,150,.78);top:-18px;box-shadow:0 1px 2px rgba(0,0,0,.08)}
.date{font-family:Cav;font-size:34px;color:#7a86b8;text-align:right}
.tt{position:relative;margin-top:6px}
.bulb{position:absolute;left:-104px;top:4px;transform:rotate(-10deg)}
.dash{position:absolute;right:-10px;top:-6px}
h1{font-family:Mali;font-weight:700;font-size:86px;line-height:1.06;letter-spacing:-1px;padding-right:40px}
h1 em{font-style:normal;color:var(--c);white-space:nowrap}
.hl{position:relative;z-index:0}
.hl:before{content:"";position:absolute;z-index:-1;left:-10px;right:-12px;top:42%;bottom:2%;background:#ffd94a;opacity:.85;transform:rotate(-1.5deg) skewX(-8deg);border-radius:4px 14px 5px 12px}
.sub{font-size:36px;line-height:1.3;margin-top:14px;color:#2a2d3a}
.sub b{color:#1b1d27}
.ring{position:relative;white-space:nowrap}
.ring:after{content:"";position:absolute;left:-6px;right:-8px;top:-4px;bottom:-6px;border:3.5px solid #d23b3b;border-radius:52% 48% 50% 46%/60% 55% 48% 50%;transform:rotate(-3deg)}
.stat{display:flex;align-items:baseline;gap:20px;margin-top:10px}
.stat b{font-family:Mali;font-weight:700;font-size:130px;line-height:1;color:var(--c)}
.stat span{font-size:38px;line-height:1.15}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:26px 24px;margin-top:30px}
.grid.one{grid-template-columns:1fr}
.card{border:3.5px solid var(--c);background:rgba(255,255,255,.55);padding:16px 22px 20px}
.lab{display:inline-block;background:var(--l);color:var(--c);font-size:27px;padding:2px 14px;border-radius:12px 16px 10px 14px}
.w{font-family:Mali;font-weight:700;font-size:56px;line-height:1.12;margin-top:6px}
.d{font-size:30px;line-height:1.25;margin-top:6px;color:#2a2d3a}
.e{font-size:30px;line-height:1.35;margin-top:8px}
u{text-decoration:none;background:var(--c);color:#fff;padding:0 10px 2px;border-radius:10px 14px 9px 13px}
.rows{margin-top:26px;font-size:36px;line-height:48px;display:grid;grid-template-columns:auto 1fr;column-gap:34px}
.rows div{display:contents}
.rows b{font-family:Mali;font-weight:700;font-size:32px;color:var(--c)}
.ex{margin-top:24px;font-size:36px;line-height:1.35}
.ex div{padding-left:52px;position:relative;margin-top:6px}
.ex div:before{position:absolute;left:0;top:-4px;font-family:Brush;font-size:48px}
.ex .ok:before{content:"✓";color:#2f8f5b}.ex .no:before{content:"✗";color:#d23b3b}
.ex .no{color:#8a8fa3;text-decoration:line-through;text-decoration-color:#d23b3b;text-decoration-thickness:3px}
.enun{margin-top:28px;font-size:39px;line-height:1.32;border:3.5px solid var(--c);background:rgba(255,255,255,.6);padding:20px 28px 22px;border-radius:24px 32px 26px 30px/30px 24px 32px 26px;transform:rotate(-0.4deg)}
.alts{margin-top:24px;font-size:40px;line-height:1.2;display:grid;gap:12px}
.alts div{display:flex;gap:16px;align-items:baseline}
.alts b{font-family:Mali;font-weight:700;color:var(--c);font-size:36px;min-width:64px}
.bottom{display:flex;gap:26px;align-items:flex-start;margin-top:34px}
.rule{flex:1;position:relative;background:#ffe27a;border:3px solid #e1b838;border-radius:26px 34px 24px 30px/30px 24px 32px 26px;padding:52px 24px 20px 26px;font-size:31px;line-height:1.28;transform:rotate(-0.8deg);margin-left:6px}
.rule .tg{position:absolute;left:-14px;top:-16px;background:#1d2a66;color:#fff;font-family:Mali;font-weight:700;font-size:30px;padding:8px 18px;border-radius:10px 14px 9px 12px;transform:rotate(-4deg)}
.post{flex:none;width:390px;background:#ffd5e2;padding:18px 24px 22px;transform:rotate(3deg);box-shadow:0 18px 22px -10px rgba(80,20,40,.35);font-family:Cav;font-size:37px;line-height:42px;color:#3b1830;margin-right:-50px}
.post.solo{margin-left:auto;width:520px}
.post h3{font-family:Brush;font-weight:400;font-size:46px;color:#c0264f;margin-bottom:2px}
.post b{font-weight:700}
.fonte{font-family:Cav;font-size:30px;color:#6b7087;margin-top:20px}
.doodle{position:absolute}
.handle{position:absolute;left:64px;bottom:22px;font-family:Inter,sans-serif;font-weight:700;font-size:24px;color:#4c3f2e}
.save{position:absolute;right:60px;bottom:22px;font-family:Inter,sans-serif;font-weight:600;font-size:22px;color:#4c3f2e}
""".replace('FK/', FK)

def page(i, d):
    c, l, nome = COL.get(d['s'], COL['DICA'])
    top = d.get('topo') or nome
    h = f'<div class="date">{top}</div>'
    h += f'<div class="tt"><span class="bulb">{svg("lightbulb", 112)}</span><span class="dash">{dash(c)}</span><h1>{hook(d["hook"])}</h1></div>'
    if 'stat' in d:
        h += f'<div class="stat"><b>{d["stat"][0]}</b><span>{d["stat"][1]}</span></div>'
    if d.get('ans'):
        h += f'<p class="sub">{md(d["ans"], ring=True)}</p>'
    if 'cards' in d:
        cls = 'grid one' if len(d['cards']) == 1 else 'grid'
        h += f'<div class="{cls}">' + ''.join(
            f'<div class="card" style="border-radius:{RADII[k % 4]};transform:rotate({ROT[k % 4]}deg)">'
            f'<span class="lab">{cd.get("lab", "")}</span><div class="w"><span class="hl">{cd["w"]}</span></div>'
            + (f'<div class="d">{md(cd["d"])}</div>' if cd.get('d') else '')
            + (f'<div class="e">{md(cd["e"])}</div>' if cd.get('e') else '') + '</div>'
            for k, cd in enumerate(d['cards'])) + '</div>'
    if d.get('enun'):
        h += f'<div class="enun">{md(d["enun"])}</div>'
    if 'alts' in d:
        h += '<div class="alts">' + ''.join(
            f'<div><b>({"ABCDE"[k]})</b><span>{md(a)}</span></div>' for k, a in enumerate(d['alts'])) + '</div>'
    if 'steps' in d:
        h += '<div class="rows">' + ''.join(f'<div><b>{a}</b><span>{md(b)}</span></div>' for a, b in d['steps']) + '</div>'
    if 'ex' in d:
        h += '<div class="ex">' + ''.join(
            f'<div class="{"no" if "<s>" in e else "ok"}">{md(e.replace("<s>", "").replace("</s>", ""))}</div>' for e in d['ex']) + '</div>'
    peg, regra = d.get('peg'), d.get('regra')
    if peg or regra:
        h += '<div class="bottom">'
        if regra:
            h += f'<div class="rule"><span class="tg">REGRA:</span>{md(regra)}</div>'
        if peg:
            tit = 'Fique atento!' if d['s'] == 'NEWS' else (d.get('peg_titulo') or 'Pegadinha!')
            h += f'<div class="post{"" if regra else " solo"}"><h3>{tit}</h3>{md(peg)}</div>'
        h += '</div>'
    if d.get('fonte'):
        h += f'<div class="fonte">{d["fonte"]}</div>'
    doodles = (f'<span class="doodle" style="left:-34px;bottom:150px">{star(42, c)}</span>'
               f'<span class="doodle" style="left:300px;bottom:6px;transform:rotate(-8deg)">{svg("book", 112)}</span>'
               f'<span class="doodle" style="left:480px;bottom:30px">{star(34, c)}</span>')
    body = (f'<div class="page" style="--c:{c};--l:{l}">'
            '<div class="tape" style="left:70px;transform:rotate(-6deg)"></div><div class="tape" style="right:60px;transform:rotate(5deg)"></div>'
            f'<div id="c">{h}</div>{doodles}</div>'
            f'<div class="handle">@concurseiroemateriais</div><div class="save">{d.get("rodape", "salve para revisar ✎")}</div>')
    return f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'

FIT = '''() => { const c=document.getElementById("c"), p=document.querySelector(".page");
  const lim = p.offsetHeight - 130;
  const fits=k=>{c.style.zoom=k; return c.offsetHeight*k <= lim;};
  let lo=0.70, hi=1.25; if(fits(hi)) return 125; for(let n=0;n<14;n++){const m=(lo+hi)/2; if(fits(m)) lo=m; else hi=m;}
  fits(lo); return Math.round(lo*100); }'''

async def main():
    async with async_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = await p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, d in enumerate(D, 1):
            # carrossel: "slides" é uma lista de lâminas; cada uma herda s/topo do post.
            # Saída: Post_01.png (1ª lâmina), Post_01_2.png, Post_01_3.png...
            base = {k: v for k, v in d.items() if k in ('s', 'topo')}
            slides = [dict(base, **sl) for sl in d['slides']] if 'slides' in d else [d]
            for j, sd in enumerate(slides, 1):
                suf = f'{i:02d}' if j == 1 else f'{i:02d}_{j}'
                f = f'{OUT}/post_{suf}.html'
                open(f, 'w', encoding='utf-8').write(page(i, sd))
                await pg.goto('file://' + f); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(250)
                k = await pg.evaluate(FIT)
                print(suf, 'escala %', k)
                await pg.screenshot(path=f'{OUT}/Post_{suf}.png')
        await b.close()

asyncio.run(main())
