"""Importers for text and Netpbm images (PGM/PPM)."""
from pathlib import Path
from .errors import ImportFormatError
from .image_preprocess import GrayImage, rgb_to_gray
def detect_format(data):
    if isinstance(data,str): return "text"
    if data[:2]==b"P2" or data[:2]==b"P5": return "pgm"
    if data[:2]==b"P3" or data[:2]==b"P6": return "ppm"
    if data[:4]==b"%PDF": return "pdf"
    if data[:8]==b"\x89PNG\r\n\x1a\n": return "png"
    if data[:3]==b"\xff\xd8\xff": return "jpeg"
    try:
        data.decode("utf-8"); return "text"
    except Exception:
        return "binary"
def _tokens(data):
    # strip comments for ascii netpbm header parsing (ascii variants)
    text=data.decode("ascii",errors="ignore")
    lines=[]
    for line in text.splitlines():
        if "#" in line: line=line[:line.index("#")]
        lines.append(line)
    return " ".join(lines).split()
def parse_pgm(data):
    if data[:2]==b"P2":
        toks=_tokens(data); magic,w,h,maxv=toks[0],int(toks[1]),int(toks[2]),int(toks[3])
        vals=[int(x)*255//maxv for x in toks[4:4+w*h]]
        if len(vals)<w*h: raise ImportFormatError("truncated PGM")
        return GrayImage([vals[i*w:(i+1)*w] for i in range(h)])
    if data[:2]==b"P5":
        # header: magic, width, height, maxval each whitespace separated, single ws before raster
        parts=[]; i=0
        while len(parts)<4:
            while i<len(data) and chr(data[i]).isspace(): i+=1
            if data[i:i+1]==b"#":
                while i<len(data) and data[i] not in (10,13): i+=1
                continue
            start=i
            while i<len(data) and not chr(data[i]).isspace(): i+=1
            parts.append(data[start:i].decode())
        i+=1; w,h,maxv=int(parts[1]),int(parts[2]),int(parts[3])
        raster=data[i:i+w*h]
        if len(raster)<w*h: raise ImportFormatError("truncated PGM")
        vals=[v*255//maxv for v in raster]
        return GrayImage([vals[r*w:(r+1)*w] for r in range(h)])
    raise ImportFormatError("not a PGM file")
def parse_ppm(data):
    if data[:2]==b"P3":
        toks=_tokens(data); w,h,maxv=int(toks[1]),int(toks[2]),int(toks[3])
        vals=[int(x)*255//maxv for x in toks[4:4+w*h*3]]
        if len(vals)<w*h*3: raise ImportFormatError("truncated PPM")
        rgb=[]
        for r in range(h):
            row=[]
            for c in range(w):
                idx=(r*w+c)*3; row.append(tuple(vals[idx:idx+3]))
            rgb.append(row)
        return rgb_to_gray(rgb)
    if data[:2]==b"P6":
        parts=[]; i=0
        while len(parts)<4:
            while i<len(data) and chr(data[i]).isspace(): i+=1
            start=i
            while i<len(data) and not chr(data[i]).isspace(): i+=1
            parts.append(data[start:i].decode())
        i+=1; w,h,maxv=int(parts[1]),int(parts[2]),int(parts[3])
        raster=data[i:i+w*h*3]
        if len(raster)<w*h*3: raise ImportFormatError("truncated PPM")
        rgb=[]
        for r in range(h):
            row=[]
            for c in range(w):
                idx=(r*w+c)*3; row.append(tuple(v*255//maxv for v in raster[idx:idx+3]))
            rgb.append(row)
        return rgb_to_gray(rgb)
    raise ImportFormatError("not a PPM file")
def load_image_bytes(data):
    fmt=detect_format(data)
    if fmt=="pgm": return parse_pgm(data)
    if fmt=="ppm": return parse_ppm(data)
    raise ImportFormatError(f"unsupported image format for stdlib importer: {fmt}")
def load_text_file(path):
    return Path(path).read_text(encoding="utf-8",errors="replace")
def write_pgm(image,path):
    lines=[f"P2",f"{image.width} {image.height}","255"]
    lines+=[" ".join(str(v) for v in row) for row in image.pixels]
    Path(path).write_text("\n".join(lines)+"\n",encoding="utf-8")
    return str(path)
