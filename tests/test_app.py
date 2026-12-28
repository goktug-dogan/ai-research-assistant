import json, unittest, io
from pathlib import Path
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from app.documents import extract, retrieve
from app.engine import run,parse_structured
from app.llm import ModelError
from app.main import app

ROOT=Path(__file__).resolve().parents[1]
def fixture_chunks():
    return [c for i,p in enumerate(sorted((ROOT/"data").glob("study_*.txt")),1) for c in extract(p.name,p.read_bytes(),f"D{i}")]

class StubLLM:
    """A deterministic test double: NOT a real LLM output."""
    mode="live";model="test-double"
    def __init__(self): self.calls=[]
    def complete(self,messages,json_output=False):
        self.calls.append((messages,json_output))
        payload={"answer":"48 students [D1-p1-c1].","evidence":[{"source_id":"D1-p1-c1","quote":"48 undergraduate students"}],"limitations":[],"status":"supported"}
        return (json.dumps(payload) if json_output else "48 students"),{"latency_ms":1,"input_tokens":50,"output_tokens":12}

class DocumentTests(unittest.TestCase):
    def test_extract_metadata(self):
        c=extract("paper.txt",b"Sample evidence.", "D1")[0]
        self.assertEqual((c.id,c.page,c.document),("D1-p1-c1",1,"paper.txt"))
    def test_pdf_page_metadata(self):
        chunks=extract("sample.pdf",(ROOT/"tests/fixtures/sample.pdf").read_bytes(),"D1")
        self.assertEqual([c.page for c in chunks],[1,2])
        self.assertIn("24 participants",chunks[0].text)
        self.assertIn("no control group",chunks[1].text)
    def test_invalid_type(self):
        with self.assertRaises(ValueError): extract("file.exe",b"x","D1")
    def test_empty_pdf(self):
        w=PdfWriter();w.add_blank_page(width=72,height=72);f=io.BytesIO();w.write(f)
        with self.assertRaises(ValueError): extract("empty.pdf",f.getvalue(),"D1")
    def test_retrieval(self):
        self.assertEqual(retrieve("worksheet retrieval tutor",fixture_chunks(),k=1)[0].document,"study_a.txt")
    def test_compare_coverage(self):
        self.assertEqual(len({c.document for c in retrieve("feedback",fixture_chunks(),task="compare")}),2)
    def test_compare_needs_two(self):
        with self.assertRaises(ValueError): run("compare",fixture_chunks()[:1],"compare")

class PromptTests(unittest.TestCase):
    def test_baseline_one_call(self):
        model=StubLLM();r=run("How many?",fixture_chunks(),variant="baseline",llm=model)
        self.assertEqual(len(model.calls),1)
        self.assertFalse(model.calls[0][1]);self.assertEqual(r["status"],"unverified")
    def test_optimized_chaining(self):
        model=StubLLM();r=run("How many students?",fixture_chunks(),llm=model)
        self.assertEqual(len(model.calls),2)
        self.assertTrue(all(c[1] for c in model.calls))
        self.assertEqual(r["metrics"]["valid_citations"],1)
        self.assertEqual(r["metrics"]["input_tokens"],100)
    def test_no_review(self):
        model=StubLLM();run("How many?",fixture_chunks(),llm=model,review=False)
        self.assertEqual(len(model.calls),1)
    def test_reject_invented_evidence(self):
        r=parse_structured(json.dumps({"answer":"Wrong","evidence":[{"source_id":"fake","quote":"48"},{"source_id":"D1-p1-c1","quote":"made up"}],"status":"supported"}),fixture_chunks())
        self.assertEqual(r["rejected_citations"],2);self.assertEqual(r["status"],"partial");self.assertEqual(r["evidence"],[])
    def test_invalid_json(self):
        with self.assertRaises(ModelError): parse_structured("bad json",fixture_chunks())
    def test_demo_label(self):
        from app.llm import LLM
        m=LLM();m.mode="demo";r=run("students",fixture_chunks(),llm=m)
        self.assertEqual(r["mode"],"demo");self.assertEqual(r["metrics"]["model_calls"],0)

class APITests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app);self.sid=self.client.post("/api/sessions").json()["session_id"];self.url=f"/api/sessions/{self.sid}"
    def test_home(self): self.assertEqual(self.client.get("/").status_code,200)
    def test_teacher_facing_labels(self):
        html=self.client.get("/").text
        for value in ("Zero-shot (Baseline)","Role Prompting + Few-shot + Structured Output","A/B Comparison","Prompt Chaining (Evidence Review)","Göktuğ Doğan · 1306220120","Ali Kemal Dilek · 1306230043"):
            self.assertIn(value,html)
        self.assertNotIn("data-example=",html)
        js=self.client.get("/static/app.js").text
        self.assertNotIn("Sonuçları JSON olarak indir",js)
        self.assertNotIn("createObjectURL",js)

    def test_empty_analysis(self):
        self.assertEqual(self.client.post(self.url+"/analyze",json={"question":"What?"}).status_code,400)
    def test_upload_delete(self):
        r=self.client.post(self.url+"/documents",files=[("files",("paper.txt",b"Some research text","text/plain"))]);self.assertEqual(r.status_code,200)
        doc=r.json()[0];self.assertEqual(doc["chunks"],1)
        self.assertEqual(self.client.delete(self.url+"/documents/"+doc["id"]).json(),[])
    def test_session_isolation(self):
        self.client.post(self.url+"/demo")
        other=self.client.post("/api/sessions").json()["session_id"]
        self.assertEqual(self.client.get(f"/api/sessions/{other}/documents").json(),[])
    def test_demo_both(self):
        from unittest.mock import patch
        from app.llm import LLM
        m=LLM();m.mode="demo"
        self.client.post(self.url+"/demo")
        with patch("app.engine.LLM",return_value=m):
            r=self.client.post(self.url+"/analyze",json={"question":"How many students?", "variant":"both"})
        self.assertEqual(r.status_code,200)
        self.assertEqual([v["variant"] for v in r.json()["results"]],["baseline","optimized"])
    def test_bad_file(self):
        self.assertEqual(self.client.post(self.url+"/documents",files=[("files",("wrong.exe",b"x","application/octet-stream"))]).status_code,400)

if __name__=="__main__": unittest.main()
