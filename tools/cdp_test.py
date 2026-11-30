"""Drive headless Chrome in real time over CDP: run scripted steps, save screenshots, report page errors.

argv: url width height outprefix step...   where step is one of
  wait:<seconds>  shot:<name>  click:<x>,<y>  drag:<x0>,<y0>,<x1>,<y1>[,right]  wheel:<x>,<y>,<deltaY>  eval:<js>
"""
import asyncio, base64, json, subprocess, sys, time, urllib.request
import websockets

URL, W, H, PREFIX, *STEPS = sys.argv[1:]
W, H = int(W), int(H)
PORT = 9377


async def main():
    proc = subprocess.Popen(["google-chrome", "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader",
                             "--enable-unsafe-swiftshader", f"--remote-debugging-port={PORT}", f"--window-size={W},{H}",
                             "--user-data-dir=/tmp/cdp-profile-soufriere", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                break
            except Exception:
                time.sleep(0.2)
        ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=None) as ws:
            n = 0
            errors = []

            async def send(method, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps({"id": n, "method": method, "params": params}))
                while True:
                    msg = json.loads(await ws.recv())
                    if msg.get("method") == "Runtime.exceptionThrown":
                        d = msg["params"]["exceptionDetails"]
                        errors.append(f'{d.get("text")} {d.get("exception", {}).get("description", "")[:300]}')
                    if msg.get("method") == "Runtime.consoleAPICalled" and msg["params"]["type"] in ("error", "warning"):
                        errors.append(" ".join(str(a.get("value", a.get("description", ""))) for a in msg["params"]["args"])[:300])
                    if msg.get("id") == n:
                        return msg.get("result", {})

            await send("Runtime.enable")
            await send("Page.enable")
            await send("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=W < 700)
            await send("Page.navigate", url=URL)

            async def mouse(t, x, y, button="none", buttons=0, **kw):
                await send("Input.dispatchMouseEvent", type=t, x=x, y=y, button=button, buttons=buttons, **kw)

            for st in STEPS:
                k, _, v = st.partition(":")
                if k == "wait":
                    await asyncio.sleep(float(v))
                elif k == "shot":
                    r = await send("Page.captureScreenshot", format="png")
                    open(f"{PREFIX}{v}.png", "wb").write(base64.b64decode(r["data"]))
                elif k == "click":
                    x, y = map(float, v.split(","))
                    await mouse("mouseMoved", x, y)
                    await mouse("mousePressed", x, y, "left", 1, clickCount=1)
                    await mouse("mouseReleased", x, y, "left", 0, clickCount=1)
                elif k == "drag":
                    p = v.split(",")
                    x0, y0, x1, y1 = map(float, p[:4])
                    b, bs = ("right", 2) if len(p) > 4 else ("left", 1)
                    await mouse("mouseMoved", x0, y0)
                    await mouse("mousePressed", x0, y0, b, bs, clickCount=1)
                    for i in range(1, 11):
                        await mouse("mouseMoved", x0 + (x1 - x0) * i / 10, y0 + (y1 - y0) * i / 10, b, bs)
                        await asyncio.sleep(0.05)
                    await mouse("mouseReleased", x1, y1, b, 0, clickCount=1)
                elif k == "wheel":
                    x, y, dy = map(float, v.split(","))
                    await mouse("mouseWheel", x, y, deltaX=0, deltaY=dy)
                elif k == "save":
                    fn, _, js = v.partition("|")
                    r = await send("Runtime.evaluate", expression=js, returnByValue=True)
                    open(fn, "w").write(json.dumps(r.get("result", {}).get("value"), ensure_ascii=False, indent=0))
                    print("saved", fn)
                elif k == "eval":
                    r = await send("Runtime.evaluate", expression=v, returnByValue=True)
                    print("eval:", json.dumps(r.get("result", {}).get("value"), ensure_ascii=False)[:600])
            print("errors:", errors[:8])
    finally:
        proc.terminate()


asyncio.run(main())
