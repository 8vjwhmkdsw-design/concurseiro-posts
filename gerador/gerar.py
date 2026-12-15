"""Gerador de posts @concurseiroemateriais — modelo "folha de prova" (v2, desde 15/12/2026).
Fundo creme liso, títulos grandes (Bricolage Grotesque), texto em Inter, questão em folha branca
com bolinhas de cartão-resposta e nota de "caneta vermelha" (Caveat) para pegadinhas.
Uso: python3 gerador/gerar.py lote.json pasta_saida/
O modelo antigo ("caderno") continua em gerador/gerar_caderno.py.
"""
import re, asyncio, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
from playwright.async_api import async_playwright

OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
FK = os.path.join(HERE, 'fonts') + '/'
D = json.load(open(sys.argv[1], encoding='utf-8'))

# categoria: (cor principal, cor clara, nome no selo)
COL = {
    'PT':   ('#2f5bd3', '#e1e9fc', 'Português'),
    'MAT':  ('#d9581a', '#fde6d8', 'Matemática'),
    'CT':   ('#1d7a4f', '#dcf0e4', 'Conhecimentos Técnicos'),
    'IBGE': ('#0e7c86', '#d6eff1', 'IBGE Recenseador'),
    'RLM':  ('#d9581a', '#fde6d8', 'Raciocínio Lógico'),
    'DIR':  ('#1d7a4f', '#dcf0e4', 'Direito'),
    'DICA': ('#6a4bd1', '#e9e3fb', 'Dica de estudo'),
    'NEWS': ('#c62f4f', '#fbdfe6', 'Notícia'),
    'INFO': ('#0e7c86', '#d6eff1', 'Informática'),
}

def md(s, sub=False):
    """**negrito**, [[destaque]], {y:palavra} (no subtítulo vira cor; no resto, marca-texto)."""
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[\[(.+?)\]\]', r'<u>\1</u>', s)
    s = re.sub(r'\{y:(.+?)\}', r'<span class="k">\1</span>' if sub else r'<mark>\1</mark>', s)
    return s

def hook(s):
    return re.sub(r'\{y:(.+?)\}', r'<em>\1</em>', s)

OK = ('<svg width="40" height="40" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="#1d7a4f"/>'
      '<path d="M11 21 L17.5 27 L29 14" stroke="#fff" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
NO = ('<svg width="40" height="40" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="#c9302c"/>'
      '<path d="M13 13 L27 27 M27 13 L13 27" stroke="#fff" stroke-width="4.5" stroke-linecap="round"/></svg>')

CSS = """
@font-face{font-family:BG;font-weight:800;src:url(FK/bricolage-grotesque-latin-800-normal.woff2)}
@font-face{font-family:BG;font-weight:800;src:url(FK/bricolage-grotesque-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:BG;font-weight:700;src:url(FK/bricolage-grotesque-latin-700-normal.woff2)}
@font-face{font-family:IN;font-weight:400;src:url(FK/inter-latin-400-normal.woff2)}
@font-face{font-family:IN;font-weight:600;src:url(FK/inter-latin-600-normal.woff2)}
@font-face{font-family:IN;font-weight:700;src:url(FK/inter-latin-700-normal.woff2)}
@font-face{font-family:IN;font-weight:800;src:url(FK/inter-latin-800-normal.woff2)}
@font-face{font-family:IN;font-weight:400;src:url(FK/inter-latin-ext-400-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:IN;font-weight:700;src:url(FK/inter-latin-ext-700-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:Cav;font-weight:700;src:url(FK/caveat-latin-700-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#f4eee2;font-family:IN;color:#15201b}
body:after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.55;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/><feColorMatrix values='0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .2  0 0 0 .10 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")}
.blob{position:absolute;right:-190px;top:-230px;width:600px;height:600px;border-radius:50%;background:var(--c);opacity:.10}
.blob2{position:absolute;left:-190px;bottom:-250px;width:420px;height:420px;border-radius:50%;background:#ffcf3d;opacity:.22}
.frame{position:absolute;left:68px;right:68px;top:58px;bottom:134px}
header{display:flex;justify-content:space-between;align-items:center;gap:20px}
.pill{background:var(--c);color:#fff;font-weight:700;font-size:23px;letter-spacing:.07em;text-transform:uppercase;padding:11px 22px;border-radius:999px;white-space:nowrap}
.tag{font-size:23px;font-weight:600;color:#5d6862;text-align:right}
#c{margin-top:44px}
h1{font-family:BG;font-weight:800;font-size:88px;line-height:1.0;letter-spacing:-.035em}
h1 em{font-style:normal;color:var(--c);background:linear-gradient(transparent 64%,#ffcf3d 64%,#ffcf3d 93%,transparent 93%);padding:0 .05em;white-space:nowrap}
.sub{font-size:34px;line-height:1.36;margin-top:24px;color:#3b4641}
.sub b{color:#15201b;font-weight:700}
.k{font-weight:700;color:var(--c)}
mark{background:linear-gradient(transparent 55%,#ffe27a 55%);color:inherit;padding:0 2px}
.stat{display:flex;align-items:flex-end;gap:24px;margin-top:30px}
.stat b{font-family:BG;font-weight:800;font-size:170px;line-height:.82;color:var(--c);letter-spacing:-.045em}
.stat span{font-size:34px;line-height:1.2;font-weight:600;padding-bottom:8px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:36px}
.grid.one{grid-template-columns:1fr}
.card{background:#fff;border-radius:26px;padding:26px 28px 28px;border:1.5px solid #e6ddcb;box-shadow:0 16px 30px -20px rgba(20,40,30,.45)}
.lab{font-size:20px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--c)}
.w{font-family:BG;font-weight:800;font-size:50px;line-height:1.04;margin-top:8px;letter-spacing:-.02em}
.d{font-size:27px;line-height:1.36;margin-top:10px;color:#3b4641}
.e{font-size:27px;line-height:1.45;margin-top:14px;padding-top:14px;border-top:2px dashed #e3dac7}
u{text-decoration:none;background:var(--l);color:var(--c);font-weight:700;padding:1px 9px 2px;border-radius:9px}
.rows{margin-top:34px;display:grid;grid-template-columns:max-content 1fr;column-gap:22px;row-gap:18px;align-items:center;font-size:34px;line-height:1.3}
.rows div{display:contents}
.rows b{justify-self:start;min-width:60px;height:60px;padding:0 14px;border-radius:30px;background:var(--c);color:#fff;font-weight:800;font-size:25px;display:flex;align-items:center;justify-content:center}
.ex{margin-top:30px;display:grid;gap:16px}
.ex div{display:flex;gap:18px;align-items:center;font-size:34px;line-height:1.3;background:#fff;border-radius:20px;padding:16px 22px;border:1.5px solid #e6ddcb}
.ex svg{flex:none}
.ex .no span{color:#8a918c;text-decoration:line-through;text-decoration-color:#c9302c;text-decoration-thickness:3px}
.enun{margin-top:34px;background:#fff;border-radius:26px;padding:30px 36px 34px;font-size:37px;line-height:1.42;border:1.5px solid #e6ddcb;box-shadow:0 16px 30px -20px rgba(20,40,30,.45)}
.enun i{display:block;font-style:normal;font-size:20px;font-weight:800;letter-spacing:.12em;color:#8a948e;margin-bottom:10px}
.alts{margin-top:28px;display:grid;gap:16px;padding-left:8px}
.alts div{display:flex;align-items:center;gap:24px;font-size:37px}
.bub{flex:none;width:58px;height:58px;border-radius:50%;border:3px solid #15201b;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:24px;background:#fff}
.bub.on{background:var(--c);border-color:var(--c);color:#fff}
.cartao{display:flex;gap:16px;margin-top:30px;align-items:center}
.cartao i{font-style:normal;font-size:21px;font-weight:800;letter-spacing:.1em;color:#8a948e;text-transform:uppercase;margin-right:10px}
.cartao .bub{width:68px;height:68px;font-size:28px}
.cartao .bub.off{opacity:.3}
.bottom{display:flex;gap:22px;margin-top:36px;align-items:stretch}
.rule{flex:1.15;background:#123f30;color:#f4eee2;border-radius:26px;padding:26px 30px 28px;font-size:30px;line-height:1.4}
.rule i{display:block;font-style:normal;font-size:20px;font-weight:800;letter-spacing:.14em;color:#ffcf3d;margin-bottom:10px}
.rule b{color:#ffcf3d}
.peg{flex:1;background:#fffaf8;border-radius:26px;padding:24px 28px 26px;border:3px dashed #d4544e;transform:rotate(-1.2deg)}
.peg i{display:block;font-style:normal;font-size:20px;font-weight:800;letter-spacing:.14em;color:#c9302c;text-transform:uppercase;margin-bottom:4px}
.peg p{font-family:Cav;font-weight:700;font-size:44px;line-height:1.08;color:#b3261e}
.fonte{font-size:21px;color:#6d766f;margin-top:26px;line-height:1.45}
footer{position:absolute;left:68px;right:68px;bottom:46px;display:flex;justify-content:space-between;align-items:center;border-top:2px solid rgba(21,32,27,.13);padding-top:22px}
.handle{font-weight:800;font-size:24px}
.rod{font-weight:600;font-size:24px;color:#3b4641}
""".replace('FK/', FK)

def page(d):
    c, l, nome = COL.get(d['s'], COL['DICA'])
    h = f'<h1>{hook(d["hook"])}</h1>'
    if d.get('cartao'):
        h += '<div class="cartao"><i>gabarito</i>' + ''.join(
            f'<span class="bub {"on" if x == d["cartao"] else "off"}">{x}</span>' for x in 'ABCDE') + '</div>'
    if 'stat' in d:
        h += f'<div class="stat"><b>{d["stat"][0]}</b><span>{d["stat"][1]}</span></div>'
    if d.get('ans'):
        h += f'<p class="sub">{md(d["ans"], sub=True)}</p>'
    if d.get('enun'):
        h += f'<div class="enun"><i>{d.get("enun_titulo", "QUESTÃO")}</i>{md(d["enun"])}</div>'
    if 'alts' in d:
        h += '<div class="alts">' + ''.join(
            f'<div><span class="bub">{"ABCDE"[k]}</span><span>{md(a)}</span></div>' for k, a in enumerate(d['alts'])) + '</div>'
    if 'cards' in d:
        cls = 'grid one' if len(d['cards']) == 1 else 'grid'
        h += f'<div class="{cls}">' + ''.join(
            f'<div class="card"><span class="lab">{cd.get("lab", "")}</span><div class="w">{cd["w"]}</div>'
            + (f'<div class="d">{md(cd["d"])}</div>' if cd.get('d') else '')
            + (f'<div class="e">{md(cd["e"])}</div>' if cd.get('e') else '') + '</div>'
            for cd in d['cards']) + '</div>'
    if 'steps' in d:
        h += '<div class="rows">' + ''.join(f'<div><b>{a}</b><span>{md(b)}</span></div>' for a, b in d['steps']) + '</div>'
    if 'ex' in d:
        h += '<div class="ex">' + ''.join(
            (f'<div class="no">{NO}<span>{md(e.replace("<s>", "").replace("</s>", ""))}</span></div>' if '<s>' in e
             else f'<div class="ok">{OK}<span>{md(e)}</span></div>') for e in d['ex']) + '</div>'
    peg, regra = d.get('peg'), d.get('regra')
    if peg or regra:
        h += '<div class="bottom">'
        if regra:
            h += f'<div class="rule"><i>{d.get("regra_titulo", "REGRA")}</i>{md(regra)}</div>'
        if peg:
            tit = d.get('peg_titulo') or ('Fique atento' if d['s'] == 'NEWS' else 'Pegadinha')
            h += f'<div class="peg"><i>{tit}</i><p>{md(peg)}</p></div>'
        h += '</div>'
    if d.get('fonte'):
        h += f'<div class="fonte">{d["fonte"]}</div>'
    body = (f'<div class="blob"></div><div class="blob2"></div>'
            f'<div class="frame"><header><span class="pill">{d.get("topo") or nome}</span>'
            f'<span class="tag">{d.get("tag", "")}</span></header><div id="c">{h}</div></div>'
            f'<footer><span class="handle">@concurseiroemateriais</span><span class="rod">{d.get("rodape", "salve para revisar")}</span></footer>')
    return (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body style="--c:{c};--l:{l}">{body}</body></html>')

# Ajusta o zoom do conteúdo para caber entre o selo e o rodapé. Escala ideal: 85 a 125.
FIT = '''() => { const c=document.getElementById("c"), f=document.querySelector(".frame");
  const lim = f.offsetHeight - c.offsetTop;
  const fits=k=>{c.style.zoom=k; return c.offsetHeight*k <= lim;};
  let lo=0.70, hi=1.25; if(fits(hi)) return 125; for(let n=0;n<14;n++){const m=(lo+hi)/2; if(fits(m)) lo=m; else hi=m;}
  fits(lo); return Math.round(lo*100); }'''

async def main():
    async with async_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = await p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, d in enumerate(D, 1):
            # carrossel: "slides" é uma lista de lâminas; cada uma herda s/topo/tag do post.
            # Saída: Post_01.png (1ª lâmina), Post_01_2.png, Post_01_3.png...
            base = {k: v for k, v in d.items() if k in ('s', 'topo', 'tag')}
            slides = [dict(base, **sl) for sl in d['slides']] if 'slides' in d else [d]
            for j, sd in enumerate(slides, 1):
                suf = f'{i:02d}' if j == 1 else f'{i:02d}_{j}'
                f = f'{OUT}/post_{suf}.html'
                open(f, 'w', encoding='utf-8').write(page(sd))
                await pg.goto('file://' + f); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(250)
                k = await pg.evaluate(FIT)
                print(suf, 'escala %', k)
                await pg.screenshot(path=f'{OUT}/Post_{suf}.png')
        await b.close()

asyncio.run(main())
