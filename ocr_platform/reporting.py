"""Reporting subsystem."""
from collections import Counter
from .confidence import quality_grade, low_confidence_words, confidence_histogram, page_quality
from .utils import tokenize, mean
def document_report(doc):
    tokens=tokenize(doc.text); freq=Counter(tokens)
    return {"document_id":doc.document_id,"title":doc.title,"language":doc.language,
      "pages":doc.page_count,"words":doc.word_count,"characters":doc.char_count,
      "confidence":round(doc.confidence,4),"grade":quality_grade(doc.confidence),
      "low_confidence_words":len(low_confidence_words(doc)),
      "unique_words":len(freq),"top_words":freq.most_common(10),
      "confidence_histogram":confidence_histogram(doc),
      "page_quality":[page_quality(p) for p in doc.pages]}
def document_report_markdown(doc):
    r=document_report(doc)
    lines=[f"# OCR Report: {r['title']}","",f"- Document: `{r['document_id']}`",f"- Language: {r['language']}",
      f"- Pages: {r['pages']}",f"- Words: {r['words']}",f"- Characters: {r['characters']}",
      f"- Confidence: {r['confidence']:.3f} (grade {r['grade']})",f"- Low-confidence words: {r['low_confidence_words']}",
      f"- Unique words: {r['unique_words']}","","## Top words",""]
    lines+=[f"- {w}: {c}" for w,c in r["top_words"]] or ["- (none)"]
    lines+=["","## Pages",""]
    lines+=[f"- Page {p['page']}: {p['words']} words, confidence {p['confidence']:.3f}, grade {p['grade']}" for p in r["page_quality"]]
    return "\n".join(lines)+"\n"
def batch_report(results):
    docs=[r.document if hasattr(r,"document") else r for r in results]
    return {"documents":len(docs),"pages":sum(d.page_count for d in docs),"words":sum(d.word_count for d in docs),
      "avg_confidence":round(mean([d.confidence for d in docs]),4) if docs else 0.0,
      "languages":dict(Counter(d.language for d in docs)),
      "grades":dict(Counter(quality_grade(d.confidence) for d in docs))}
def batch_report_markdown(results):
    r=batch_report(results)
    return (f"# Batch OCR Report\n\n- Documents: {r['documents']}\n- Pages: {r['pages']}\n- Words: {r['words']}\n"
            f"- Average confidence: {r['avg_confidence']:.3f}\n- Languages: {r['languages']}\n- Grades: {r['grades']}\n")
