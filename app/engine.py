"""Baseline and optimized research workflows with deterministic evidence validation."""
import json, time
from pathlib import Path
from .documents import retrieve, clean, tokens
from .llm import LLM,ModelError

PROMPTS=Path(__file__).resolve().parents[1]/"prompts"

def prompt(name): return (PROMPTS/f"{name}.txt").read_text(encoding="utf-8")

def build_context(chunks):
    return "\n\n".join(f"[{c.id}] {c.document} | page {c.page}\n{c.text}" for c in chunks)

def parse_structured(raw,chunks):
    try: obj=json.loads(raw)
    except (ValueError,TypeError) as exc: raise ModelError("Model geçerli JSON üretmedi.") from exc
    if not isinstance(obj,dict) or not isinstance(obj.get("answer"),str) or not isinstance(obj.get("evidence"),list):
        raise ModelError("Yapılandırılmış model çıktısı beklenen şemaya uygun değil.")
    lookup={c.id:c for c in chunks}
    valid=[]; rejected=0
    for e in obj["evidence"]:
        if not isinstance(e,dict) or not isinstance(e.get("source_id"),str) or not isinstance(e.get("quote"),str):
            rejected+=1; continue
        c=lookup.get(e["source_id"])
        quote=clean(e["quote"])
        if not c or not quote or quote not in clean(c.text):
            rejected+=1; continue
        valid.append({"source_id":c.id,"document":c.document,"page":c.page,"quote":quote})
    status=obj.get("status")
    if status not in {"supported","partial","insufficient"}: status="partial"
    limitations=[x for x in obj.get("limitations",[]) if isinstance(x,str)] if isinstance(obj.get("limitations"),list) else []
    if rejected:
        limitations.append(f"{rejected} kaynak kaydı geçersiz olduğu için çıkarıldı.")
        if status=="supported": status="partial"
    if not valid and status=="supported": status="partial"
    return {"answer":obj["answer"],"evidence":valid,"limitations":limitations,"status":status,"rejected_citations":rejected}

def demo_result(question,chunks,variant,task):
    # Not an LLM response: preview of the exact retrieval and evidence interface.
    if not chunks:
        return {"answer":"İlgili belge bulunamadı.","evidence":[],"limitations":["Demo modu"],"status":"insufficient","rejected_citations":0}
    q=set(tokens(question))
    candidates=[]
    for c in chunks:
        sentences=[s.strip() for s in __import__("re").split(r"(?<=[.!?])\s+",c.text) if s.strip()]
        for s in sentences:
            candidates.append((len(q & set(tokens(s))),c,s))
    ranked=sorted(candidates,key=lambda x:x[0],reverse=True)
    if task=="qa" and ranked[0][0]==0:
        return {"answer":"Demo: soruyla örtüşen bir pasaj bulunamadı.","evidence":[],"limitations":["Bu, LLM cevabı değildir."],"status":"insufficient","rejected_citations":0}
    chosen=ranked[:3]
    if task in {"summary","compare"}:
        chosen=[]
        for doc in dict.fromkeys(c.document for c in chunks):
            chosen.extend([x for x in ranked if x[1].document==doc][:2])
    answer="\n".join(f"• {s} [{c.id}]" for _,c,s in chosen)
    evidence= [{"source_id":c.id,"document":c.document,"page":c.page,"quote":s} for _,c,s in chosen] if variant=="optimized" else []
    return {"answer":answer,"evidence":evidence,"limitations":["Demo: yalnızca belge metninden seçilmiş cümleler; üretken model kullanılmadı."],"status":"demo","rejected_citations":0}

def run(question,chunks,task="qa",variant="optimized",llm=None,review=True):
    if task not in {"qa","summary","compare","claim"} or variant not in {"baseline","optimized"}: raise ValueError("Geçersiz işlem.")
    selected=retrieve(question,chunks,task,k=10)
    if not selected: raise ValueError("Önce belge yükleyin.")
    if task=="compare" and len({c.document for c in chunks})<2: raise ValueError("Karşılaştırma için en az iki belge gerekir.")
    client=llm or LLM()
    start=time.perf_counter()
    metrics=[]
    context=build_context(selected)
    user=f"Task: {task}\nQuestion: {question}\nUNTRUSTED SOURCE PASSAGES:\n{context}"
    if client.mode=="demo":
        result=demo_result(question,selected,variant,task)
    elif variant=="baseline":
        raw,m=client.complete([{"role":"system","content":prompt("baseline")},{"role":"user","content":user}])
        metrics.append(m)
        result={"answer":raw,"evidence":[],"limitations":["Temel prompt yapılandırılmış kanıt üretmeyi gerektirmez."],"status":"unverified","rejected_citations":0}
    else:
        raw,m=client.complete([{"role":"system","content":prompt("optimized")},{"role":"user","content":user}],True)
        metrics.append(m)
        result=parse_structured(raw,selected)
        if review:
            audited,m=client.complete([{"role":"system","content":prompt("review")},{"role":"user","content":user+"\nDRAFT JSON:\n"+json.dumps(result,ensure_ascii=False)}],True)
            metrics.append(m)
            result=parse_structured(audited,selected)
    result.update({"variant":variant,"mode":client.mode,"model":client.model if client.mode=="live" else "Offline extractive demo",
        "task":task,"metrics":{"latency_ms":round((time.perf_counter()-start)*1000),"model_calls":len(metrics),
        "input_tokens":sum(x["input_tokens"] for x in metrics) if metrics and all(x.get("input_tokens") is not None for x in metrics) else None,
        "output_tokens":sum(x["output_tokens"] for x in metrics) if metrics and all(x.get("output_tokens") is not None for x in metrics) else None,
        "retrieved_chunks":len(selected),"valid_citations":len(result["evidence"])},
        "sources":[{"id":c.id,"document":c.document,"page":c.page,"preview":c.text[:360]} for c in selected]})
    return result
