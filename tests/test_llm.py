"""HTTP contract tests with mocked transport, not real model outputs."""
import io,json,unittest
from unittest.mock import patch
from app.llm import LLM,RESEARCH_SCHEMA

class OllamaContractTests(unittest.TestCase):
    @patch.dict("os.environ",{"LLM_MODE":"live","LLM_PROVIDER":"ollama","LLM_BASE_URL":"http://127.0.0.1:11434","LLM_MODEL":"qwen3:8b","OLLAMA_NUM_CTX":"8192","OLLAMA_NUM_PREDICT":"1600"},clear=True)
    @patch("app.llm.urllib.request.urlopen")
    def test_schema_and_token_metrics(self,mock_open):
        mock_open.return_value=io.BytesIO(json.dumps({"message":{"content":"{}"},"prompt_eval_count":42,"eval_count":12}).encode())
        answer,metrics=LLM().complete([{"role":"user","content":"test"}],json_output=True)
        req=mock_open.call_args.args[0]
        payload=json.loads(req.data)
        self.assertEqual(req.full_url,"http://127.0.0.1:11434/api/chat")
        self.assertEqual(payload["model"],"qwen3:8b")
        self.assertEqual(payload["format"],RESEARCH_SCHEMA)
        self.assertFalse(payload["stream"])
        self.assertFalse(payload["think"])
        self.assertEqual(payload["options"]["num_ctx"],8192)
        self.assertNotIn("Authorization",req.headers)
        self.assertEqual((metrics["input_tokens"],metrics["output_tokens"]),(42,12))
        self.assertEqual(answer,"{}")

    @patch.dict("os.environ",{"LLM_MODE":"live","LLM_PROVIDER":"ollama"},clear=True)
    @patch("app.llm.urllib.request.urlopen")
    def test_zero_shot_no_schema(self,mock_open):
        mock_open.return_value=io.BytesIO(b'{"message":{"content":"plain answer"}}')
        answer,_=LLM().complete([{"role":"user","content":"test"}])
        self.assertNotIn("format",json.loads(mock_open.call_args.args[0].data))
        self.assertEqual(answer,"plain answer")
