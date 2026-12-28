"""Configurable Ollama native and OpenAI-compatible model clients."""
import json, os, time, urllib.request, urllib.error
from dotenv import load_dotenv
load_dotenv()

RESEARCH_SCHEMA={
    "type":"object",
    "properties":{
        "answer":{"type":"string"},
        "evidence":{"type":"array","items":{"type":"object","properties":{
            "source_id":{"type":"string"},"quote":{"type":"string"}},
            "required":["source_id","quote"],"additionalProperties":False}},
        "limitations":{"type":"array","items":{"type":"string"}},
        "status":{"type":"string","enum":["supported","partial","insufficient"]}
    },
    "required":["answer","evidence","limitations","status"],"additionalProperties":False
}

class ModelError(Exception): pass

class LLM:
    def __init__(self):
        self.mode=os.getenv("LLM_MODE","demo").lower()
        self.provider=os.getenv("LLM_PROVIDER","ollama").lower()
        if self.provider not in {"ollama","openai"}:
            raise ModelError("LLM_PROVIDER ollama veya openai olmalıdır.")
        local=self.provider=="ollama"
        self.base=os.getenv("LLM_BASE_URL","http://127.0.0.1:11434" if local else "https://api.openai.com/v1").rstrip("/")
        self.model=os.getenv("LLM_MODEL","qwen3:8b" if local else "gpt-4o-mini")
        self.key="" if local else (os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY",""))
        self.timeout=float(os.getenv("LLM_TIMEOUT","300" if local else "60"))
        self.context=int(os.getenv("OLLAMA_NUM_CTX","8192"))
        self.max_output=int(os.getenv("OLLAMA_NUM_PREDICT","1600"))
        self.think=os.getenv("OLLAMA_THINK","false").lower() in {"1","true","yes"}
        if self.mode not in {"live","demo"}: raise ModelError("LLM_MODE demo veya live olmalıdır.")

    def complete(self,messages,json_output=False):
        if self.mode!="live": raise ModelError("Canlı model etkin değil.")
        local=self.provider=="ollama"
        if not local and "api.openai.com" in self.base and not self.key:
            raise ModelError("LLM_API_KEY eksik. .env dosyasını yapılandırın.")
        headers={"Content-Type":"application/json"}
        if local:
            endpoint=self.base+"/api/chat"
            payload={"model":self.model,"messages":messages,"stream":False,
                "options":{"temperature":0.1,"num_ctx":self.context,"num_predict":self.max_output}}
            # Qwen3 supports disabling its internal thinking mode. Both strategies use the same setting.
            if self.model.lower().startswith(("qwen3:","qwen3.5:")): payload["think"]=self.think
            if json_output: payload["format"]=RESEARCH_SCHEMA
        else:
            endpoint=self.base+"/chat/completions"
            payload={"model":self.model,"messages":messages,"temperature":0.1}
            if json_output: payload["response_format"]={"type":"json_object"}
            if self.key: headers["Authorization"]="Bearer "+self.key
        req=urllib.request.Request(endpoint,json.dumps(payload).encode(),headers)
        start=time.perf_counter()
        try:
            with urllib.request.urlopen(req,timeout=self.timeout) as response:
                data=json.load(response)
            if local:
                output=data["message"]["content"]
                input_tokens=data.get("prompt_eval_count")
                output_tokens=data.get("eval_count")
            else:
                output=data["choices"][0]["message"]["content"]
                usage=data.get("usage") or {}
                input_tokens=usage.get("prompt_tokens")
                output_tokens=usage.get("completion_tokens")
            if not isinstance(output,str) or not output.strip(): raise ModelError("Model boş yanıt döndürdü.")
            return output,{"latency_ms":round((time.perf_counter()-start)*1000),"input_tokens":input_tokens,"output_tokens":output_tokens}
        except urllib.error.HTTPError as e:
            hint="Ollama çalışıyor mu ve model indirilmiş mi? 'ollama list' ile kontrol edin." if local else "Anahtarı, modeli ve endpoint'i kontrol edin."
            raise ModelError(f"Model sağlayıcısı HTTP {e.code} döndürdü. {hint}") from e
        except (urllib.error.URLError,TimeoutError,KeyError,ValueError,IndexError) as e:
            hint="Ollama sunucusunu ve model adını kontrol edin; CPU kullanıyorsanız LLM_TIMEOUT değerini artırabilirsiniz." if local else "API yapılandırmasını ve bağlantıyı kontrol edin."
            raise ModelError("Model yanıtı alınamadı. "+hint) from e
