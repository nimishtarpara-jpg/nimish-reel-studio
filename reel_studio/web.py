from __future__ import annotations
import html
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
from .queue import load_items
from .config import OUTPUT_DIR
from .renderer import render_item
from .queue import update_status

app = FastAPI(title="Nimish Reel Studio", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok", "output_dir": str(OUTPUT_DIR)}

@app.get("/api/queue")
def queue():
    return JSONResponse(load_items())

@app.post("/api/generate-next")
def generate_next():
    items = load_items()
    item = next((x for x in items if x.get("status", "pending") == "pending"), None)
    if not item:
        return JSONResponse({"status": "empty", "message": "No pending queue items"}, status_code=200)
    try:
        path = render_item(item)
        update_status(item["id"], "rendered", str(path))
        return {"status": "rendered", "path": str(path), "published": False}
    except Exception as exc:
        update_status(item["id"], "failed")
        return JSONResponse({"status": "error", "message": str(exc)}, status_code=500)

@app.get("/", response_class=HTMLResponse)
def home():
    items = load_items()
    output_rows = "".join(
        f"<tr><td>{html.escape(str(i.get('title','')))}</td><td>{html.escape(str(i.get('status','pending')))}</td><td>{html.escape(str(i.get('output_path','')))}</td></tr>"
        for i in items
    ) or "<tr><td colspan='3'>Queue is empty</td></tr>"
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Nimish Reel Studio</title>
    <style>body{{background:#07142c;color:#f4f8ff;font:16px Segoe UI,Arial;margin:40px}}.panel{{max-width:1000px;margin:auto;background:#101f3d;border:1px solid #244060;border-radius:18px;padding:28px}}h1{{color:#00d9f5}}button{{background:#00d9f5;color:#07142c;border:0;border-radius:10px;padding:14px 22px;font-weight:700;cursor:pointer}}table{{width:100%;border-collapse:collapse;margin-top:24px}}td,th{{padding:12px;border-bottom:1px solid #2a3d5e;text-align:left}}small{{color:#b3c3dc}}</style></head><body><main class='panel'><h1>Nimish Reel Studio</h1><p>Local-first Reel rendering queue · No paid generation APIs</p><button onclick='generate()'>Render next queued Reel</button><p id='status'></p><h2>Content queue</h2><table><thead><tr><th>Topic</th><th>Status</th><th>Output</th></tr></thead><tbody>{output_rows}</tbody></table><p><small>Rendering creates a local MP4 only. It does not publish to Instagram.</small></p></main>
    <script>async function generate(){{let s=document.getElementById('status');s.textContent='Rendering…';let r=await fetch('/api/generate-next',{{method:'POST'}});let j=await r.json();s.textContent=j.status==='rendered'?'Created: '+j.path:(j.message||j.status);setTimeout(()=>location.reload(),1500);}}</script></body></html>"""

if __name__ == "__main__":
    uvicorn.run("reel_studio.web:app", host="127.0.0.1", port=8765, reload=False)
