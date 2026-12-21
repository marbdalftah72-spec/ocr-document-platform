"""Inverted-index full-text search."""
import math
from collections import Counter, defaultdict
from .utils import tokenize
from .errors import SearchError
class InvertedIndex:
    def __init__(self):
        self.postings=defaultdict(dict)  # term -> doc_id -> count
        self.doc_lengths={}; self.titles={}; self.texts={}
    def add_document(self,doc):
        self.remove_document(doc.document_id)
        tokens=tokenize(doc.text); counts=Counter(tokens)
        self.doc_lengths[doc.document_id]=len(tokens); self.titles[doc.document_id]=doc.title; self.texts[doc.document_id]=doc.text
        for term,count in counts.items(): self.postings[term][doc.document_id]=count
    def remove_document(self,doc_id):
        if doc_id not in self.doc_lengths: return False
        for term in list(self.postings):
            self.postings[term].pop(doc_id,None)
            if not self.postings[term]: del self.postings[term]
        self.doc_lengths.pop(doc_id,None); self.titles.pop(doc_id,None); self.texts.pop(doc_id,None)
        return True
    def __len__(self): return len(self.doc_lengths)
    def vocabulary_size(self): return len(self.postings)
    def term_frequency(self,term,doc_id): return self.postings.get(term.lower(),{}).get(doc_id,0)
    def search(self,query,mode="and",limit=10):
        terms=tokenize(query)
        if not terms: raise SearchError("empty query")
        if mode not in ("and","or"): raise SearchError("mode must be and/or")
        candidates=None
        for term in terms:
            docs=set(self.postings.get(term,{}))
            candidates=docs if candidates is None else (candidates & docs if mode=="and" else candidates | docs)
        results=[]
        n=max(1,len(self.doc_lengths))
        for doc_id in candidates or set():
            score=0.0
            for term in terms:
                tf=self.term_frequency(term,doc_id)
                df=len(self.postings.get(term,{}))
                idf=math.log((n+1)/(df+1))+1 if df else 0
                score+=tf*idf
            results.append({"document_id":doc_id,"title":self.titles.get(doc_id,""),"score":round(score,4),
                            "snippet":self.snippet(doc_id,terms)})
        results.sort(key=lambda r:-r["score"])
        return results[:limit]
    def phrase_search(self,phrase,limit=10):
        phrase=(phrase or "").lower().strip()
        if not phrase: raise SearchError("empty phrase")
        out=[]
        for doc_id,text in self.texts.items():
            count=text.lower().count(phrase)
            if count: out.append({"document_id":doc_id,"title":self.titles.get(doc_id,""),"score":count,"snippet":self.snippet(doc_id,tokenize(phrase))})
        return sorted(out,key=lambda r:-r["score"])[:limit]
    def snippet(self,doc_id,terms,width=90):
        text=self.texts.get(doc_id,"").replace("\n"," ")
        low=text.lower(); pos=-1
        for t in terms:
            pos=low.find(t.lower())
            if pos>=0: break
        if pos<0: return text[:width]
        start=max(0,pos-30); return ("..." if start else "")+text[start:start+width]+("..." if start+width<len(text) else "")
    def stats(self): return {"documents":len(self),"terms":self.vocabulary_size(),"total_tokens":sum(self.doc_lengths.values())}
