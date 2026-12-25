import threading, http.server, functools, pathlib, json
from playwright.sync_api import sync_playwright
root = str(pathlib.Path(__file__).parent.parent)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
                          args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:200]}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {str(e)[:300]}"))
    pg.goto(url, wait_until="load", timeout=30000)
    pg.wait_for_timeout(800)
    # human-ish bot: wait until launch vector points up-ish (with reaction jitter), tap, repeat
    res = pg.evaluate("""async () => {
      const runs=[];
      for(let run=0; run<4; run++){
        __t.start(); const S=__t.state(); let frames=0, taps=0;
        while(!S.dead && frames<60*60){
          __t.step(1); frames++;
          if(S.state==='orbit' && !S.dead){
            const vy=Math.cos(S.ang)*S.dir, vx=-Math.sin(S.ang)*S.dir;
            // aim up, slight toward next planet x; human jitter threshold
            const nxt=S.planets.filter(pl=>pl.y>S.cur.y+40).sort((a,b)=>a.y-b.y)[0];
            const wantX=nxt?Math.max(-.55,Math.min(.55,(nxt.x-(S.cur.x+S.px))/260)):0;
            if(vy>0.72 && Math.abs(vx-wantX)<0.42 && Math.random()<0.5){ __t.tap(); taps++; }
            else if(S.cur.life<0.16){ __t.tap(); taps++; } // panic launch before crumble
          }
          if(frames%30===0) __t.draw();
        }
        runs.push({hops:S.hops, score:Math.floor(S.score+S.top/10), stars:S.starsGot,
                   sec:+(frames/60).toFixed(1), taps, dead:S.dead, zone:S.zone});
      }
      // draw cost
      __t.start(); __t.step(30);
      const t0=performance.now(); for(let i=0;i<60;i++)__t.draw();
      const drawMs=(performance.now()-t0)/60;
      // save persistence shape
      const save=JSON.parse(localStorage.getItem('orbit_hopper_v1')||'{}');
      return {runs, drawMs:+drawMs.toFixed(2), saveKeys:Object.keys(save), best:save.best, stars:save.stars};
    }""")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    # UI flow: menu -> play (real tap) -> die fast via wall? just check over screen after forced death path
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { document.getElementById('tomenu').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => document.getElementById('menu').scrollTo(0, 9999)")
    pg.wait_for_timeout(200)
    pg.screenshot(path=str(pathlib.Path(root)/"screenshots"/"after-menu-bottom.png"))
    pg.tap("#play")
    pg.wait_for_timeout(900)
    st = pg.evaluate("() => { const S=__t.state(); return {state:S.state, dead:S.dead, menuHidden:document.getElementById('menu').classList.contains('hide')}; }")
    print("UI:", json.dumps(st))
    # ship select with enough stars (save compat: old save shape)
    pg.evaluate("""() => { const s=JSON.parse(localStorage.getItem('orbit_hopper_v1')); s.stars=300;
      localStorage.setItem('orbit_hopper_v1', JSON.stringify(s)); location.reload(); }""")
    pg.wait_for_timeout(1000)
    pg.evaluate("() => { document.getElementById('menu').scrollTo(0,9999); document.querySelectorAll('.ship')[5].click(); }")
    pg.wait_for_timeout(300)
    print("SHIP:", pg.evaluate("() => JSON.parse(localStorage.getItem('orbit_hopper_v1')).ship"))
    b.close()
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
srv.shutdown()
