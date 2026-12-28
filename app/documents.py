"""Extract text, preserve page metadata, and retrieve relevant chunks."""
from dataclasses import dataclass, asdict
from io import BytesIO
from pathlib import Path
import re, math, unicodedata
from collections import Counter
from pypdf import PdfReader

MAX_BYTES=10*1024*1024
MAX_PAGES=150
MAX_CHUNKS=400
STOP=set("a an and are as at be by for from how in is it of on or that the this to was were what which with why ve bir bu ile için ne nasıl mi mı hangi de da kaç".split())

@dataclass(frozen=True)
class Chunk:
    id: str
    document: str
    page: int
    text: str

    def as_dict(self):
        return asdict(self)

def tokens(text):
    return [w for w in re.findall(r"\w+", unicodedata.normalize("NFKC",text.lower()), re.UNICODE) if len(w)>1 and w not in STOP]

def clean(text):
    return re.sub(r"\s+", " ", text).strip()

def extract(filename, content, doc_id):
    if len(content)>MAX_BYTES:
        raise ValueError("Dosya 10 MB sınırını aşıyor.")
    suffix=Path(filename).suffix.lower()
    if suffix==".pdf":
        reader=PdfReader(BytesIO(content))
        if reader.is_encrypted:
            raise ValueError("Şifreli PDF desteklenmiyor.")
        if len(reader.pages)>MAX_PAGES:
            raise ValueError("PDF en fazla 150 sayfa olabilir.")
        pages=[p.extract_text() or "" for p in reader.pages]
    elif suffix in {".txt",".md"}:
        pages=[content.decode("utf-8-sig")]
    else:
        raise ValueError("PDF, TXT veya MD dosyası yükleyin.")
    chunks=[]
    filename=Path(filename).name
    for p,text in enumerate(pages,1):
        words=clean(text).split()
        for start in range(0,len(words),190):
            segment=" ".join(words[start:start+230])
            if segment:
                chunks.append(Chunk(f"{doc_id}-p{p}-c{len(chunks)+1}",filename,p,segment))
            if start+230>=len(words): break
    if not chunks:
        raise ValueError("Metin çıkarılamadı. Taranmış PDF için önce OCR uygulayın.")
    if len(chunks)>MAX_CHUNKS: raise ValueError("Belge çok uzun; daha küçük parçalara ayırın.")
    return chunks

def score(query, chunks):
    q=Counter(tokens(query))
    docs=[Counter(tokens(c.text)) for c in chunks]
    dfs=Counter(w for d in docs for w in d)
    n=len(chunks)
    return [sum((1+math.log(d[w]))*math.log(1+(n-dfs[w]+0.5)/(dfs[w]+0.5))*min(q[w],2) for w in q if d[w]) for d in docs]

def retrieve(query, chunks, task="qa", k=10):
    if not chunks: return []
    groups={}
    for c in chunks: groups.setdefault(c.document,[]).append(c)
    scores=dict(zip((c.id for c in chunks),score(query,chunks)))
    ranked=sorted(chunks,key=lambda c:scores[c.id],reverse=True)
    if task in {"summary","compare"}:
        # Ensure document coverage and spread selected passages through each document.
        quota=max(1,k//len(groups))
        out=[]
        for group in groups.values():
            if task=="summary":
                count=min(quota,len(group))
                indices=([0] if count==1 else [round(i*(len(group)-1)/(count-1)) for i in range(count)])
                out.extend(group[i] for i in indices)
            else:
                out.extend(sorted(group,key=lambda c:scores[c.id],reverse=True)[:quota])
        return out[:k]
    return ranked[:k]
