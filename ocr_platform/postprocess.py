"""Text post-processing: cleanup, dehyphenation, spell correction."""
import re
from .utils import levenshtein, normalize_whitespace
COMMON_FIXES={"teh":"the","recieve":"receive","adress":"address","seperate":"separate","occured":"occurred","enviroment":"environment","goverment":"government","accomodate":"accommodate"}
DEFAULT_DICTIONARY=set("the and of to in is for on with document page text ocr scan image file data report chapter section introduction conclusion result method system platform quality language".split())
def normalize_text(text):
    text=(text or "").replace("\u00a0"," ").replace("“",'"').replace("”",'"').replace("‘","'").replace("’","'")
    text=re.sub(r"[ \t]+"," ",text)
    text=re.sub(r"\n{3,}","\n\n",text)
    return text.strip()
def dehyphenate(text):
    return re.sub(r"(\w)-\n(\w)",r"\1\2",text or "")
def fix_common_ocr_errors(text):
    # digit/letter confusions inside words
    def fix_word(m):
        w=m.group(0)
        if any(c.isalpha() for c in w):
            w=w.replace("0","o").replace("1","l").replace("5","s")
        return COMMON_FIXES.get(w.lower(),w)
    return re.sub(r"[A-Za-z0-9]+",fix_word,text or "")
def spell_correct_word(word,dictionary=None,max_distance=2):
    dictionary=dictionary or DEFAULT_DICTIONARY
    low=word.lower()
    if low in dictionary or len(word)<=2: return word
    best=None; best_d=max_distance+1
    for cand in dictionary:
        d=levenshtein(low,cand)
        if d<best_d: best_d=d; best=cand
    if best and best_d<=max_distance:
        return best.capitalize() if word[:1].isupper() else best
    return word
def spell_correct(text,dictionary=None):
    return re.sub(r"[A-Za-z]+",lambda m: spell_correct_word(m.group(0),dictionary),text or "")
def remove_duplicate_lines(text):
    seen=set(); out=[]
    for line in (text or "").splitlines():
        key=line.strip().lower()
        if key and key in seen: continue
        seen.add(key); out.append(line)
    return "\n".join(out)
def fix_spacing_punctuation(text):
    text=re.sub(r"\s+([,.;:!?])",r"\1",text or "")
    text=re.sub(r"([,.;:!?])([A-Za-z])",r"\1 \2",text)
    return text
def clean_text(text,spell=False,dictionary=None):
    text=normalize_text(text); text=dehyphenate(text); text=fix_common_ocr_errors(text)
    text=fix_spacing_punctuation(text)
    if spell: text=spell_correct(text,dictionary)
    return normalize_whitespace(text) if "\n" not in text else text
def extract_numbers(text): return re.findall(r"-?\d+(?:[.,]\d+)?",text or "")
def extract_emails(text): return re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",text or "")
def extract_urls(text): return re.findall(r"https?://[^\s)]+",text or "")
def extract_dates(text): return re.findall(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b",text or "")
