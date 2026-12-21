"""Confidence scoring and quality."""
from .utils import mean, median, percentile, clamp
def word_confidences(doc): return [w.confidence for w in doc.words]
def mean_confidence(doc): return mean(word_confidences(doc))
def median_confidence(doc): return median(word_confidences(doc))
def confidence_percentile(doc,p): return percentile(word_confidences(doc),p)
def low_confidence_words(doc,threshold=0.6):
    return [w for w in doc.words if w.confidence<threshold]
def high_confidence_ratio(doc,threshold=0.85):
    ws=doc.words; return sum(1 for w in ws if w.confidence>=threshold)/len(ws) if ws else 0.0
def quality_grade(score):
    if score>=0.95: return "A"
    if score>=0.90: return "B"
    if score>=0.80: return "C"
    if score>=0.65: return "D"
    return "F"
def calibrate(confidence,temperature=1.0):
    if temperature<=0: raise ValueError("temperature positive")
    c=clamp(confidence,0.001,0.999)
    # simple power calibration
    v=c**(1.0/temperature)
    return clamp(v)
def filter_by_confidence(doc,min_confidence):
    for page in doc.pages:
        for block in page.blocks:
            for line in block.lines:
                line.words=[w for w in line.words if w.confidence>=min_confidence]
            block.lines=[l for l in block.lines if l.words]
        page.blocks=[b for b in page.blocks if b.words]
    return doc
def confidence_histogram(doc,bins=10):
    hist=[0]*bins
    for c in word_confidences(doc):
        hist[min(bins-1,int(c*bins))]+=1
    return hist
def page_quality(page):
    return {"page":page.number,"words":page.word_count,"confidence":page.confidence,"grade":quality_grade(page.confidence)}
