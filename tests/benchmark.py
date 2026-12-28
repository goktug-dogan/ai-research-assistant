"""Run real paired LLM experiments, producing raw outputs and a reviewable CSV."""
import csv,json,sys,datetime
from pathlib import Path
from app.documents import extract
from app.engine import run
from app.llm import LLM,ModelError
ROOT=Path(__file__).resolve().parents[1]
def main():
    model=LLM()
    if model.mode!="live":
        print("Canlı benchmark için .env dosyasında LLM_MODE=live ve model bağlantısı tanımlayın. Demo çıktısı model sonucu olarak kaydedilmez.")
        return 2
    chunks=[c for i,p in enumerate(sorted((ROOT/"data").glob("study_*.txt")),1) for c in extract(p.name,p.read_bytes(),f"D{i}")]
    scenarios=json.loads((ROOT/"tests/scenarios.json").read_text(encoding="utf-8"))
    rows=[];raw=[]
    for s in scenarios:
        for version in ("baseline","optimized"):
            try:
                r=run(s["question"],chunks,s["task"],version,llm=model)
                hit=sum(t.casefold() in r["answer"].casefold() for t in s["terms"])
                rows.append({"id":s["id"],"variant":version,"model":model.model,"term_recall":round(hit/len(s["terms"]),3) if s["terms"] else "", "valid_citations":r["metrics"]["valid_citations"],"rejected_citations":r["rejected_citations"],"latency_ms":r["metrics"]["latency_ms"],"input_tokens":r["metrics"]["input_tokens"],"output_tokens":r["metrics"]["output_tokens"],"model_calls":r["metrics"]["model_calls"],"correctness_0_2":"","groundedness_0_2":"","completeness_0_2":"","error":""})
                raw.append({"scenario":s,"response":r})
                print(s["id"],version,"OK")
            except (ModelError,ValueError) as e:
                rows.append({"id":s["id"],"variant":version,"model":model.model,"error":str(e)})
                raw.append({"scenario":s,"variant":version,"error":str(e)})
                print(s["id"],version,"ERROR",e)
    target=ROOT/"results";target.mkdir(exist_ok=True)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    (target/f"live_{stamp}.json").write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding="utf-8")
    fields=["id","variant","model","term_recall","valid_citations","rejected_citations","latency_ms","input_tokens","output_tokens","model_calls","correctness_0_2","groundedness_0_2","completeness_0_2","error"]
    with (target/f"live_{stamp}.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    print("Raw outputs and scoring sheet saved in results/.")
    return 1 if any(r.get("error") for r in rows) else 0
if __name__=="__main__": sys.exit(main())
