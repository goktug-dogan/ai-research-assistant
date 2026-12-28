"""Small configurable OpenAI-compatible chat client; no secrets in browser."""
import json, os, time, urllib.request, urllib.error
from dotenv import load_dotenv
load_dotenv()

class ModelError(Exception): pass

class LLM:
    def __init__(self):
        self.mode=os.getenv("LLM_MODE","demo").lower()
        self.base=os.getenv("LLM_BASE_URL","https://api.openai.com/v1").rstrip("/")
        self.model=os.getenv("LLM_MODEL","gpt-4o-mini")
        self.key=os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY","")
        self.timeout=float(os.getenv("LLM_TIMEOUT","60"))
        if self.mode not in {"live","demo"}: raise ModelError("LLM_MODE demo veya live olmalıdır.")

    def complete(self, messages, json_output=False):
        if self.mode!="live": raise ModelError("Canlı model etkin değil.")
        if "api.openai.com" in self.base and not self.key:
            raise ModelError("LLM_API_KEY eksik. .env dosyasını yapılandırın.")
        payload={"model":self.model,"messages":messages,"temperature":0.1}
        if json_output: payload["response_format"]={"type":"json_object"}
        headers={"Content-Type":"application/json"}
        if self.key: headers["Authorization"]="Bearer "+self.key
        req=urllib.request.Request(self.base+"/chat/completions",json.dumps(payload).encode(),headers)
        start=time.perf_counter()
        try:
            with urllib.request.urlopen(req,timeout=self.timeout) as response:
                data=json.load(response)
            choice=data["choices"][0]
            output=choice["message"]["content"]
            if not isinstance(output,str) or not output.strip(): raise ModelError("Model boş yanıt döndürdü.")
            usage=data.get("usage") or {}
            return output,{"latency_ms":round((time.perf_counter()-start)*1000),"input_tokens":usage.get("prompt_tokens"),"output_tokens":usage.get("completion_tokens")}
        except urllib.error.HTTPError as e:
            raise ModelError(f"Model sağlayıcısı HTTP {e.code} döndürdü. Anahtarı, modeli ve endpoint'i kontrol edin.") from e
        except (urllib.error.URLError,TimeoutError,KeyError,ValueError,IndexError) as e:
            raise ModelError("Model yanıtı alınamadı. API yapılandırmasını ve bağlantıyı kontrol edin.") from e
