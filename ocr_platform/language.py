"""Language and script detection."""
import re
from .utils import tokenize
STOPWORDS={
 "en":{"the","and","of","to","in","is","for","on","with","as","by","at","an","be","this","that"},
 "es":{"el","la","de","en","y","los","del","las","una","por","con","para","es","al"},
 "fr":{"le","la","de","des","et","en","un","une","du","est","pour","dans","que","sur"},
 "de":{"der","die","und","in","den","von","zu","mit","sich","des","auf","für","ist","im"},
 "pt":{"o","a","de","em","e","do","da","os","para","com","uma","por","que"},
 "it":{"il","di","e","la","per","in","con","del","che","una","dei","le"},
}
def detect_script(text):
    counts={"latin":0,"arabic":0,"cyrillic":0,"greek":0,"hebrew":0,"cjk":0,"devanagari":0}
    for ch in text or "":
        o=ord(ch)
        if o<0x250 and ch.isalpha(): counts["latin"]+=1
        elif 0x600<=o<=0x6FF: counts["arabic"]+=1
        elif 0x400<=o<=0x4FF: counts["cyrillic"]+=1
        elif 0x370<=o<=0x3FF: counts["greek"]+=1
        elif 0x590<=o<=0x5FF: counts["hebrew"]+=1
        elif 0x4E00<=o<=0x9FFF: counts["cjk"]+=1
        elif 0x900<=o<=0x97F: counts["devanagari"]+=1
    best=max(counts,key=counts.get)
    return best if counts[best] else "unknown"
def language_scores(text):
    tokens=tokenize(text); scores={}
    for lang,words in STOPWORDS.items():
        scores[lang]=sum(1 for t in tokens if t in words)
    return scores
def detect_language(text):
    script=detect_script(text)
    if script=="arabic": return "ar"
    if script=="cyrillic": return "ru"
    if script=="greek": return "el"
    if script=="hebrew": return "he"
    if script=="cjk": return "zh"
    if script=="devanagari": return "hi"
    scores=language_scores(text)
    if not scores or max(scores.values())==0: return "unknown" if not tokenize(text) else "en"
    return max(scores,key=scores.get)
def is_rtl_language(lang): return lang in ("ar","he","fa","ur")
def stopword_ratio(text,lang="en"):
    toks=tokenize(text); words=STOPWORDS.get(lang,set())
    return sum(1 for t in toks if t in words)/len(toks) if toks else 0.0
