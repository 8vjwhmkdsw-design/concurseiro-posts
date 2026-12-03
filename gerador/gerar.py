import re, asyncio, os, sys, json
from icons import svg
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
FK = os.path.join(HERE, 'fonts') + '/'
COL = {'NEWS': ('#d9344f', 'Notícia de concurso'), 'DICA': ('#6b4fd8', 'Dica de estudo'), 'PT': ('#2f6fe0', 'Língua Portuguesa'), 'RLM': ('#d9731a', 'Raciocínio Lógico'), 'DIR': ('#1f9d55', 'Direito Administrativo')}

D = json.load(open(sys.argv[1], encoding='utf-8'))

CSS = f"""
@font-face{{font-family:Kalam;font-weight:700;src:url({FK}kalam-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Poppins,sans-serif;color:#1d2140;position:relative;
 background-color:#fbf8f1;background-image:linear-gradient(#ece6d6 1.5px,transparent 1.5px),linear-gradient(90deg,#ece6d6 1.5px,transparent 1.5px);background-size:45px 45px;padding:72px 84px}}
.head{{display:flex;justify-content:space-between;align-items:center;padding-bottom:18px;border-bottom:4px solid #1d2140}}
.cat{{font-weight:800;font-size:24px;letter-spacing:4px;text-transform:uppercase;display:flex;align-items:center;gap:14px}}
.cat i{{width:18px;height:18px;display:inline-block}}
.hh{{font-size:22px;font-weight:600;color:#5a5f78}}
h1{{font-weight:800;font-size:78px;line-height:1.1;letter-spacing:-2px;margin-top:44px}}
.mk{{background:linear-gradient(100deg,rgba(255,214,64,0) .8%,#ffd640 2.6%,#ffe27a 6%,rgba(255,214,64,.75) 92%,rgba(255,214,64,0) 97%) 0 88%/100% 62% no-repeat;border-radius:.6em .25em .7em .3em;padding:0 .14em;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.ans{{font-size:37px;line-height:1.42;margin-top:30px;font-weight:500;color:#2b2f45}}
.ans b{{font-weight:800;color:#1d2140}}
.stat{{display:flex;align-items:baseline;gap:22px;margin-top:26px}}
.stat b{{font-size:150px;font-weight:800;letter-spacing:-5px;line-height:.9}}
.stat span{{font-size:34px;font-weight:700;line-height:1.15}}
.rows{{margin-top:30px;border-top:2px solid #1d2140}}
.row{{display:flex;gap:28px;padding:15px 4px;border-bottom:2px dashed #c9c1ad;font-size:32px;line-height:1.3}}
.row b{{flex:none;width:300px;font-weight:800}}
.row span{{color:#2b2f45}}
.ex{{margin-top:30px;display:flex;flex-direction:column;gap:16px}}
.ex div{{font-size:33px;line-height:1.38;padding-left:58px;position:relative}}
.ex div:before{{position:absolute;left:0;top:-2px;font-family:Kalam;font-size:46px;font-weight:700}}
.ex .ok:before{{content:"✓";color:#1f8a4c}} .ex .no:before{{content:"✗";color:#d63a3a}}
.ex .no{{color:#8a8ea3}}
.note{{position:relative;margin:44px 10px 0 30px;background:#ffe36e;padding:30px 36px 28px;transform:rotate(-1.4deg);box-shadow:0 14px 26px -10px rgba(60,45,0,.35);font-size:31px;line-height:1.38}}
.note:before{{content:"";position:absolute;top:-18px;left:50%;width:170px;height:38px;margin-left:-85px;background:rgba(255,255,255,.55);transform:rotate(2deg);box-shadow:0 1px 3px rgba(0,0,0,.08)}}
.note h3{{font-family:Kalam;font-weight:700;font-size:44px;color:#c42d2d;line-height:1;margin-bottom:8px}}
.note b{{font-weight:800}}
.gold{{margin-top:40px;background:#1d2140;color:#fff;border-radius:6px;padding:28px 36px;font-size:31px;line-height:1.38;font-weight:500}}
.gold small{{display:block;color:#ffd640;font-weight:800;font-size:21px;letter-spacing:4px;margin-bottom:8px}}
.gold b{{color:#ffd640}}
.fonte{{margin-top:18px;font-size:21px;color:#6b7087}}
.foot{{position:absolute;left:84px;right:84px;bottom:56px;display:flex;justify-content:space-between;align-items:center;font-size:23px;font-weight:600;color:#5a5f78}}
.foot .save{{font-family:Kalam;font-weight:700;font-size:34px;color:#1d2140}}
"""

def md(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\{y:(.+?)\}', r'<span class="mk">\1</span>', s)
    return s

def page(i, d):
    c, nome = COL[d['s']]
    body = f'<div id="c"><div class="head"><span class="cat" style="color:{c}"><i style="background:{c}"></i>{nome}</span><span class="hh">@concurseiroemateriais</span></div>'
    body += f'<h1>{md(d["hook"])}</h1>'
    if 'stat' in d:
        body += f'<div class="stat"><b style="color:{c}">{d["stat"][0]}</b><span>{d["stat"][1]}</span></div>'
    body += f'<div class="ans">{md(d["ans"])}</div>'
    if 'steps' in d:
        body += '<div class="rows">' + ''.join(f'<div class="row"><b>{a}</b><span>{md(b)}</span></div>' for a, b in d['steps']) + '</div>'
    if 'ex' in d:
        body += '<div class="ex">' + ''.join(f'<div class="{"no" if "<s>" in e else "ok"}">{e.replace("<s>","").replace("</s>","")}</div>' for e in d['ex']) + '</div>'
    if 'peg' in d:
        body += f'<div class="note"><h3>{"Fique atento!" if d["s"]=="NEWS" else "Pegadinha da banca!"}</h3>{md(d["peg"])}</div>'
    if 'regra' in d:
        body += f'<div class="gold"><small>REGRA DE OURO</small>{md(d["regra"])}</div>'
    if 'fonte' in d:
        body += f'<div class="fonte">{d["fonte"]}</div>'
    body += '</div><div class="foot"><span>Concursos · dicas e notícias</span><span class="save">salve para revisar →</span></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'

async def main():
    async with async_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = await p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i, d in enumerate(D, 1):
            f = f'{OUT}/post_{i:02d}.html'
            open(f, 'w').write(page(i, d))
            await pg.goto('file://' + f); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(200)
            h = await pg.evaluate('''() => { const c=document.getElementById("c"), f=document.querySelector(".foot");
              const fits=k=>{c.style.zoom=k; return f.getBoundingClientRect().top - c.getBoundingClientRect().bottom >= 34;};
              let lo=0.72, hi=1.32; if(fits(hi)) return 34; for(let n=0;n<14;n++){const m=(lo+hi)/2; if(fits(m)) lo=m; else hi=m;}
              fits(lo); return Math.round(lo*100); }''')
            print(i, 'escala %', h)
            await pg.screenshot(path=f'{OUT}/Post_{i:02d}.png')
        await b.close()
asyncio.run(main())
