"""Shared utilities."""
import re, unicodedata, uuid
from datetime import datetime, timezone

def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))
def safe_div(a,b,default=0.0):
    return a/b if b else default
def slugify(text):
    text=unicodedata.normalize("NFKD", text or "").encode("ascii","ignore").decode()
    text=re.sub(r"[^A-Za-z0-9]+","-",text).strip("-").lower()
    return text or "document"
def new_id(prefix="doc"):
    return f"{prefix}-{uuid.uuid4().hex[:12]}"
def utc_now():
    return datetime.now(timezone.utc).isoformat()
def normalize_whitespace(text):
    return re.sub(r"[ \t]+"," ", (text or "").replace("\r\n","\n")).strip()
def tokenize(text):
    return re.findall(r"[A-Za-z0-9À-ÖØ-öø-ÿ\u0600-\u06FF]+", (text or "").lower())
def levenshtein(a,b):
    a,b=a or "",b or ""
    if a==b: return 0
    if not a: return len(b)
    if not b: return len(a)
    prev=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        cur=[i]
        for j,cb in enumerate(b,1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca!=cb)))
        prev=cur
    return prev[-1]
def similarity(a,b):
    if not a and not b: return 1.0
    return 1.0-safe_div(levenshtein(a,b), max(len(a),len(b)),1.0)
def chunked(items,size):
    if size<=0: raise ValueError("size must be positive")
    items=list(items)
    return [items[i:i+size] for i in range(0,len(items),size)]
def mean(values):
    v=list(values); return safe_div(sum(v),len(v))
def median(values):
    v=sorted(values)
    if not v: return 0.0
    m=len(v)//2
    return float(v[m]) if len(v)%2 else (v[m-1]+v[m])/2
def percentile(values,p):
    v=sorted(values)
    if not v: return 0.0
    if p<=0: return float(v[0])
    if p>=100: return float(v[-1])
    idx=(len(v)-1)*p/100; lo=int(idx); hi=min(lo+1,len(v)-1)
    return v[lo]+(v[hi]-v[lo])*(idx-lo)
def truncate(text,limit=80):
    text=text or ""
    return text if len(text)<=limit else text[:max(0,limit-3)]+"..."
