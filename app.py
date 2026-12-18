import os, json, time, urllib.parse, urllib.request
from flask import Flask, request, jsonify, render_template_string

BASE = os.path.dirname(os.path.abspath(__file__))
BOOT = time.time()
with open(os.path.join(BASE, "knowledge.json"), encoding="utf-8") as f:
    KNOW = json.load(f)

app = Flask(__name__)

PAGE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>Elkhayt brain probe</title>
<style>body{font-family:system-ui;background:#0f172a;color:#e7e8ea;margin:0;padding:32px}
.c{background:#16213a;border:1px solid #2a3a5c;border-radius:14px;padding:22px;max-width:720px;margin:auto}
h1{font-size:20px;margin:0 0 10px}.k{color:#a9b4c7;font-size:14px;margin:6px 0}.ok{color:#5ddc9a}</style></head><body>
<div class="c"><h1>Elkhayt brain probe (Flask)</h1>
<div class="k">host: <b>{{h}}</b></div>
<div class="k">uptime: <b>{{u}}</b>s</div>
<div class="k">knowledge entries: <b>{{n}}</b></div>
<div class="k">wikipedia outbound: <b class="{{wc}}">{{w}}</b></div>
<div class="k">now: {{t}}</div>
<div class="k">try <b>/ask?q=...</b> and <b>/health</b></div></div></body></html>"""


def wiki():
    try:
        u = "https://ar.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote("Egypt")
        r = urllib.request.Request(u, headers={"User-Agent": "elkhayt-brain/1.0"})
        with urllib.request.urlopen(r, timeout=8) as x:
            return True, (json.loads(x.read().decode()).get("title") or "")[:40]
    except Exception as e:
        return False, type(e).__name__


@app.get("/")
def index():
    ok, w = wiki()
    return render_template_string(PAGE, h=request.headers.get("Host", "?"),
                                  u=round(time.time() - BOOT, 1), n=len(KNOW["entries"]),
                                  w=w, wc="ok" if ok else "",
                                  t=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))


@app.get("/health")
def health():
    return jsonify(ok=True, uptime=round(time.time() - BOOT, 1), entries=len(KNOW["entries"]))


@app.get("/ask")
def ask():
    q = (request.args.get("q") or "").strip()
    hits = [e for e in KNOW["entries"] if q and q in e["q"]]
    return jsonify(question=q, matches=len(hits),
                   answer=(hits[0]["a"] if hits else "no answer in the probe pack"),
                   engine="kb-stub", ts=time.time())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "7860")))
