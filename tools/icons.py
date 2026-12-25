import threading, http.server, functools, pathlib, base64
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).parent.parent
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(url, wait_until="load", timeout=30000)
    pg.wait_for_timeout(600)
    for name, size, pad in [("icon-192.png", 192, .30), ("icon-512.png", 512, .30), ("icon-maskable-512.png", 512, .42)]:
        data = pg.evaluate("""([size,pad]) => { const cv=document.createElement('canvas'); cv.width=cv.height=size;
          const c=cv.getContext('2d');
          const bg=c.createRadialGradient(size*.5,size*.38,size*.05,size*.5,size*.55,size*.75);
          bg.addColorStop(0,'#2b1a63'); bg.addColorStop(.6,'#150b38'); bg.addColorStop(1,'#05030f');
          c.fillStyle=bg; c.fillRect(0,0,size,size);
          const rd=rng(777); for(let i=0;i<90;i++){c.fillStyle='rgba(255,255,255,'+(.25+rd()*.7)+')';
            c.beginPath(); c.arc(rd()*size,rd()*size,rd()*size*.004+0.6,0,6.3); c.fill();}
          // ringed planet behind ship
          const spr=planetSprite({type:'gas',hue:265,r:size*.21,seed:13579});
          const dw=size*.21*2*1.3; c.drawImage(spr,size*.5-dw/2,size*.56-dw/2,dw,dw);
          c.save(); c.translate(size*.5,size*.56); c.rotate(-.28);
          for(let i=0;i<3;i++){c.strokeStyle='hsla('+(300+i*14)+',45%,'+(78-i*8)+'%,'+(.9-i*.18)+')';
            c.lineWidth=size*.012; c.beginPath();
            c.ellipse(0,0,size*.21*(1.45+i*.18),size*.21*(.42+i*.06),0,0,Math.PI); c.stroke();}
          c.restore();
          drawShip(c,size*.5,size*.44,-.5,'#7cf',size*(0.5-pad)*0.62,1);
          return cv.toDataURL('image/png').split(',')[1]; }""", [size, pad])
        (root / name).write_bytes(base64.b64decode(data))
        print(name, (root / name).stat().st_size)
    b.close()
srv.shutdown()
