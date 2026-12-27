"""data/*.json -> 날짜별 페이지, 목록(index.html), 섬네일(og-날짜.png). 실행: python3 build.py"""
import json,glob,html,os,base64
from playwright.sync_api import sync_playwright
BASE="https://nurunso1.github.io/AIDE/"
T="초중고 AI 교육 뉴스"
C={"국가정책":"#1f3a5f","정책연구":"#11695f","지역정책":"#56616d","현장사례":"#a8520f"}
LOGO="data:image/png;base64,"+base64.b64encode(open("logo.png","rb").read()).decode()
e=html.escape
CSS="""*{box-sizing:border-box;margin:0}body{font-family:-apple-system,'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR','Noto Sans CJK KR',sans-serif;background:#f4f6f9;color:#1d2733;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere}
header{background:#1a3553;color:#fff;padding:20px}header>div,main{max-width:720px;margin:0 auto}header>div{display:flex;align-items:center;justify-content:space-between;gap:12px}header img{width:170px;height:170px;flex:none}@media(max-width:560px){header img{width:112px;height:112px}header h1{font-size:25px}header p{font-size:14px}}h1{font-size:34px;line-height:1.3}header p{color:#d5e0ee;margin-top:6px}header a{color:#fff;text-decoration:none}
main{padding:20px}.lead{font-size:18px;font-weight:700;padding:8px 0 18px}article,.box{background:#fff;border:1px solid #dde3ea;border-radius:10px;padding:20px;margin-bottom:14px}
.k{display:inline-block;color:#fff;font-size:13px;padding:1px 10px;border-radius:20px}h2{font-size:19px;line-height:1.45;margin:8px 0}.n{color:#1f3a5f;margin-right:6px}.s{font-size:14px;color:#56616d;margin-top:10px}
a{color:#1558a8}li{margin:8px 0}ol{padding-left:22px}ul{list-style:none;padding:0}nav{display:flex;justify-content:space-between;gap:12px;padding:8px 0 30px}"""
def page(title,desc,url,img,head,body):
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta property="og:type" content="article"><meta property="og:site_name" content="{T}"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><link rel="canonical" href="{url}">
<style>{CSS}</style></head><body><header><div><div>{head}</div><img src="logo.png" alt="AIDE, AI Daily Education News 로고"></div></header><main>{body}</main></body></html>
"""
def ko(d): y,m,x=d.split("-"); return f"{y}년 {int(m)}월 {int(x)}일"
def top(d): n=len(d["items"]); return "오늘의 TOP 10" if n==10 else f"오늘의 뉴스 {n}"
days=[json.load(open(f,encoding="utf-8")) for f in sorted(glob.glob("data/*.json"))]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1200,"height":630})
    for i,d in enumerate(days):
        D=d["date"]; body=f'<p class="lead">{e(d["lead"])}</p>'
        for n,(k,t,s,src,dt,u) in enumerate(d["items"],1):
            body+=f'<article><span class="k" style="background:{C[k]}">{k}</span><h2><span class="n">{n:02d}</span>{e(t)}</h2><p>{e(s)}</p><p class="s">{e(src)} · {dt} · <a href="{e(u)}" target="_blank" rel="noopener">기사 원문 보기</a></p></article>\n'
        body+='<div class="box"><h2>오늘의 시사점</h2><ol>'+"".join(f"<li>{e(x)}</li>" for x in d["insights"])+"</ol></div>"
        if d.get("note"): body+=f'<p class="s">{e(d["note"])}</p>'
        prev=f'<a href="{days[i-1]["date"]}.html">이전 뉴스</a>' if i else "<span></span>"
        nxt=f'<a href="{days[i+1]["date"]}.html">다음 뉴스</a>' if i+1<len(days) else "<span></span>"
        body+=f'<nav>{prev}<a href="./">지난 뉴스 목록</a>{nxt}</nav>'
        open(f"{D}.html","w",encoding="utf-8").write(page(f"{T} ({D})",d["lead"],f"{BASE}{D}.html",f"{BASE}og-{D}.png",f'<h1><a href="./">{T}</a></h1><p>{ko(D)} · {top(d)}</p>',body))
        if not os.path.exists(f"og-{D}.png"):
            pg.set_content(f"""<body style="margin:0;width:1200px;height:630px;background:#1a3553;color:#fff;font-family:'Noto Sans CJK KR';padding:72px 64px;box-sizing:border-box;position:relative"><div style="font-size:30px;color:#b9cbe2">{ko(D)} · {top(d)}</div><div style="font-size:70px;font-weight:900;margin:10px 0 40px">{T}</div>"""+"".join(f'<div class="h" style="font-size:35px;font-weight:500;padding:15px 0;border-top:2px solid #46617f;width:620px;white-space:nowrap">{e(x)}</div>' for x in d["og"])+f'<img src="{LOGO}" style="position:absolute;right:24px;top:80px;width:470px">')
            pg.wait_for_timeout(300)
            pg.evaluate("document.querySelectorAll('.h').forEach(x=>{let f=35;while(x.scrollWidth>x.clientWidth&&f>24)x.style.fontSize=--f+'px'})")
            pg.screenshot(path=f"og-{D}.png")
    b.close()
L=days[-1]; body='<div class="box"><ul>'+"".join(f'<li><a href="{d["date"]}.html"><b>{ko(d["date"])}</b></a><br>{e(d["lead"])}</li>' for d in reversed(days))+"</ul></div>"
open("index.html","w",encoding="utf-8").write(page(T,"매일 아침 전하는 전 세계 초중고 AI 교육 소식",BASE,f'{BASE}og-{L["date"]}.png',f"<h1>{T}</h1><p>매일 아침 전하는 전 세계 초중고 AI 교육 소식</p>",body))
