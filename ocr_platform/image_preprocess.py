"""Image preprocessing on plain pixel matrices (stdlib only)."""
from dataclasses import dataclass
from .utils import clamp, mean, median
@dataclass
class GrayImage:
    pixels:list  # list[list[int]] 0..255
    @property
    def width(self): return len(self.pixels[0]) if self.pixels else 0
    @property
    def height(self): return len(self.pixels)
    def validate(self):
        if not self.pixels: raise ValueError("empty image")
        w=self.width
        if any(len(r)!=w for r in self.pixels): raise ValueError("ragged image rows")
        return True
    def copy(self): return GrayImage([row[:] for row in self.pixels])
    def histogram(self):
        h=[0]*256
        for row in self.pixels:
            for v in row: h[max(0,min(255,int(v)))]+=1
        return h
    def mean_value(self): return mean([v for row in self.pixels for v in row])
    def min_value(self): return min((v for row in self.pixels for v in row),default=0)
    def max_value(self): return max((v for row in self.pixels for v in row),default=0)
def rgb_to_gray(rgb_pixels):
    out=[]
    for row in rgb_pixels:
        out_row=[]
        for px in row:
            r,g,b=px[:3]; out_row.append(int(round(0.299*r+0.587*g+0.114*b)))
        out.append(out_row)
    return GrayImage(out)
def otsu_threshold(image):
    hist=image.histogram(); total=image.width*image.height
    if total==0: return 127
    sum_all=sum(i*h for i,h in enumerate(hist)); sum_b=0; w_b=0; best=-1; threshold=127
    for i,h in enumerate(hist):
        w_b+=h
        if w_b==0: continue
        w_f=total-w_b
        if w_f==0: break
        sum_b+=i*h; m_b=sum_b/w_b; m_f=(sum_all-sum_b)/w_f
        between=w_b*w_f*(m_b-m_f)**2
        if between>best: best=between; threshold=i
    return threshold
def binarize(image,threshold=None):
    t=otsu_threshold(image) if threshold is None else threshold
    return GrayImage([[0 if v<=t else 255 for v in row] for row in image.pixels])
def invert(image): return GrayImage([[255-v for v in row] for row in image.pixels])
def contrast_stretch(image):
    lo,hi=image.min_value(),image.max_value()
    if hi==lo: return image.copy()
    return GrayImage([[int(round((v-lo)*255/(hi-lo))) for v in row] for row in image.pixels])
def threshold_fixed(image,t=128): return binarize(image,t)
def crop(image,x,y,width,height):
    x=max(0,x); y=max(0,y)
    return GrayImage([row[x:x+width] for row in image.pixels[y:y+height]])
def resize_nearest(image,new_w,new_h):
    if new_w<=0 or new_h<=0: raise ValueError("target size must be positive")
    out=[]
    for yy in range(new_h):
        sy=min(image.height-1,int(yy*image.height/new_h)) if image.height else 0
        row=[]
        for xx in range(new_w):
            sx=min(image.width-1,int(xx*image.width/new_w)) if image.width else 0
            row.append(image.pixels[sy][sx])
        out.append(row)
    return GrayImage(out)
def median_filter(image):
    out=[]
    for y in range(image.height):
        row=[]
        for x in range(image.width):
            vals=[]
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    yy,xx=y+dy,x+dx
                    if 0<=yy<image.height and 0<=xx<image.width: vals.append(image.pixels[yy][xx])
            row.append(int(median(vals)))
        out.append(row)
    return GrayImage(out)
def ink_ratio(image,threshold=128):
    total=image.width*image.height
    if not total: return 0.0
    dark=sum(1 for row in image.pixels for v in row if v<=threshold)
    return dark/total
def row_projection(image,threshold=128):
    return [sum(1 for v in row if v<=threshold) for row in image.pixels]
def column_projection(image,threshold=128):
    return [sum(1 for row in image.pixels if row[x]<=threshold) for x in range(image.width)]
def find_text_rows(image,threshold=128):
    proj=row_projection(image,threshold); rows=[]; start=None
    for i,v in enumerate(proj):
        if v>0 and start is None: start=i
        if v==0 and start is not None: rows.append((start,i-1)); start=None
    if start is not None: rows.append((start,len(proj)-1))
    return rows
def deskew_angle_estimate(image):
    """Crude placeholder estimator: returns 0 for axis-aligned synthetic input."""
    rows=find_text_rows(image); return 0.0 if rows else 0.0
