from fastapi import FastAPI, UploadFile, File, Form, Body, Request
from fastapi.responses import JSONResponse, HTMLResponse, Response
import json
from pathlib import Path
import shutil
import uuid
import tempfile
from typing import Optional
import asyncio
import gradio as gr

from .two_stage_inference import TwoStagePredictor

app = FastAPI()


@app.middleware("http")
async def _log_response_length(request: Request, call_next):
    # Log response header Content-Length vs actual body length to help diagnose
    # h11 LocalProtocolError "Too much data for declared Content-Length".
    resp = await call_next(request)
    try:
        header_cl = resp.headers.get("content-length")
        body_len = None
        if hasattr(resp, "body") and resp.body is not None:
            if isinstance(resp.body, (bytes, bytearray)):
                body_len = len(resp.body)
            else:
                # fallback: stringify
                body_len = len(str(resp.body).encode("utf-8"))
        print(f"[RESP] {request.method} {request.url.path} status={resp.status_code} header_cl={header_cl} body_len={body_len}")
    except Exception:
        pass
    return resp


@app.get("/")
def read_main():
    return {"message": "This is your main app"}


# Instantiate predictor at startup
predictor: Optional[TwoStagePredictor] = TwoStagePredictor()
# Store latest received vitals/battery for clients to poll
latest_vitals: Optional[dict] = None
latest_battery: Optional[dict] = None
# Store latest prediction result and processed uploads tracker
latest_prediction: Optional[dict] = None
processed_uploads = set()
prediction_history = []
HISTORY_PATH = Path("data") / "prediction_history.json"

def _load_history_on_startup():
    try:
        HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        if HISTORY_PATH.exists():
            txt = HISTORY_PATH.read_text(encoding="utf-8")
            import json as _json
            data = _json.loads(txt)
            if isinstance(data, list):
                prediction_history.clear()
                prediction_history.extend(data)
    except Exception:
        pass

def _record_prediction(pred: dict, max_items: int = 50):
    try:
        # store minimal record: label, mtime, file
        label = None
        if isinstance(pred.get('result'), dict):
            label = pred['result'].get('pred_label')
        if not label:
            label = pred.get('file') or pred.get('path') or 'unknown'
        rec = {
            'label': label,
            'mtime': pred.get('mtime') or pred.get('result', {}).get('timestamp') or None,
        }
        prediction_history.append(rec)
        # trim
        if len(prediction_history) > max_items:
            del prediction_history[0: len(prediction_history) - max_items]
        try:
            HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
            HISTORY_PATH.write_text(json.dumps(prediction_history[-max_items:], ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
    except Exception:
        pass


async def _uploads_watcher(poll_seconds: float = 1.0):
    """Background task: watch `data/uploads` for new files and run prediction."""
    global processed_uploads, latest_prediction, predictor
    uploads_dir = Path("data") / "uploads"
    while True:
        try:
            if uploads_dir.exists():
                for p in sorted(uploads_dir.iterdir(), key=lambda x: x.stat().st_mtime):
                    if not p.is_file():
                        continue
                    key = str(p.resolve())
                    if key in processed_uploads:
                        continue
                    # run prediction
                    if predictor is not None:
                        try:
                            res = predictor.predict_file(str(p))
                            latest_prediction = {
                                "file": p.name,
                                "path": str(p),
                                "mtime": p.stat().st_mtime,
                                "result": res,
                            }
                            try:
                                _record_prediction(latest_prediction)
                            except Exception:
                                pass
                        except Exception:
                            latest_prediction = {"file": p.name, "error": "predict_failed"}
                    processed_uploads.add(key)
        except Exception:
            pass
        await asyncio.sleep(poll_seconds)


@app.on_event("startup")
async def load_model():
    global predictor
    predictor = TwoStagePredictor()
    # start background watcher to auto-predict new uploads
    try:
        asyncio.get_event_loop().create_task(_uploads_watcher())
    except Exception:
        pass
    # load persisted history
    try:
        _load_history_on_startup()
    except Exception:
        pass


def _save_uploadfile_to(path: Path, upload: UploadFile):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        shutil.copyfileobj(upload.file, f)


@app.post("/predict_file")
async def predict_file(file: UploadFile = File(...)):
    """Accept a full audio file (wav) and return inference result."""
    tmp = Path(tempfile.gettempdir()) / f"halo_upload_{uuid.uuid4().hex}.wav"
    _save_uploadfile_to(tmp, file)

    # persist a copy in data/uploads for visibility
    uploads_dir = Path("data") / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    saved = uploads_dir / safe_name
    try:
        shutil.copy(tmp, saved)
    except Exception:
        # fallback: try writing directly from upload (if tmp copy failed)
        try:
            file.file.seek(0)
            with saved.open("wb") as f:
                shutil.copyfileobj(file.file, f)
        except Exception:
            pass

    if predictor is None:
        return JSONResponse({"error": "Model not loaded"}, status_code=500)

    # run prediction on the saved copy (prefer persisted copy for traceability)
    target_path = str(saved) if saved.exists() else str(tmp)
    try:
        result = predictor.predict_file(target_path)
        # update latest_prediction and processed set
        try:
            processed_uploads.add(str(Path(target_path).resolve()))
        except Exception:
            pass
        global latest_prediction
        try:
            latest_prediction = {
                "file": Path(target_path).name,
                "path": target_path,
                "mtime": Path(target_path).stat().st_mtime,
                "result": result,
            }
            try:
                _record_prediction(latest_prediction)
            except Exception:
                pass
        except Exception:
            latest_prediction = {"file": Path(target_path).name, "result": result}
    except Exception as e:
        return JSONResponse({"error": f"prediction_failed: {e}"}, status_code=500)
    try:
        tmp.unlink()
    except Exception:
        pass
    return result


@app.post("/upload_chunk")
async def upload_chunk(
    chunk: UploadFile = File(...),
    session_id: Optional[str] = Form(None),
    chunk_index: int = Form(...),
    final: bool = Form(False),
):
    if session_id is None:
        session_id = uuid.uuid4().hex

    base = Path(tempfile.gettempdir()) / "halo_chunks" / session_id
    base.mkdir(parents=True, exist_ok=True)

    # Save chunk file with zero-padded index for correct ordering
    chunk_path = base / f"chunk_{chunk_index:06d}.bin"
    _save_uploadfile_to(chunk_path, chunk)

    if not final:
        return {"session_id": session_id, "status": "chunk_received"}

    # final chunk: assemble
    assembled = base / "assembled.wav"
    with assembled.open("wb") as out_f:
        for p in sorted(base.glob("chunk_*.bin")):
            with p.open("rb") as inf:
                shutil.copyfileobj(inf, out_f)

    if predictor is None:
        return JSONResponse({"error": "Model not loaded"}, status_code=500)

    # persist assembled into data/uploads so chunked uploads behave like full uploads
    uploads_dir = Path("data") / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{assembled.name}"
    saved = uploads_dir / safe_name
    try:
        shutil.copy(assembled, saved)
    except Exception:
        try:
            # fallback: try streaming copy
            with assembled.open('rb') as inf, saved.open('wb') as outf:
                shutil.copyfileobj(inf, outf)
        except Exception:
            # if persisting fails, continue and predict from assembled
            saved = assembled

    # choose prediction target (prefer persisted copy)
    target_path = str(saved) if saved.exists() else str(assembled)

    try:
        result = predictor.predict_file(target_path)
    except Exception as e:
        # cleanup temp chunks
        try:
            shutil.rmtree(base)
        except Exception:
            pass
        return JSONResponse({"error": f"prediction_failed: {e}"}, status_code=500)

    # cleanup temp chunk folder (assembled copy may remain if we persisted it)
    try:
        shutil.rmtree(base)
    except Exception:
        pass

    try:
        processed_uploads.add(str(Path(target_path).resolve()))
    except Exception:
        pass

    # update latest_prediction and persist history using the persisted copy (if present)
    try:
        global latest_prediction
        chosen = Path(target_path)
        latest_prediction = {
            "file": chosen.name,
            "path": str(chosen),
            "mtime": chosen.stat().st_mtime,
            "result": result,
        }
        try:
            _record_prediction(latest_prediction)
        except Exception:
            pass
    except Exception:
        pass

    return result


# Simple Gradio demo mounted at /gradio
io = gr.Interface(lambda x: "Hello, " + x + "!", "textbox", "textbox")
gr.mount_gradio_app(app, io, path="/gradio")


@app.get("/predict_sample")
def predict_sample():
    """Run prediction on a fixed test wav in `data/test/burping` and return result."""
    sample_path = Path("data") / "test" / "burping" / "232c.wav"

    if not sample_path.exists():
        return JSONResponse({"error": f"Sample not found: {sample_path}"}, status_code=404)

    if predictor is None:
        return JSONResponse({"error": "Model not loaded"}, status_code=500)

    result = predictor.predict_file(str(sample_path))
    return result


@app.get("/predict_latest")
def predict_latest():
    """Run prediction on the most recently persisted uploaded file in `data/uploads`."""
    uploads_dir = Path("data") / "uploads"
    if not uploads_dir.exists():
        return JSONResponse({"error": "no uploads found"}, status_code=404)

    files = sorted([p for p in uploads_dir.iterdir() if p.is_file()], key=lambda x: x.stat().st_mtime, reverse=True)
    if not files:
        return JSONResponse({"error": "no uploaded files"}, status_code=404)

    latest = files[0]
    if predictor is None:
        return JSONResponse({"error": "Model not loaded"}, status_code=500)

    result = predictor.predict_file(str(latest))
    try:
        # also mark processed
        processed_uploads.add(str(latest.resolve()))
    except Exception:
        pass
    # update latest_prediction
    try:
        global latest_prediction
        latest_prediction = {
            "file": latest.name,
            "path": str(latest),
            "mtime": latest.stat().st_mtime,
            "result": result,
        }
        try:
            _record_prediction(latest_prediction)
        except Exception:
            pass
    except Exception:
        pass
    return JSONResponse(content=result)



@app.get("/demo", response_class=HTMLResponse)
def demo_page():
    """Serve a small static page to trigger `/predict_sample` and show JSON."""
    p = Path("static") / "predict.html"
    if not p.exists():
        return HTMLResponse("<h1>Demo not found</h1>", status_code=404)
    return HTMLResponse(p.read_text(encoding="utf-8"))


@app.get("/studio", response_class=HTMLResponse)
def studio_page():
    p = Path("static") / "studio.html"
    if not p.exists():
        return HTMLResponse("<h1>Studio not found</h1>", status_code=404)
    return HTMLResponse(p.read_text(encoding="utf-8"))


@app.get("/uploaded_files")
def uploaded_files():
    """Return a list of persisted uploaded wav files in `data/uploads`."""
    uploads_dir = Path("data") / "uploads"
    if not uploads_dir.exists():
        return {"files": []}

    files = []
    for p in sorted(uploads_dir.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        if p.is_file():
            stat = p.stat()
            files.append({
                "name": p.name,
                "size": stat.st_size,
                "mtime": stat.st_mtime,
                "path": str(p),
            })

    return {"files": files}


@app.post("/vitals")
async def vitals(request: Request):
    """Accept a vitals JSON payload and return it back (echo)."""
    try:
        payload = await request.json()
    except Exception:
        body = await request.body()
        try:
            payload = json.loads(body.decode('utf-8') if isinstance(body, (bytes, bytearray)) else body)
        except Exception:
            return JSONResponse({"error": "invalid json"}, status_code=400)

    global latest_vitals
    try:
        latest_vitals = dict(payload)
    except Exception:
        latest_vitals = payload
    try:
        print(f"[VITALS] received: {latest_vitals}")
    except Exception:
        pass
    return JSONResponse(content=payload)


@app.post("/battery")
async def battery(request: Request):
    try:
        payload = await request.json()
    except Exception:
        body = await request.body()
        try:
            payload = json.loads(body.decode('utf-8') if isinstance(body, (bytes, bytearray)) else body)
        except Exception:
            return JSONResponse({"error": "invalid json"}, status_code=400)

    global latest_battery
    try:
        latest_battery = dict(payload)
    except Exception:
        latest_battery = payload
    try:
        print(f"[BATTERY] received: {latest_battery}")
    except Exception:
        pass
    return JSONResponse(content=payload)


@app.get("/latest_vitals")
def get_latest_vitals():
    if latest_vitals is None:
        return Response(status_code=204)
    return JSONResponse(content=latest_vitals)


@app.get("/latest_battery")
def get_latest_battery():
    if latest_battery is None:
        return Response(status_code=204)
    return JSONResponse(content=latest_battery)


@app.get("/latest_prediction")
def get_latest_prediction():
    if latest_prediction is None:
        return Response(status_code=204)
    return JSONResponse(content=latest_prediction)


@app.get('/prediction_history')
def prediction_history_list(limit: int = 20):
    # return last `limit` predictions, newest first
    try:
        items = list(prediction_history)[-limit:]
        items = list(reversed(items))
        return JSONResponse({'history': items})
    except Exception:
        return JSONResponse({'history': []})


@app.post('/clear_prediction_history')
def clear_prediction_history():
    """Clear stored prediction history (Cries)."""
    try:
        global prediction_history
        prediction_history.clear()
        # also clear processed uploads so existing files are re-processed
        try:
            global processed_uploads
            processed_uploads.clear()
        except Exception:
            pass
        # remove persisted history file
        try:
            if HISTORY_PATH.exists():
                HISTORY_PATH.unlink()
        except Exception:
            pass
        # remove persisted uploaded wavs so we truly start fresh
        try:
            uploads_dir = Path('data') / 'uploads'
            if uploads_dir.exists():
                for p in uploads_dir.iterdir():
                    try:
                        if p.is_file():
                            p.unlink()
                    except Exception:
                        pass
        except Exception:
            pass
        # clear latest prediction
        try:
            global latest_prediction
            latest_prediction = None
        except Exception:
            pass
        return JSONResponse({'status': 'ok', 'cleared': True})
    except Exception:
        return JSONResponse({'status': 'error', 'cleared': False}, status_code=500)