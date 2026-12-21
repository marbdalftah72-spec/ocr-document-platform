"""Configuration."""
from dataclasses import dataclass, field
from .errors import ConfigError
@dataclass
class OcrConfig:
    language:str="auto"; min_confidence:float=0.0; dpi:int=300; binarize:bool=True
    spell_correct:bool=False; preserve_layout:bool=True; page_size:str="A4"
    dictionary:list=field(default_factory=list); max_pages:int=1000
    def validate(self):
        errors=[]
        if not (0<=self.min_confidence<=1): errors.append("min_confidence must be in [0,1]")
        if self.dpi<72 or self.dpi>1200: errors.append("dpi must be in [72,1200]")
        if self.max_pages<=0: errors.append("max_pages must be positive")
        if self.page_size not in ("A4","A5","Letter","Legal","custom"): errors.append("unsupported page_size")
        if not self.language: errors.append("language required")
        if errors: raise ConfigError("; ".join(errors))
        return True
    @classmethod
    def from_dict(cls,d):
        known={k:v for k,v in (d or {}).items() if k in cls.__dataclass_fields__}
        c=cls(**known); c.validate(); return c
    def to_dict(self):
        return {k:getattr(self,k) for k in self.__dataclass_fields__}
PAGE_SIZES={"A4":(2480,3508),"A5":(1748,2480),"Letter":(2550,3300),"Legal":(2550,4200),"custom":(0,0)}
def page_dimensions(name,dpi=300):
    w,h=PAGE_SIZES.get(name,(0,0)); scale=dpi/300; return int(w*scale),int(h*scale)
