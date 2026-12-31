import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
FR=eval(sys.argv[5]);PORT=H>W
s=setup(W,H,SPP);s.cycles.adaptive_threshold=.1;s.cycles.max_bounces=4;s.cycles.glossy_bounces=2;s.cycles.use_light_tree=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.035,.085,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
CY=14.
random.seed(3)
brass=mat('brass',(.62,.38,.12,1),.24,1,bump=.25,bscale=40)
stone=mat('stone',lin('#43183a'),.42,bump=.3,bscale=30,coat=.15)
def jaliwall(name,scale,str_,base='#3d1535'):
    m=mat(name,lin(base),.5);t=m.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3
    x=t.nodes.new('ShaderNodeTexImage');x.image=img('tex/jali.png','Non-Color');t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],x.inputs[0])
    if str_:
        e=t.nodes.new('ShaderNodeMath');e.operation='MULTIPLY';e.inputs[1].default_value=str_;t.links.new(x.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs['Emission Strength']);b.inputs['Emission Color'].default_value=(1,.5,.22,1)
    
    if not str_:
        mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=lin(base);mx.inputs[7].default_value=lin('#7a4562');ml=t.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=.6;t.links.new(x.outputs[0],ml.inputs[0]);t.links.new(ml.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.03;bp.inputs['Strength'].default_value=.9;bp.invert=not str_;t.links.new(x.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);return m
carved=jaliwall('carved',.75,0,'#4a1c40');lattice=jaliwall('lattice',.8,1.05)
# --- arch taken from the logo itself
em=paths(L['emblem']);fr=max(em,key=lambda p:max(q[0] for q in p)-min(q[0] for q in p))
cx=627.;by=660.
P=[((x-cx)/291,(by-y)/291) for x,y in fr]      # opening width = 1
def corner(tx):return min(range(len(P)),key=lambda i:abs(P[i][0]-tx)+abs(P[i][1]))
a,b=corner(-.5),corner(.5)
def walk(i,j):
    o=[P[i]]
    while i!=j:i=(i+1)%len(P);o.append(P[i])
    return o
w1,w2=walk(a,b),walk(b,a)[::-1];inner=min((w1,w2),key=lambda p:max(q[1] for q in p));ALT=.32
def opening(w):   # arch opening polygon, legs lengthened
    return [(-w/2,0)]+[(x*w,y*w+ALT*w) for x,y in inner]+[(w/2,0)]
def ring(w,t):
    o=opening(w);k=(w+2*t)/w;return [o+[(x*k,(y if y==0 else y*1.0+ (k-1)*w*.55)) for x,y in o[::-1]]]
def archwall(loc,rz,w,ww,wh,th=.18,m=None):
    e=bpy.data.objects.new('aw',None);link(e);e.location=loc;e.rotation_euler=(0,0,rz);op=opening(w)
    o=curve('wall',[[(-ww/2,0),(ww/2,0),(ww/2,wh),(-ww/2,wh)],[(x,y+.002) for x,y in op]],th,.02,m or carved);fs=[o]
    for t,ex,mm,yo in((.17,th+.05,stone,0),(.035,th+.075,brass,0)):
        q=curve('ring',ring(w,t),ex,.012,mm);fs.append(q)
    q=curve('ring2',ring(w+.36,.025),th+.035,.008,brass);fs.append(q)
    for o in fs:o.rotation_euler=(math.pi/2,0,0);o.parent=e
    return e
# --- floor / ceiling
fm=mat('floor',lin('#2a0d24'),.09,coat=.4);t=fm.node_tree;bs=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,.5,.5);mp.inputs['Location'].default_value=(.5,.5,0)
x=t.nodes.new('ShaderNodeTexImage');x.image=img('tex/floor.png','Non-Color');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=lin('#2a0d24');mx.inputs[7].default_value=lin('#a9b392')
t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],bs.inputs['Base Color'])
def plane(n,x0,x1,y0,y1,z,m):return mesh(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
plane('floor',-9,9,-9,24,0,fm);plane('ceil',-9,9,-9,24,5.6,jaliwall('ceil',.5,0,'#34122d'))
# hall walls
for sx in(-1,1):
    o=mesh('sw',[(-9,0,0),(8,0,0),(8,5.6,0),(-9,5.6,0)],[(0,1,2,3)],lattice);o.rotation_euler=(math.pi/2,0,math.pi/2);o.location=(sx*4.3,0,0)
def flute(a,z):return -.045*abs(math.sin(a*8)) if .62<z<2.9 else 0
prof=[(.30,0),(.30,.12),(.26,.14),(.27,.24),(.2,.28),(.24,.40),(.25,.46),(.17,.56),(.165,.6)]+[(.165-.02*i/12,.62+2.28*i/12) for i in range(13)]+[(.15,2.92),(.2,2.97),(.2,3.02),(.16,3.06),(.24,3.22),(.29,3.3),(.29,3.4),(.33,3.42),(.33,3.55)]
col=lathe('col',prof,stone,64,flute,lnk=False);cr=lathe('cr',[(.19,2.95),(.215,2.97),(.215,3.03),(.19,3.05)],brass,48,lnk=False);cr2=lathe('cr2',[(.255,.40),(.265,.42),(.265,.45),(.2,.47)],brass,48,lnk=False)
def column(x,y):
    for q in(col,cr,cr2):inst(q,(x,y,0))
for y in(-3.2,-.6,2,4.6):
    for sx in(-1,1):column(sx*2.75,y)
for y in(2.6,5.4):archwall((0,y,0),0,3.5,8.6,5.6,.12)
archwall((0,8,0),0,3.0,18,5.6,.2)
def jalipanel(x,y,w):      # glowing lattice windows, again in the logo's arch
    op=opening(w);o=curve('jp',[op],.01,0,lattice);o.rotation_euler=(math.pi/2,0,0);o.location=(x,y,.75)
    for t_,e_,m_ in((.07,.05,stone),(.02,.07,brass)):
        q=curve('jr',ring(w,t_),e_,.006,m_);q.rotation_euler=(math.pi/2,0,0);q.location=(x,y,.75)
for sx in(-1,1):
    jalipanel(sx*3.55,2.44,1.0);jalipanel(sx*3.55,5.24,1.0)
    for yy in(-3.6,-1.9,-.6):pass
# apse arches with people
SC=[];EMI=[]
def screen(i,ang,A,B,fa,fb):
    r=5.3;w=2.35;loc=(r*math.sin(ang),CY+r*math.cos(ang),0);archwall(loc,-ang,w,3.7,5.6,.16)
    hh=max(y for _,y in opening(w));v=[(-w/2,0,0),(w/2,0,0),(w/2,0,hh),(-w/2,0,hh)]
    m=bpy.data.materials.new('scr%d'%i);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
    n=[]
    for q,(p,fc) in enumerate(((A,fa),(B,fb))):
        x=t.nodes.new('ShaderNodeTexImage');im=img(p%1 if '%' in p else p);x.image=im;x.extension='EXTEND';iw,ih=im.size;ar=w/hh;zoom=fc[1]
        su=min(1,ar*ih/iw)/zoom;sv=min(1,iw/ih/ar)/zoom;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(su,sv,1);mp.inputs['Location'].default_value=(min(max(fc[0]-su/2,0),1-su),min(max(fc[2]-sv/2,0),1-sv),0)
        u=t.nodes.new('ShaderNodeUVMap');t.links.new(u.outputs[0],mp.inputs[0]);t.links.new(mp.outputs[0],x.inputs[0]);gm=t.nodes.new('ShaderNodeGamma');gm.inputs[1].default_value=1.12;t.links.new(x.outputs[0],gm.inputs[0]);t.links.new(gm.outputs[0],mx.inputs[6+q]);n.append((x,p))
    EMI.append(e);t.links.new(mx.outputs[2],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    q=mesh('screen',v,[(0,1,2,3)],m,uv=[(0,0),(1,0),(1,1),(0,1)]);q.location=(loc[0]+.12*math.sin(ang),loc[1]+.12*math.cos(ang),0);q.rotation_euler=(0,0,-ang);SC.append((mx,n))
D2=math.pi/180
screen(0,-72*D2,'hi/28210860.jpg','hi/8819777.jpg',(.45,1,.5),(.5,1,.6))
screen(1,-36*D2,'seq/bride/%04d.jpg','hi/7686254.jpg',(.56,1,.5),(.52,1,.5))
screen(2,0,'hi/7686259.jpg','hi/8819108.jpg',(.60,1.0,.5),(.62,1,.5))
screen(3,36*D2,'seq/hands/%04d.jpg','hi/6690454.jpg',(.55,1,.5),(.62,1,.5))
screen(4,72*D2,'hi/19982627.jpg','hi/8819061.jpg',(.5,1,.5),(.42,1,.5))
for k in range(-3,3):
    an=(k+.5)*36*D2;column(4.75*math.sin(an),CY+4.75*math.cos(an))
# flowers
ma=mat('mari',(.92,.20,.004,1),.7,sheen=.3,sub=.15,var=.35);my=mat('mariy',(.95,.42,.01,1),.7,sub=.15,var=.25);mr=mat('rose',lin('#a85a66'),.6,sub=.15,var=.35);mi=mat('jas',IVORY,.6,sub=.2,var=.1);lf=mat('leaf',(.03,.08,.02,1),.5,var=.4)
FO,FY,FR_,FI=[flower('f%d'%i,m,120,i) for i,m in enumerate((ma,my,mr,mi))]
def string(x,y,z0,z1,kind):
    z=z0;i=0
    while z>z1:
        f=kind[i%len(kind)];q=.05*(1 if f is not FI else .7);inst(f,(x+random.uniform(-.006,.006),y+random.uniform(-.006,.006),z),(random.random()*6,random.random()*6,0),q);z-=q*1.55;i+=1
def swag(p,q,drop,kind):
    p,q=Vector(p),Vector(q);n=int((p-q).length*1.25/.078)
    for i in range(n+1):
        u=i/n;v=p.lerp(q,u);v.z-=drop*4*u*(1-u);inst(kind[i%len(kind)],v,(random.random()*6,random.random()*6,0),.05)
for k in range(-3,3):
    an=(k+.5)*36*D2;r=4.36
    for dx in(-.2,-.1,0,.1,.2):
        aa=an+dx/r;string(r*math.sin(aa),CY+r*math.cos(aa),3.5,2.0+abs(dx)*2.5,(FO,FO,FY,FO,FO,FI))
for k in range(-2,3):
    a1,a2=(k-.5)*36*D2,(k+.5)*36*D2;r=4.36;p=lambda a,z:(r*math.sin(a),CY+r*math.cos(a),z)
    swag(p(a1,3.75),p(a2,3.75),.42,(FO,FO,FY));swag(p(a1,3.85),p(a2,3.85),.22,(FR_,FI))
for x in np.linspace(-1.42,1.42,15):
    string(x,7.7,4.3-0*abs(x),3.55-.0+abs(x)*-1.0,(FO,FY,FO,FI))
for k in range(-3,3):      # mounds at the column feet
    an=(k+.5)*36*D2
    for j in range(46):
        da=random.gauss(0,.075);dr=random.gauss(0,.15);a_=an+da;rr=4.2+dr;hz=.05+.30*random.random()*math.exp(-(da/.07)**2-(dr/.14)**2);inst(random.choice((FR_,FR_,FI,FO)),(rr*math.sin(a_),CY+rr*math.cos(a_),hz),(random.random()*6,random.random()*6,0),random.uniform(.055,.09))
pt=mesh('petal',[(-.02,-.02,.004),(0,-.028,0),(.02,-.02,.004),(-.026,.01,.01),(0,.004,.002),(.026,.01,.01),(0,.032,.012)],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],mr,True,lnk=False)
for i in range(620):
    if i<420:a_=random.random()*6.28;r=abs(random.gauss(.9,1.1))+.5;x,y=r*math.sin(a_),CY+r*math.cos(a_)
    else:x,y=random.choice((-1,1))*abs(random.gauss(1.9,.5)),random.uniform(-4,8)
    inst(pt,(x,y,.003),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.random()*6),random.uniform(.8,1.5))
# drapes
dm=mat('drape',lin('#7a3b4a'),.55,sheen=.8);dm2=mat('drape2',lin('#5a2148'),.45,sheen=.8)
for sx in(-1,1):
    for (x0,x1,y0,m) in((1.6,2.9,8.6,dm),(2.6,4.6,9.3,dm2)):
        v=[];f=[];n=90;r=24
        for j in range(r+1):
            z=j/r;pinch=1-.55*math.exp(-((z-.42)/.16)**2)
            for i in range(n+1):
                u=i/n;x=x0+(x1-x0)*(1-(1-u)*pinch);v.append((sx*x,y0+.09*math.sin(u*34+z*1.2)*(.5+.5*pinch)+.03*math.sin(u*71),z*5.5))
        for j in range(r):
            for i in range(n):q=j*(n+1)+i;f.append((q,q+1,q+n+2,q+n+1))
        mesh('drape',v,f,m,True)
# lamps, diyas
flame=mat('flame',(1,.6,.2,1),emit=(1,.42,.10,1),es=22);clay=mat('clay',(.45,.26,.10,1),.3,1)
lamp=lathe('lamp',[(.0,0),(.02,-.0),(.05,.02),(.035,.06),(.13,.12),(.17,.17),(.165,.19),(.06,.2),(.03,.26),(.022,.34),(.05,.40),(.03,.46),(.008,.5),(.006,2.2)],brass,40,lnk=False)
fl=lathe('fl',[(.0005,0),(.011,.012),(.013,.022),(.008,.042),(.0005,.066)],flame,12,lnk=False);diya=lathe('diya',[(.0,0),(.03,0),(.055,.02),(.065,.035),(.058,.034),(.03,.022),(0,.02)],clay,24,lnk=False)
for x,y,z in[(-1.75,1.,3.35),(1.75,1.,3.35),(-1.75,3.9,3.35),(1.75,3.9,3.35),(-1.3,11.2,3.3),(1.3,11.2,3.3),(-2.6,13.8,3.2),(2.6,13.8,3.2)]:
    inst(lamp,(x,y,z))
    for k in range(6):inst(fl,(x+.14*math.cos(k*1.047),y+.14*math.sin(k*1.047),z+.19),s=1.1)
def dy(x,y,z=0,q=1.2):inst(diya,(x,y,z),s=q);inst(fl,(x+.03*q,y,z+.028*q),s=q)
for y in np.arange(-3.6,7.6,.62):
    for sx in(-1,1):dy(sx*2.15,y)
for k in range(26):
    an=-1.75+k*.14;dy(3.5*math.sin(an),CY+3.5*math.cos(an))
# plinths
pl=lathe('plinth',[(0,0),(.42,0),(.42,.06),(.36,.08),(.38,.14),(.27,.2),(.25,.3),(.24,.7),(.27,.76),(.36,.82),(.38,.86),(.40,.87),(.40,.93),(0,.93)],stone,72,lambda a,z:-.03*abs(math.sin(a*10)) if .25<z<.72 else 0,lnk=False)
rim=lathe('rim',[(.395,.88),(.408,.89),(.408,.915),(.395,.925)],brass,72,lnk=False);tray=lathe('tray',[(0,.931),(.30,.931),(.335,.945),(.345,.965),(.338,.966),(.325,.95),(.295,.939),(0,.938)],brass,72,lnk=False)
def plinth(x,y,q=1):
    for o in(pl,rim,tray):inst(o,(x,y,0),s=(q,q,1))
plinth(0,CY);BZ=.939
for i in range(26):
    a_=i/26*6.28;inst(random.choice((FR_,FO,FI)),(.30*math.sin(a_),CY+.30*math.cos(a_),.965),(random.random()*6,random.random()*6,0),.026)
# hero box : plain -> ADARA, driven by a front that climbs with the liquid
BM=boxmats();BM[3]=texmat('inner','tex/innerf.png',.6);hero=bpy.data.collections.new('hero');s.collection.children.link(hero)
FRONT=[]
def morph(m):
    m=m.copy();t=m.node_tree;out=t.nodes['Material Output'];b=t.nodes['Principled BSDF']
    pb=t.nodes.new('ShaderNodeBsdfPrincipled');pb.inputs['Base Color'].default_value=lin('#b79a74');pb.inputs['Roughness'].default_value=.85
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=260;tc=t.nodes.new('ShaderNodeTexCoord')
    geo=t.nodes.new('ShaderNodeNewGeometry');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],sx.inputs[0])
    rmp=t.nodes.new('ShaderNodeMix');rmp.data_type='RGBA';rmp.inputs[6].default_value=lin('#a98a63');rmp.inputs[7].default_value=lin('#c3a881');t.links.new(geo.outputs['Position'],nz.inputs['Vector']);t.links.new(nz.outputs[0],rmp.inputs[0]);t.links.new(rmp.outputs[2],pb.inputs['Base Color'])
    def M(op,a,bb):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,bb)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            elif v is not None:t.links.new(v,n.inputs[i])
        return n.outputs[0]
    X,Y,Z=sx.outputs;yy=M('SUBTRACT',Y,CY);ang=M('DIVIDE',M('ARCTAN2',yy,X),2*math.pi)
    rad=M('SQRT',M('ADD',M('MULTIPLY',X,X),M('MULTIPLY',yy,yy)),None)
    hgt=M('DIVIDE',M('SUBTRACT',Z,BZ),.14)       # 0..1 up the sides
    top=M('GREATER_THAN',hgt,.985);side=M('ADD',M('MULTIPLY',hgt,1.0),M('MULTIPLY',ang,.5))
    tp=M('ADD',1.55,M('MULTIPLY',M('SUBTRACT',.24,rad),4.2))
    fld=M('ADD',M('MULTIPLY',tp,top),M('MULTIPLY',side,M('SUBTRACT',1,top)))
    n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=16;t.links.new(geo.outputs['Position'],n2.inputs['Vector']);fld=M('ADD',fld,M('MULTIPLY',M('SUBTRACT',n2.outputs[0],.5),.45))
    fv=t.nodes.new('ShaderNodeValue');FRONT.append(fv);d=M('SUBTRACT',fv.outputs[0],fld)
    mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=.05;t.links.new(d,mr.inputs[0])
    mix=t.nodes.new('ShaderNodeMixShader');t.links.new(mr.outputs[0],mix.inputs[0]);t.links.new(pb.outputs[0],mix.inputs[1])
    wet=t.nodes.new('ShaderNodeBsdfPrincipled');wet.inputs['Base Color'].default_value=lin('#6a2a5c');wet.inputs['Roughness'].default_value=.06;wet.inputs['Coat Weight'].default_value=1
    m2=t.nodes.new('ShaderNodeMapRange');m2.inputs[1].default_value=.12;m2.inputs[2].default_value=.5;t.links.new(d,m2.inputs[0]);mw=t.nodes.new('ShaderNodeMixShader');t.links.new(m2.outputs[0],mw.inputs[0]);t.links.new(wet.outputs[0],mw.inputs[1]);t.links.new(b.outputs[0],mw.inputs[2])
    t.links.new(mw.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs[0]);return m
lidP,baseP=giftbox(hero,[morph(m) for m in BM[:3]]+BM[3:]);root=bpy.data.objects.new('root',None);link(root,hero);root.location=(0,CY,BZ)
lidP.parent=root;baseP.parent=root
# plain cotton twine, swallowed by the liquid
tw=mat('twine',lin('#d8cbb0'),.9,bump=1,bscale=300);TW=[]
def tube(pts,r,m,c):
    cu=bpy.data.curves.new('tw','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;q=cu.splines.new('POLY');q.points.add(len(pts)-1)
    for a_,p in zip(q.points,pts):a_.co=(*p,1)
    cu.materials.append(m);o=link(bpy.data.objects.new('tw',cu),c);o.parent=root;return o
h=.1425
TW+=[tube([(-.172,0,0),(-.172,0,h),(.172,0,h),(.172,0,0)],.0025,tw,hero),tube([(0,-.162,0),(0,-.162,h),(0,.162,h),(0,.162,0)],.0025,tw,hero)]
for sg in(-1,1):TW.append(tube([(sg*.06*math.sin(u*math.pi)*(1+.4*math.sin(u*3)),.035*math.sin(u*2*math.pi)+.0,h+.004+.022*math.sin(u*math.pi)) for u in np.linspace(0,1,24)],.0025,tw,hero));TW.append(tube([(sg*u*.07,-u*.05-.01*math.sin(u*5),h+.004) for u in np.linspace(0,1,12)],.0022,tw,hero))
# companion boxes in front of each arch
world=bpy.data.collections.new('world');s.collection.children.link(world);src=bpy.data.collections.new('src');giftbox(src,BM,contents=False)
def boxi(x,y,z,rz,q=1):
    e=bpy.data.objects.new('bi',None);e.instance_type='COLLECTION';e.instance_collection=src;e.location=(x,y,z);e.rotation_euler=(0,0,rz);e.scale=(q,)*3;link(e,world)
for i,an in enumerate((-66,-33,33,66)):
    a_=an*D2;x,y=3.15*math.sin(a_),CY+3.15*math.cos(a_)
    for o in(pl,rim):inst(o,(x,y,-.28),c=world)
    boxi(x,y,.65,-a_+.2,1.75);boxi(x+.01,y,.65+.14*1.75,-a_-.25,1.2)
    
# lights
warm=(1,.72,.45);area((-2.2,-3.6,3.6),(0,0,1.8),1.0,230,(1,.86,.7));area((2.6,1.6,3.4),(0,0,1.7),.8,300,(1,.62,.36));area((-2.4,1.4,1.0),(0,0,1.6),.7,150,(1,.55,.75))
area((0,-7,2.6),(0,0,1.8),2.2,120,(.95,.85,.95));area((0,4,5.3),(0,4,0),2.4,230,warm);area((0,13.2,5.3),(0,13.6,0),2.6,480,warm)
area((-1.7,12.2,2.9),(0,CY,1),.7,55,(1,.9,.78));area((1.7,14.9,2.4),(0,CY,1),.5,45,(1,.66,.42))
for sx in(-1,1):area((sx*3.9,-3.4,4.6),(sx*3.3,2.4,1.5),1.2,130,(1,.66,.42))
area((0,8.6,4.8),(0,16,2.5),2.5,160,(1,.75,.55))
for o in bpy.data.objects:
    if o.type=='LIGHT' and (o.location.z>4.5 or o.location.y<-6):o.visible_glossy=False
# ---------------- logo + liquid
LS=1.62/957;LZ=1.72
def lp(keys):return [[((x-627)*LS,(637-y)*LS) for x,y in p] for k in keys for p in paths(L[k])]
pm=mat('emblem',lin('#c3d2a8'),.2,.35,coat=1,bump=.05,bscale=20)
emb=curve('emb',lp(['emblem']),.030,.0065,pm,res=4);wrd=curve('wrd',lp(['word']),.018,.0032,pm,res=3);tag=curve('tag',lp(['tag']),.006,.0012,pm,res=1)
ec=((475-637)*-LS)
for o in(emb,wrd,tag):o.rotation_euler=(math.pi/2,0,0);o.location=(0,0,LZ)
from PIL import Image
im=np.array(Image.open(R+'logo-check.png').convert('L'))<128;ys,xs=np.where(im[:890]);rg=np.random.default_rng(5);N=42000;pk=rg.choice(len(xs),N)
P0=np.stack([(xs[pk]-627)*LS,rg.uniform(-.022,.022,N),LZ+(637-ys[pk])*LS],1)
u1=rg.random(N);th=rg.random(N)*6.283;hue=th;rr=np.sqrt(rg.random(N));nz=rg.random((N,3))*6.283;rg0=rg.random(N)
order=np.clip(.62*((P0[:,2]-P0[:,2].min())/np.ptp(P0[:,2]))+.38*rg.random(N),0,1)   # upper parts let go last
KP=np.array([(0,0,1.5),(.0,.7,1.35),(-.55,2.2,1.75),(.35,4.0,1.45),(-.25,6.0,1.9),(.25,8.2,1.55),(.7,10.4,1.85),(.75,12.4,1.45),(.42,13.3,1.12),(.32,13.75,1.0)],float)
from scipy.interpolate import CubicSpline
dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KP,axis=0),axis=1))];CS=CubicSpline(dd,KP);LEN=dd[-1]
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def spiral(q):      # q 0..1 around and up the box, then over the lid to its centre
    q=np.asarray(q);a_=-1.0+q*2*np.pi*2.4;side=ss(0,1,np.clip(q/.62,0,1));top=np.clip((q-.62)/.38,0,1)
    c,sn=np.cos(a_),np.sin(a_);k=(np.abs(c)**5+np.abs(sn)**5)**(-1/5);r=.185*k*(1-top)**.8+.004
    return np.stack([r*c,CY+r*sn*.95,BZ+.008+.137*np.clip(q/.62,0,1)+.012*np.minimum(top*5,1)],-1)
SP=np.interp
def liquid(f,cam):
    """returns positions,radii or None"""
    if f<62:return None
    if f<252:
        g=ss(62+30*order,62+30*order+22,f)[:,None]
        melt=P0.copy();q=np.clip((f-62)/45,0,1);melt[:,2]-=.10*q*q*(1+np.sin(nz[:,0]*2)*.6);melt[:,0]+=.018*q*np.sin(P0[:,2]*16+f*.12);melt[:,1]+=.02*q*np.sin(P0[:,0]*13+f*.1)
        head=SP(f,[84,100,130,160,185,204],[.2,1.6,5.8,9.6,13.2,LEN]);ln=SP(f,[84,100,130,160,185,204],[.5,1.5,2.1,1.9,1.6,1.0])
        sl=head-u1*ln
        c=CS(np.clip(sl,0,LEN));tl=.5+.5*np.sin(sl*3.3+1);rad=(.026+.042*tl*tl)*np.sqrt(np.clip(np.minimum((u1+.03)*7,(1.02-u1)*2.2),.0,1))
        tn=CS(np.clip(sl,0,LEN),1);tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-6;sd=np.cross(tn,[0,0,1.]);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-6;up=np.cross(sd,tn)
        a_=th+sl*2.4;off=.030*np.sin(sl*4+np.floor(th/2.094)*2.094)      # three braided strands
        st=c+sd*((rad*rr*np.cos(a_))+off)[:,None]+up*((rad*rr*np.sin(a_))+.028*np.cos(sl*4+np.floor(th/2.094)*2.094))[:,None]
        p=melt*(1-g)+st*g;R_=.0165*(1-g[:,0])+.024*g[:,0];R_=R_*np.where((g[:,0]>.02)&(g[:,0]<.98),.92,1)
        # onto the box
        if f>190:
            qh=SP(f,[196,246],[-.02,1.0]);qi=qh-u1*.34;on=ss(0,.05,qi)[:,None];b_=spiral(np.clip(qi,0,1));wv=.010+.012*(.5+.5*np.sin(qi*40+th))
            jit=np.stack([np.cos(th)*rr,np.sin(th)*rr,np.cos(nz[:,1])*rr],1)*wv[:,None]*(1-.6*np.clip(qi,0,1))[:,None]
            jit[:,2]=np.abs(jit[:,2]);p=p*(1-on)+(b_+jit)*on;R_=R_*(1-on[:,0])+.0125*on[:,0]
            gone=ss(.0,.05,(f-238)/14*(1)-(1-u1)*.0)*0+ss(240,252,f+6*(u1)-3);R_=R_*(1-gone)
        k=R_>.003
        return (p[k],R_[k]) if k.sum()>30 else None
    if f>=316:
        q=(f-316)/24.;d=np.clip(q*1.30-rg0*.30,0,1);src_=np.stack([.11*rr*np.cos(th),CY+.10*rr*np.sin(th),np.full(N,BZ+.07)],1)
        cl,cq=cam;fw=cq@Vector((0,0,-1));rt=cq@Vector((1,0,0));upv=cq@Vector((0,1,0));dist=.55;hw=.62*dist*(1.25 if not PORT else .75);hh=hw*(.62 if not PORT else 1.85)
        spread=ss(.35,1,d);an_=th+d*1.1;edge=1+.16*np.sin(an_*3+q*4)+.09*np.sin(an_*5-q*6)
        rad_=np.sqrt(u1)*edge*(.10+1.75*spread);gx=np.cos(an_)*rad_;gy=np.sin(an_)*rad_
        dp=.045*np.sin(gx*5+q*7)*np.cos(gy*4-q*5)
        tg=np.array(cl)[None]+np.outer(dist+dp,np.array(fw))+np.outer(gx*hw,np.array(rt))+np.outer(gy*hh,np.array(upv))
        mid=np.array([0,CY-.3,BZ+.75])[None]+np.stack([.10*np.cos(th+d*5)*rr,.10*np.sin(th+d*5)*rr,nz[:,2]*.02],1)
        e=ss(0,1,d)[:,None];p=src_*(1-e)**2+2*mid*e*(1-e)+tg*e**2;return p,np.full(N,.019+.026*q)
    return None
lm=mat('liquid',lin('#4a1840'),.05,.15,coat=1);t=lm.node_tree;b=t.nodes['Principled BSDF'];nn=t.nodes.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=3.2;nn.inputs['Detail'].default_value=2;nn.inputs['Distortion'].default_value=2.5
at=t.nodes.new('ShaderNodeNewGeometry');t.links.new(at.outputs['Position'],nn.inputs['Vector']);cr_=t.nodes.new('ShaderNodeValToRGB');cr_.color_ramp.elements[0].position=.57;cr_.color_ramp.elements[0].color=lin('#4c1741');cr_.color_ramp.elements[1].position=.74;cr_.color_ramp.elements[1].color=lin('#b9c99c')
t.links.new(nn.outputs[0],cr_.inputs[0]);mixc=t.nodes.new('ShaderNodeMix');mixc.data_type='RGBA';mixc.inputs[6].default_value=lin('#c3d2a8');t.links.new(cr_.outputs[0],mixc.inputs[7]);t.links.new(mixc.outputs[2],b.inputs['Base Color'])
lo=mesh('liq',[(0,0,0)],[],lm);
from scipy.ndimage import gaussian_filter,map_coordinates
from skimage.measure import marching_cubes
def surface(p,w,vx,sg,lev):
    lo_=p.min(0)-sg*3.2;hi=p.max(0)+sg*3.2;n=np.ceil((hi-lo_)/vx).astype(int)+1
    g,_=np.histogramdd(p,bins=n,range=[(lo_[i],lo_[i]+n[i]*vx) for i in range(3)],weights=w);g=gaussian_filter(g.astype('f'),sg/vx,truncate=3)
    at_=map_coordinates(g,((p-lo_)/vx-.5).T[:, ::7],order=1);T=lev*np.percentile(at_,38)
    if g.max()<=T:return None
    v,f,_,_=marching_cubes(g,T);return v*vx+lo_+vx*.5,f[:,::-1]
# ---------------- camera
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));s.camera=co;cam.sensor_fit='HORIZONTAL' if not PORT else 'VERTICAL';cam.sensor_width=36;cam.sensor_height=36;cam.lens=30 if not PORT else 26;cam.clip_start=.02;cam.dof.use_dof=True
# frame, pos, target, fstop
CK=[(0,(0,-4.4,1.42),(0,0,1.80),2.8),(58,(0,-2.55,1.62),(0,0,1.74),2.8),(92,(.75,-2.3,1.75),(0,1.2,1.55),4),(128,(.95,2.4,1.85),(0,6.6,1.65),5),(160,(.35,6.9,1.75),(.1,12.5,1.7),6),(180,(-.35,10.2,1.62),(.05,16,1.62),6),(200,(-.42,12.95,1.52),(0,CY,1.05),4),(226,(.25,13.0,1.6),(0,CY,1.0),4),(250,(.62,13.25,1.55),(0,CY,1.0),4),(270,(.0,13.12,1.62),(0,CY,1.0),4),(312,(0,8.75,1.95),(0,15,1.62),8),(326,(0,10.9,1.95),(0,CY,1.35),6),(340,(0,12.3,1.85),(0,CY,1.25),6)]
ZP={0:.86,58:1.12,92:1.1,200:1.0,226:.95,250:.95,270:.92,312:.88}
from scipy.interpolate import PchipInterpolator
kf=[k[0] for k in CK];ps=[]
for k in CK:
    p,tg=np.array(k[1],float),np.array(k[2],float)
    if PORT and k[0] in ZP:p=tg+(p-tg)*ZP[k[0]]
    ps.append(p)
cp=PchipInterpolator(kf,np.array(ps));ct=PchipInterpolator(kf,np.array([k[2] for k in CK],float));cf=PchipInterpolator(kf,[k[3] for k in CK])
LN=PchipInterpolator([0,160,200,270,312,340],[30,26,34,34,25,28] if not PORT else [26,22,27,27,20,22])
vl=bpy.context.view_layer
def pose(f):
    p,tg=cp(f),ct(f);co.location=p;q=Vector(tg-p).to_track_quat('-Z','Y');co.rotation_mode='QUATERNION';co.rotation_quaternion=q;cam.lens=float(LN(f))
    fd=np.linalg.norm(tg-p)
    if 150<f<196:fd=SP(f,[150,168,184,196],[fd,8,6.8,fd])
    cam.dof.focus_distance=float(fd);cam.dof.aperture_fstop=float(cf(f))
    e=ss(0,60,f)*.55+f/60*.45 if f<=60 else 1;ang=e*2*math.pi;emb.rotation_euler=(math.pi/2,0,ang)
    solid=f<62
    for o in(emb,wrd,tag):o.hide_render=not solid
    mixc.inputs[0].default_value=float(SP(f,[62,88],[0,1]))
    pr=liquid(f,(p,q))
    lo.hide_render=pr is None
    if pr:
        pp,rd=pr
        k_=ss(62,92,f)
        if f<190:vx,sg,lev=.0065+.0035*k_,.0085+.0125*k_,.42-.12*k_
        elif f<252:
            k2=ss(194,214,f);vx,sg,lev=.010-.0055*k2,.021-.0135*k2,.30-.06*k2
        else:vx,sg,lev=.011,.030,.22
        su=surface(pp,np.clip(rd/.0125,0,1),vx,sg,lev)
        lo.hide_render=su is None
        if su:
            v,fc=su;m=bpy.data.meshes.new('l');m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype('f').ravel());m.loops.add(fc.size);m.loops.foreach_set('vertex_index',fc.astype('i').ravel());m.polygons.add(len(fc));m.polygons.foreach_set('loop_start',np.arange(0,fc.size,3,dtype='i'));m.update();m.shade_smooth();m.materials.append(lm);old=lo.data;lo.data=m;bpy.data.meshes.remove(old)
    fr_=float(SP(f,[196,227,246],[-.6,1.45,2.9]));
    for v in FRONT:v.outputs[0].default_value=fr_
    for o in TW:o.hide_render=f>226
    lidP.rotation_euler=(-float(ss(306,322,f))*1.85,0,0)
    world.hide_render=f<262;hero.hide_render=f<120
    for e in EMI:e.inputs[1].default_value=float(SP(f,[85,150],[.10,1.45]))
    x=float(ss(256,266,f))
    for i,(mx,n) in enumerate(SC):
        mx.inputs[0].default_value=x
        for nd,pth in n:
            if '%' in pth:nd.image=img(pth%(1+min(160,max(0,int((f-110)*1.0)))))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in FR:
        fn=f'{OUT}/{f:04d}.png'
        if os.path.exists(fn):continue
        t0=time.time();pose(f);s.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
