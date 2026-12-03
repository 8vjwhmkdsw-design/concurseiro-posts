import re, asyncio, os, sys, json
from icons import svg
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
FK = os.path.join(HERE, 'fonts') + '/'
COL = {'NEWS': ('#e8456b', 'Notícia de concurso'), 'DICA': ('#6b4fd8', 'Dica de estudo'), 'PT': ('#2f6fe0', 'Língua Portuguesa'), 'RLM': ('#f28c28', 'Raciocínio Lógico'), 'DIR': ('#1f9d55', 'Direito Administrativo')}

def md(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\{y:(.+?)\}', r'<span class="hl">\1</span>', s)
    return s

D = json.load(open(sys.argv[1], encoding='utf-8'))

CSS = f'''
@font-face{{font-family:Kalam;font-weight:700;src:url({FK}kalam-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Poppins;color:#1d2140;background:#fdf8ec;
 background-image:radial-gradient(#e6dcc4 2.2px,transparent 2.4px);background-size:36px 36px;padding:70px 80px;position:relative}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.chip{{background:#1d2140;color:#fff;font-weight:700;font-size:24px;letter-spacing:2px;padding:12px 24px;border-radius:40px}}
.num{{font-family:Kalam;font-weight:700;font-size:40px;border:4px solid #1d2140;border-radius:14px;padding:4px 18px;transform:rotate(3deg);background:#fff}}
.tag{{display:inline-block;color:#fff;font-weight:700;font-size:28px;padding:8px 22px;border-radius:12px;margin-top:46px}}
.hookrow{{display:flex;align-items:center;gap:30px;margin-top:22px}}
h1{{font-family:Kalam;font-weight:700;font-size:94px;line-height:1.02;flex:1}}
.ans{{font-size:44px;line-height:1.38;margin-top:34px;font-weight:500}}
.ans b{{font-weight:800}}
.hl{{background:linear-gradient(transparent 52%,#ffd84d 52%);font-weight:800;padding:0 4px}}
.box{{margin-top:34px;border-radius:20px;padding:24px 30px;font-size:33px;line-height:1.35;border:4px solid;background:#fff;box-shadow:6px 6px 0 rgba(29,33,64,.12)}}
.box h3{{font-family:Kalam;font-size:40px;margin-bottom:4px}}
.peg{{border-color:#e03a3a}} .peg h3{{color:#e03a3a}}
.regra{{border-color:#1f9d55}} .regra h3{{color:#1f9d55}}
.steps{{margin-top:34px;display:flex;flex-direction:column;gap:12px}}
.st{{display:flex;align-items:center;gap:22px;font-size:34px;background:#fff;border-radius:16px;padding:12px 22px;border:3px solid #1d2140}}
.st b{{min-width:290px;font-weight:800}}
.ex{{margin-top:30px;display:flex;flex-direction:column;gap:14px}}
.ex div{{font-size:33px;line-height:1.35;background:#fff;border-radius:16px;padding:16px 24px;border-left:12px solid #1f9d55}}
.ex div.no{{border-left-color:#e03a3a;color:#777}}
body.c h1{{font-size:80px}} body.c .ans{{font-size:39px;margin-top:22px}} body.c .tag{{margin-top:34px}} body.c .steps{{margin-top:24px;gap:9px}} body.c .st{{font-size:30px;padding:8px 20px}} body.c .st b{{min-width:250px}} body.c .box{{margin-top:24px;font-size:30px;padding:18px 26px}}
.fonte{{margin-top:20px;font-size:22px;color:#5a5f78}}
.foot{{position:absolute;left:80px;right:80px;bottom:60px;display:flex;justify-content:space-between;align-items:center}}
.h{{font-family:Kalam;font-weight:700;font-size:38px}}
.save{{background:#ffd84d;font-weight:700;font-size:28px;padding:12px 26px;border-radius:40px}}
'''

def page(i, d):
    c, nome = COL[d['s']]
    body = f'<div class="top"><span class="chip">{"FIQUE DE OLHO" if d["s"]=="NEWS" else "DICA RÁPIDA"} · CONCURSOS</span></div>'
    body += f'<span class="tag" style="background:{c}">{nome}</span>'
    body += f'<div class="hookrow"><h1>{d["hook"]}</h1>{svg(d["ic"],170)}</div>'
    body += f'<div class="ans">{md(d["ans"])}</div>'
    if 'steps' in d:
        body += '<div class="steps">' + ''.join(f'<div class="st"><b style="color:{c}">{a}</b>{b}</div>' for a, b in d['steps']) + '</div>'
    if 'ex' in d:
        body += '<div class="ex">' + ''.join(f'<div class="{"no" if "<s>" in e else ""}">{"✗ " if "<s>" in e else "✓ "}{e.replace("<s>","").replace("</s>","")}</div>' for e in d['ex']) + '</div>'
    if 'peg' in d:
        body += f'<div class="box peg"><h3>Pegadinha da banca</h3>{md(d["peg"])}</div>'
    if 'regra' in d:
        body += f'<div class="box regra"><h3>Regra de ouro</h3>{md(d["regra"])}</div>'
    if 'fonte' in d:
        body += f'<div class="fonte">{d["fonte"]}</div>'
    body += '<div class="foot"><span class="h">@concurseiroemateriais</span><span class="save">Salve para revisar</span></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{'c' if 'steps' in d else ''}">{body}</body></html>'

async def main():
    async with async_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = await p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, d in enumerate(D, 1):
            f = f'{OUT}/post_{i:02d}.html'
            open(f, 'w').write(page(i, d))
            await pg.goto('file://' + f); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            h = await pg.evaluate('document.querySelector(".foot").getBoundingClientRect().top - Math.max(...[...document.body.children].filter(e=>!e.classList.contains("foot")).map(e=>e.getBoundingClientRect().bottom))')
            print(i, 'folga', round(h))
            await pg.screenshot(path=f'{OUT}/Post_{i:02d}.png')
        await b.close()
asyncio.run(main())
