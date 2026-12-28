"""FastAPI server. Documents are isolated per random browser session, in memory."""
from pathlib import Path
from uuid import uuid4
from threading import RLock
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from .documents import extract, MAX_BYTES
from .engine import run
from .llm import LLM, ModelError

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title="Research Desk",version="1.0.0")
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
sessions={}
lock=RLock()

class AnalysisRequest(BaseModel):
    question: str=Field(min_length=1,max_length=2000)
    task: str="qa"
    variant: str="optimized"
    review: bool=True

def session(sid):
    with lock:
        if sid not in sessions: raise HTTPException(404,"Oturum sona erdi. Sayfayı yenileyin.")
        return sessions[sid]

def inventory(docs):
    return [{"id":key,"name":v[0].document,"chunks":len(v),"pages":max(c.page for c in v)} for key,v in docs.items()]

@app.get("/")
def index(): return FileResponse(ROOT/"static/index.html")

@app.get("/api/status")
def status():
    client=LLM()
    return {"mode":client.mode,"model":client.model if client.mode=="live" else "Offline demo","provider":client.provider,"configured":client.provider=="ollama" or bool(client.key) or "api.openai.com" not in client.base}

@app.post("/api/sessions")
def create_session():
    with lock:
        if len(sessions)>=100: sessions.pop(next(iter(sessions)))
        sid=uuid4().hex; sessions[sid]={}
    return {"session_id":sid}

@app.get("/api/sessions/{sid}/documents")
def list_documents(sid:str): return inventory(session(sid))

@app.post("/api/sessions/{sid}/documents")
def upload(sid:str,files:list[UploadFile]=File(...)):
    docs=session(sid)
    pending={}
    try:
        if len(files)+len(docs)>10: raise ValueError("En fazla 10 belge yüklenebilir.")
        existing={v[0].document for v in docs.values()}
        for f in files:
            name=Path(f.filename or "").name
            if name in existing: raise ValueError(f"Aynı adlı belge zaten var: {name}")
            key="D"+uuid4().hex[:8]
            data=f.file.read(MAX_BYTES+1)
            pending[key]=extract(name,data,key)
            existing.add(name)
        with lock: docs.update(pending)
        return inventory(docs)
    except (ValueError,UnicodeError) as e: raise HTTPException(400,str(e))
    except Exception as e: raise HTTPException(400,"Belge okunamadı. Dosya biçimini kontrol edin.") from e
    finally:
        for f in files: f.file.close()

@app.post("/api/sessions/{sid}/demo")
def add_demo(sid:str):
    docs=session(sid)
    existing={v[0].document for v in docs.values()}
    with lock:
        for p in sorted((ROOT/"data").glob("study_*.txt")):
            if p.name not in existing and len(docs)<10:
                key="D"+uuid4().hex[:8]; docs[key]=extract(p.name,p.read_bytes(),key)
    return inventory(docs)

@app.delete("/api/sessions/{sid}/documents/{doc_id}")
def remove(sid:str,doc_id:str):
    docs=session(sid)
    with lock: docs.pop(doc_id,None)
    return inventory(docs)

@app.post("/api/sessions/{sid}/analyze")
def analyze(sid:str,request:AnalysisRequest):
    with lock: chunks=[c for v in session(sid).values() for c in v]
    try:
        versions=["baseline","optimized"] if request.variant=="both" else [request.variant]
        return {"results":[run(request.question.strip(),chunks,request.task,v,review=request.review) for v in versions]}
    except ValueError as e: raise HTTPException(400,str(e))
    except ModelError as e: raise HTTPException(502,str(e))
