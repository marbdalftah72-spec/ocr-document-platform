"""Layout analysis: reading order, lines, columns."""
from .models import Line, Block, BoundingBox
def sort_words_reading_order(words):
    return sorted(words,key=lambda w:(round(w.bbox.y/10),w.bbox.x))
def group_words_into_lines(words,y_tolerance=12):
    lines=[]
    for w in sorted(words,key=lambda x:(x.bbox.y,x.bbox.x)):
        placed=False
        for line in lines:
            if abs(line.bbox.center[1]-w.bbox.center[1])<=y_tolerance:
                line.words.append(w); placed=True; break
        if not placed: lines.append(Line([w]))
    for line in lines: line.words.sort(key=lambda w:w.bbox.x)
    return sorted(lines,key=lambda l:l.bbox.y)
def group_lines_into_blocks(lines,gap=30):
    blocks=[]; current=[]
    prev_y=None
    for line in sorted(lines,key=lambda l:l.bbox.y):
        if prev_y is not None and line.bbox.y-prev_y>gap and current:
            blocks.append(Block(current)); current=[]
        current.append(line); prev_y=line.bbox.y2
    if current: blocks.append(Block(current))
    return blocks
def sort_blocks_reading_order(blocks):
    return sorted(blocks,key=lambda b:(round(b.bbox.y/20),b.bbox.x))
def detect_columns(blocks,page_width=1000):
    if not blocks: return 1
    centers=[b.bbox.center[0] for b in blocks]
    left=sum(1 for c in centers if c<page_width*0.4); right=sum(1 for c in centers if c>page_width*0.6)
    return 2 if left and right else 1
def estimate_margins(page):
    words=page.words
    if not words: return {"left":0,"top":0,"right":0,"bottom":0}
    return {"left":min(w.bbox.x for w in words),"top":min(w.bbox.y for w in words),
            "right":page.width-max(w.bbox.x2 for w in words) if page.width else 0,
            "bottom":page.height-max(w.bbox.y2 for w in words) if page.height else 0}
def classify_block(block,page_height=0):
    text=block.text.strip()
    if page_height and block.bbox.y<page_height*0.08: return "header"
    if page_height and block.bbox.y>page_height*0.92: return "footer"
    if len(text)<80 and text.isupper() and text: return "title"
    if "|" in text or "\t" in text: return "table"
    return "text"
def overlapping_blocks(blocks):
    pairs=[]
    for i,a in enumerate(blocks):
        for b in blocks[i+1:]:
            if a.bbox.intersects(b.bbox): pairs.append((a.block_id,b.block_id))
    return pairs
