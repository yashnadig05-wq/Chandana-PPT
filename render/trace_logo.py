import numpy as np, potrace as potracer, json
from PIL import Image
im=Image.open('render/adara-logo-original.png').convert('L')
S=4; im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
a=np.array(im)>=140
def tr(y0,y1):
    m=a.copy(); m[:y0*S]=1; m[y1*S:]=1
    pl=potracer.Bitmap(m).trace(turdsize=60,alphamax=1.0,opttolerance=0.6)
    d=''
    f=lambda p:f"{p.x/S:.2f} {p.y/S:.2f}"
    for c in pl:
        d+='M'+f(c.start_point)
        for s in c.segments:
            d+=('L'+f(s.c)+'L'+f(s.end_point)) if s.is_corner else ('C'+f(s.c1)+' '+f(s.c2)+' '+f(s.end_point))
        d+='Z'
    return d
o={'emblem':tr(280,690),'word':tr(700,890),'tag':tr(900,1000)}
json.dump(o,open('logo.json','w'))
def svg(fn,ks,vb): open(fn,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><path fill="#4A1C40" fill-rule="evenodd" d="{"".join(o[k] for k in ks)}"/></svg>')
svg('logo-full.svg',['emblem','word','tag'],'140 285 975 700'); svg('emblem.svg',['emblem'],'448 290 358 376')
print({k:len(v) for k,v in o.items()})
