import threading, http.server, functools, pathlib
from playwright.sync_api import sync_playwright
root = str(pathlib.Path(__file__).parent.parent)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
                          args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("console", lambda m: print("CONSOLE", m.type, m.text[:300]))
    pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:500]))
    pg.goto(url, wait_until="load", timeout=30000)
    pg.wait_for_timeout(1500)
    print(pg.evaluate("""() => { const out={t:typeof __t, ships:document.getElementById('ships').children.length,
      best:document.getElementById('best').textContent.slice(0,60)};
      try{ const t0=performance.now(); for(let i=0;i<30;i++)__t.draw(); out.drawMs=(performance.now()-t0)/30; }
      catch(e){ out.drawErr=String(e&&e.stack||e).slice(0,400); }
      return out; }"""))
    b.close()
srv.shutdown()
