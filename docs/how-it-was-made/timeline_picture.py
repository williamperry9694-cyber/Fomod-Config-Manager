#!/usr/bin/env python3
"""Draws docs/images/making/timeline.png from the list in timeline.py. Needs playwright, Pillow and Chrome."""
import asyncio
import os

import timeline as T

OUT = os.path.join(T.HERE, '..', 'images', 'making', 'timeline.png')
CSS='''*{box-sizing:border-box}body{margin:0;background:#1b1b1d;font:15px/1.45 "Open Sans",sans-serif;color:#dcdcdc}
#m{width:980px;padding:26px 28px 20px;background:#1b1b1d}
h1{font-size:21px;margin:0 0 3px;color:#fff}.sub{color:#9a9aa0;margin:0 0 20px}
.tag{float:right;font-size:12px;color:#8a8a90;border:1px solid #444;border-radius:10px;padding:1px 10px;margin-top:4px}
.g{display:grid;gap:18px}.c2{grid-template-columns:1fr 1fr}.c3{grid-template-columns:1fr 1fr 1fr}.c4{grid-template-columns:repeat(4,1fr)}.ar{grid-template-columns:1fr 34px 1fr;align-items:center}.ar3{grid-template-columns:1fr 30px 1fr 30px 1fr;align-items:center}
.p{background:#29292d;border:1px solid #3b3b40;border-radius:6px;padding:14px 16px;position:relative}.p h2{font-size:15px;margin:0 0 9px;color:#fff}
.w{background:#29292d;border:1px solid #4a4a50;border-radius:6px;overflow:hidden}.w>.t{background:#38383d;padding:6px 12px;font-size:13px;color:#ddd}.w>.b{padding:12px 14px}
.r{display:flex;align-items:center;gap:9px;padding:4px 0}.r .x{margin-left:auto}
.k{display:inline-block;border-radius:3px;padding:1px 9px;font-weight:600;font-size:13px;white-space:nowrap}
.go{background:#d4a017;color:#1a1400}.gr{background:#3c9a4a;color:#fff}.pu{background:#8e44ad;color:#fff}.bl{background:#3f82c8;color:#fff}.te{background:#1f9488;color:#fff}.gy{background:#66666c;color:#fff}.or{background:#d8701a;color:#fff}.re{background:#b5383c;color:#fff}
.cb{width:15px;height:15px;border:1px solid #888;border-radius:2px;display:inline-block;flex:none;text-align:center;font-size:12px;line-height:14px;color:#8fe08f}
.a{color:#e67e22;font-size:26px;text-align:center;font-weight:700}.dim{color:#8f8f96}.s{font-size:13px}.gn{color:#6fce7e}.rd{color:#e67878}.gd{color:#e3b53a}.bu{color:#74b2f0}.ce{text-align:center}
code,pre{font:13px/1.6 "DejaVu Sans Mono",monospace;margin:0}pre{white-space:pre;color:#cfcfd4}.n{display:inline-block;background:#d4a017;color:#1a1400;border-radius:50%;width:24px;height:24px;text-align:center;font-weight:700;line-height:24px;margin-right:8px}
.no{border-color:#8a3b3e}.ok{border-color:#3c7a48}.lab{font-size:12px;font-weight:700;letter-spacing:.04em;margin-bottom:8px}hr{border:0;border-top:1px solid #3b3b40;margin:10px 0}.d{width:17px;height:17px;border-radius:50%;display:inline-block;text-align:center;line-height:17px;font-size:11px;font-weight:700;color:#1a1400;margin-right:4px}.add{background:#1f3d26}.del{background:#452325}.hl{background:#4d3f14}'''
V=T.VERSIONS; cards=''
mins=lambda t:(int(t[:2])-22)*1440+int(t[3:5])*60+int(t[6:])
when={'0':'before','1.0':'Dec 22 · 13:40','1.1':'14:25','2.0':'14:45 – 16:54','2.1':'17:46 – Dec 23 · 08:53','2.2':'10:16 – 18:13','next':'19:10 →'}
key={'0':['one long list'],'1.0':['watches your mod list'],'1.1':['Preferences','Mod checks'],'2.0':['its own installer','config files + editor','on GitHub and Nexus'],'2.1':['add patches with undo','a tag on every option','Make a FOMOD'],'2.2':['F badge and filter','names the missing mod','finds your edits'],'next':['Forms tab','a new icon','Load order tab']}
name={'0':'Script','1.0':'1.0','1.1':'1.1','2.0':'2.0','2.1':'2.1','2.2':'2.2','next':'Next'}
W=[104,120,118,150,172,160,104]; x=0; tot=max(1,0)
for k,v in enumerate(V):
    end=V[k+1][1] if k+1<len(V) else '99'; R=[b for b in T.BUILDS if v[1]<=b[1]<end]
    c={q:sum(b[2]==q for b in R) for q in T.KIND}; col={'0':'#66666c','next':'#d8701a'}.get(v[0],'#d4a017')
    bars=''.join(f'<div style="display:flex;align-items:center;gap:6px;height:17px"><span style="display:inline-block;height:9px;border-radius:3px;width:{max(5,c[q]*4)}px;background:{p}"></span><span class="s" style="font-size:12px">{c[q]}</span></div>' for q,p in (('New','#3c9a4a'),('Better','#3f82c8'),('Fix','#d8701a')) if c[q])
    cards+=f'<div style="width:{W[k]}px;position:relative;padding-right:10px"><div style="position:absolute;top:44px;left:0;right:0;height:4px;background:#4a4a50"></div><div style="font-size:22px;font-weight:700;color:#fff;height:34px">{name[v[0]]}</div><div style="width:22px;height:22px;border-radius:50%;background:{col};position:relative;top:1px;border:4px solid #1b1b1d"></div><div class="s dim" style="font-size:12px;height:36px;margin-top:6px;line-height:1.3">{when[v[0]]}</div><div style="height:58px">{bars}</div><div class="s" style="border-top:1px solid #3b3b40;padding-top:7px;font-size:12.5px;line-height:1.45">{"<br>".join(key[v[0]])}</div></div>'
leg=''.join(f'<span style="margin-left:14px"><span style="display:inline-block;width:11px;height:9px;border-radius:3px;background:{p}"></span> {q}</span>' for q,p in (('new','#3c9a4a'),('better','#3f82c8'),('fixed','#d8701a')))
h=f'<style>{CSS}</style><div id="m"><span class="s dim" style="float:right;margin-top:6px">{leg}</span><h1>From a script to version 2.2 in two days</h1><p class="sub">Each number is how many changes that version got. December 2026, Pacific Time</p><div style="display:flex">{cards}</div></div>'
from playwright.async_api import async_playwright
async def g():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); q=await b.new_page(viewport={'width':1000,'height':600},device_scale_factor=1.6); await q.set_content(h); await (await q.query_selector('#m')).screenshot(path=OUT); await b.close()
asyncio.run(g())
from PIL import Image; Image.open(OUT).convert('RGB').quantize(200,dither=0).save(OUT,optimize=True)
