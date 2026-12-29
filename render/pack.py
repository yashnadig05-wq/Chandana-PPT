# colour finish (soft bloom, faint vignette) + webp packing of whatever has rendered so far
import glob,os,sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
S=os.path.join(os.environ.get('ADARA_WORK','work'),'');P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','')
def film(a):
    n,f,q=a;o=f'{P}film/{n}/{os.path.basename(f)[:-4]}.webp'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):return
    i=cv2.imread(f);
    if i is None:return
    i=i.astype('f')/255;h,w=i.shape[:2];s=cv2.resize(i,(w//4,h//4),interpolation=cv2.INTER_AREA);b=np.clip(s-.72,0,1)*1.6
    b=cv2.GaussianBlur(b,(0,0),w/110)+.6*cv2.GaussianBlur(b,(0,0),w/36);b=cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR)*np.array([.75,.88,1.],'f')
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];v=1-.20*np.clip((x*x+y*y)/2,0,1)**1.5
    k=cv2.GaussianBlur(i,(0,0),1.0);i=i+.35*(i-k);i=(1-(1-np.clip(i,0,1))*(1-np.clip(b*.55,0,1)))*v[...,None]
    cv2.imwrite(o,(np.clip(i,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,q])
def still(a):
    f,o,q=a;i=cv2.imread(f);k=cv2.GaussianBlur(i,(0,0),1.0);cv2.imwrite(P+o,cv2.addWeighted(i,1.35,k,-.35,0),[cv2.IMWRITE_WEBP_QUALITY,q])
for d in('film/land','film/port','products','stills','people'):os.makedirs(P+d,exist_ok=True)
J=[('land',f,74) for f in sorted(glob.glob(S+'land/*.png'))]+[('port',f,74) for f in sorted(glob.glob(S+'port/*.png'))]
with ThreadPoolExecutor(2) as e:
    list(e.map(film,J));list(e.map(still,[(f,'products/'+os.path.basename(f)[:-4]+'.webp',82) for f in glob.glob(S+'pr/*.png')]+[(f,'stills/'+os.path.basename(f)[:-4]+'.webp',84) for f in glob.glob(S+'stills/*.png') if not f.endswith('-t.png')]))
for a,b in(('19982627','mandap'),('8819108','family')):
    i=cv2.imread(f'{S}hi/{a}.jpg');h,w=i.shape[:2];c={'mandap':(0.0,.62),'family':(.22,.98)}[b];cv2.imwrite(f'{P}people/{b}.webp',i[:,int(c[0]*w):int(c[1]*w)],[cv2.IMWRITE_WEBP_QUALITY,82])
print({d:(len(os.listdir(P+d)),sum(os.path.getsize(P+d+'/'+x) for x in os.listdir(P+d))//1024) for d in('film/land','film/port','products','stills','people')})
