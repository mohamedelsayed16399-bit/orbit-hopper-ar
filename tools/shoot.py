import sys, json, threading, http.server, functools
from playwright.sync_api import sync_playwright
# usage: shoot.py <dir> <prefix>
root, prefix = sys.argv[1], sys.argv[2]
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
                          args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                    user_agent="Mozilla/5.0 (Linux; Android 14; SM-A165F) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36")
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.goto(url, wait_until="load", timeout=60000)
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{prefix}-menu.png")
    # staged showcase: start, arrange planet variety above, freeze-ish via manual steps
    pg.evaluate("""() => { __t.start(); const S=__t.state();
      const types=['gas','ice','sun','mover','anti','normal'];
      S.planets.forEach((pl,i)=>{ if(i>0 && types[i-1]){ pl.type=types[i-1];
        if(pl.type==='gas'){pl.r=48;pl.ring=128} if(pl.type==='sun')pl.hue=45;
        if(pl.type==='ice')pl.hue=190; if(pl.type==='anti'){pl.hue=320;pl.ring=pl.r+60}
        if(pl.type==='mover'){pl.amp=60;pl.bx=pl.x} pl.life=1; }});
      S.cur.life=1; __t.step(40); __t.draw(); }""")
    pg.wait_for_timeout(300)
    pg.screenshot(path=f"{prefix}-game.png")
    # flight shot
    pg.evaluate("""() => { const S=__t.state(); S.cur.life=1;
      for(let i=0;i<240 && S.state==='orbit';i++){ __t.step(1);
        const vy=Math.cos(S.ang)*S.dir; if(vy>0.85){ __t.tap(); break; } }
      __t.step(26); __t.draw(); }""")
    pg.wait_for_timeout(200)
    pg.screenshot(path=f"{prefix}-fly.png")
    st = pg.evaluate("() => { const S=__t.state(); return {state:S.state,hops:S.hops,planets:S.planets.length,dead:S.dead}; }")
    print(json.dumps(st, ensure_ascii=False))
    b.close()
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
srv.shutdown()
