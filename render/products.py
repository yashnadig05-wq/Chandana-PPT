import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
def scene(name,w,h,spp,bg,wall=None):
    s=setup(w,h,spp);s.cycles.adaptive_threshold=.06
    for d in (bpy.data.meshes,bpy.data.materials,bpy.data.curves,bpy.data.lights):
        for x in list(d):d.remove(x)
    n=s.world.node_tree.nodes['Background'];n.inputs[0].default_value=(1,.9,.82,1);n.inputs[1].default_value=.28
    m=mat('bg',lin(bg),.75,bump=.1,bscale=60);v=[];f=[];pr=[(-4,0),(1.0,0)]+[(1+.8*math.sin(a),.8-.8*math.cos(a)) for a in np.linspace(.1,math.pi/2,14)]+[(1.8,5)]
    for y,z in pr:v+=[(-6,y,z),(6,y,z)]
    for i in range(len(pr)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
    mesh('cyc',v,f,m,True);return s
class K: pass
def thin(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeMixShader');f=t.nodes.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.22
    a=t.nodes.new('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(.94,.96,.93,1);b=t.nodes.new('ShaderNodeBsdfGlossy');b.inputs['Roughness'].default_value=.03
    t.links.new(f.outputs['Fresnel'],x.inputs[0]);t.links.new(a.outputs[0],x.inputs[1]);t.links.new(b.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def mats():
    k=K();k.box=boxmats();k.box[3]=texmat('inner','tex/innerf.png',.6);k.brass=mat('b',(.62,.38,.12,1),.22,1,bump=.2,bscale=60);k.copper=mat('c',(.72,.30,.16,1),.2,1,bump=.3,bscale=25)
    k.jam=mat('j',JAMUN,.4,coat=.3);k.pista=mat('p',PISTA,.45,coat=.2);k.ivory=mat('i',IVORY,.5,coat=.4);k.black=mat('k',(.02,.01,.018,1),.3)
    k.glass=thin('g',(1,1,1,1));k.wax=mat('w',IVORY,.5,sub=.5);k.flame=mat('f',(1,.6,.2,1),emit=(1,.42,.1,1),es=14)
    k.lad=mat('l',(.66,.19,.012,1),.55,bump=3,bscale=170,sub=.1,var=.12);k.saf=mat('s',(.62,.05,.005,1),.6);k.card=mat('cg',(.30,.40,.16,1),.7,var=.35);k.nut=mat('n',(.62,.36,.16,1),.6,var=.25)
    k.rose=mat('r',lin('#9c3f55'),.6,sub=.1,var=.4);k.mari=mat('m',(.92,.22,.004,1),.65,sub=.12,var=.3);k.leather=mat('le',lin('#3a1431'),.45,bump=.9,bscale=350);k.silk=mat('si',lin('#a35f6d'),.28,sheen=1,bump=.25,bscale=700);k.attar=mat('at',(.80,.30,.03,1),.05,coat=1,sub=.3);k.pap=mat('pp',IVORY,.8)
    k.fm=flower('fm',k.mari,120,1);k.fr=flower('fr',k.rose,120,2);k.fi=flower('fi',k.ivory,110,3);return k
G=.071   # height of the tissue bed
def put(o,p,x,y,z,rz=0,q=1,rx=0,ry=0):o2=inst(o,(x,y,z),(rx,ry,rz),q);o2.parent=p;return o2
def diya(k,p,x,y,z,q=1,lit=True):
    a=lathe('d',[(0,0),(.018,0),(.03,.008),(.042,.022),(.045,.030),(.041,.029),(.028,.014),(0,.012)],k.brass,40,lnk=False);put(a,p,x,y,z,0,q)
    w=lathe('w',[(0,.019),(.037,.021),(.0375,.022),(0,.023)],k.wax,32,lnk=False);put(w,p,x,y,z,0,q)
    if lit:put(lathe('f',[(.0004,0),(.004,.004),(.0052,.009),(.003,.02),(.0002,.032)],k.flame,14,lnk=False),p,x,y,z+.025*q,0,q)
def jar(k,p,x,y,z,fill,q=1):
    a=lathe('j',[(0,0),(.026,0),(.030,.004),(.030,.052),(.024,.060),(.024,.066),(.0225,.066),(.0225,.059),(.028,.051),(.028,.005),(0,.004)],k.glass,48,lnk=False);put(a,p,x,y,z,0,q)
    c=lathe('jc',[(0,.082),(.024,.082),(.0262,.080),(.0262,.063),(.0245,.063)],k.brass,48,lnk=False);put(c,p,x,y,z,0,q)
    random.seed(int(x*999)+5)
    for i in range(150 if fill=='saf' else 110):
        a_=random.random()*6.28;r=.0255*math.sqrt(random.random());zz=.007+random.random()*.042
        if fill=='saf':o=k._saf
        elif fill=='card':o=k._card
        elif fill=='rose':o=k._pet
        else:o=k._nut
        put(o,p,x+r*math.cos(a_)*q,y+r*math.sin(a_)*q,z+zz*q,random.random()*6,q,random.random()*6,random.random()*6)
def small(k):
    k._saf=lathe('s',[(.0002,-.009),(.0007,0),(.0002,.009)],k.saf,5,lnk=False);k._card=lathe('s',[(.0002,-.0055),(.003,-.002),(.0032,.001),(.0002,.006)],k.card,10,lnk=False);k._nut=lathe('s',[(.0002,-.007),(.004,-.003),(.0045,.002),(.0002,.008)],k.nut,10,lnk=False)
    k._pet=mesh('pt',[(-.005,-.004,.001),(0,-.007,0),(.005,-.004,.001),(-.006,.003,.003),(0,.001,.0),(.006,.003,.003),(0,.008,.004)],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],k.rose,True,lnk=False)
    k._lad=lathe('ld',[(.021*math.sin(a),-.021*math.cos(a)) for a in np.linspace(.01,3.13,16)],k.lad,32,lnk=False)
    k._cup=lathe('cp',[(0,0),(.018,0),(.02,.003),(.031,.02),(.034,.04),(.0322,.04),(.029,.021),(.017,.005),(0,.005)],k.ivory,48,lnk=False)
def book(k,p,x,y,z,w,d,h,m,rz=0):
    e=bpy.data.objects.new('bk',None);link(e);e.location=(x,y,z);e.rotation_euler=(0,0,rz);e.parent=p;fl=lambda q,co:(0,(co.x*4,co.y*4))
    for o in(slab('bp',-w/2+.002,w/2-.002,-d/2+.002,d/2-.002,.002,h-.002,[k.pap],fl,None),slab('b1',-w/2,w/2,-d/2,d/2,0,.0022,[m],fl,None),slab('b2',-w/2,w/2,-d/2,d/2,h-.0022,h,[m],fl,None),slab('b3',-w/2,-w/2+.0025,-d/2,d/2,0,h,[m],fl,None)):o.parent=e
    S=.0001;q=curve('be',[[((a-627)*S*1.0,(478-b)*S*1.0) for a,b in pp] for pp in paths(L['emblem'])],.0003,.0001,k.brass);q.location=(0,0,h+.0003);q.parent=e;return e
def tin(k,p,x,y,z,q,m):
    put(lathe('t',[(0,0),(.034,0),(.035,.001),(.035,.062),(.034,.063)],m,56,lnk=False),p,x,y,z,0,q);put(lathe('t2',[(.0355,.052),(.0365,.052),(.0365,.075),(.034,.078),(0,.078)],k.brass,56,lnk=False),p,x,y,z,0,q)
    e=curve('te',[[((a-627)*.00010,(478-b)*.00010) for a,b in pp] for pp in paths(L['emblem'])],.0004,.0001,k.jam if m is not k.jam else k.pista);e.rotation_euler=(0,0,0);e.location=(x,y,z+.0785*q);e.scale=(q,)*3;e.parent=p
def cloth(k,p,x,y,z,w,d,layers,m):
    for l in range(layers):
        n=60;v=[];f=[]
        for j in range(n+1):
            for i in range(n+1):
                a,b=i/n*2-1,j/n*2-1;ed=(1-abs(a)**8)*(1-abs(b)**8);v.append((a*w/2,b*d/2,.011*ed**.5+.0014*math.sin(a*9+l+b*2)*ed+.0012*math.sin(b*14-a*5+l*2)*ed))
        for j in range(n):
            for i in range(n):q=j*(n+1)+i;f.append((q,q+1,q+n+2,q+n+1))
        o=mesh('cl',v,f,m,True);o.location=(x,y,z+l*.011);o.parent=p
def fill_flowers(k,p,pts,q=.017):
    for i,(x,y,z,t) in enumerate(pts):put({'m':k.fm,'r':k.fr,'i':k.fi}[t],p,x,y,z,i*1.3,q,.2*math.sin(i*3),.2*math.cos(i*5))
def openbox(k,root,card=False,W=.34,D=.32,H=.14,at=(0,0,0),rz=0,ang=1.80):
    col=bpy.data.collections.new('c');bpy.context.scene.collection.children.link(col);l,b=giftbox(col,k.box,W,D,H);e=bpy.data.objects.new('e',None);link(e);e.parent=root;e.location=at;e.rotation_euler=(0,0,rz);l.parent=e;b.parent=e;l.rotation_euler=(-ang,0,0)
    if not card:
        for o in col.objects:
            if o.name.startswith('card'):o.hide_render=True
    return e
def closed(k,root,at,rz=0,q=1,**kw):e=openbox(k,root,False,at=at,rz=rz,ang=0,**kw);e.scale=(q,)*3;return e
def P_vivaah(k,r):
    e=openbox(k,r)
    for i in range(4):
        for j in range(2):put(k._lad,e,-.105+i*.046,-.09+j*.046,G+.028,i+j,1)
    diya(k,e,.105,-.075,G+.012,1.05);diya(k,e,.105,.03,G+.012,1.05)
    cloth(k,e,-.045,.065,G+.01,.19,.11,2,k.silk);fill_flowers(k,e,[(-.13,.0,G+.03,'m'),(-.13,.12,G+.02,'r'),(.06,.115,G+.025,'m'),(.095,.115,G+.025,'i'),(.13,.10,G+.02,'m')])
def P_saptapadi(k,r):
    closed(k,r,(0,0,0),.08,1.0);closed(k,r,(0,0,.141),-.12,.78);closed(k,r,(0,.0,.141+.110),.16,.56)
    random.seed(4)
    for i in range(46):
        a=random.random()*6.28;d=.245+abs(random.gauss(0,.035));put(random.choice((k.fm,k.fm,k.fr,k.fi)),r,d*math.cos(a),d*math.sin(a),.017,a,random.uniform(.018,.027),random.random()*2)
def P_karya(k,r):
    e=openbox(k,r);book(k,e,-.055,.0,G+.022,.15,.21,.018,k.leather)
    b=lathe('bt',[(0,0),(.027,0),(.03,.003),(.03,.13),(.027,.142),(.017,.152),(.017,.157),(.02,.158),(.02,.182),(.018,.185),(0,.185)],k.copper,64,lnk=False);put(b,e,.095,-.10,G+.045,0,1.05,-math.pi/2)
    pn=lathe('pn',[(.001,0),(.004,.012),(.0052,.016),(.0052,.07)],k.jam,24,lnk=False);pn2=lathe('pn2',[(.0054,.07),(.0054,.074),(.0052,.075),(.0052,.135),(.004,.138),(0,.138)],k.brass,24,lnk=False)
    for q in(pn,pn2):put(q,e,-.05,-.085,G+.046,0,1,0,0).rotation_euler=(-math.pi/2,0,.25)
def P_sabha(k,r):
    e=openbox(k,r);tin(k,e,-.095,.07,G+.012,1.25,k.jam);tin(k,e,.0,.085,G+.012,1.05,k.pista);jar(k,e,.10,.08,G+.012,'nut',1.25)
    for x in(-.10,-.02):put(k._cup,e,x,-.065,G+.014,0,1.05)
    for i in range(6):put(k._lad,e,.065+(i%2)*.044,-.105+(i//2)*.044,G+.028,i,1)
def P_naam(k,r):
    e=openbox(k,r,True);fill_flowers(k,e,[(.12,.10,G+.025,'r'),(.085,.12,G+.025,'i'),(-.125,-.11,G+.02,'r'),(.13,.062,G+.022,'m'),(-.13,-.075,G+.02,'i')],.019)
def P_deepa(k,r):
    e=openbox(k,r)
    for i in range(3):
        for j in range(2):diya(k,e,-.10+i*.10,-.085+j*.10,G+.014,1.02)
    can=lathe('cn',[(0,0),(.03,0),(.033,.003),(.036,.05),(.034,.05),(.032,.042),(0,.042)],k.jam,56,lnk=False);put(can,e,0,.095,G+.01,0,1.05);put(lathe('cw',[(0,.043),(.0322,.043)],k.wax,40,lnk=False),e,0,.095,G+.01,0,1.05);put(lathe('f',[(.0004,0),(.004,.004),(.0052,.009),(.003,.02),(.0002,.032)],k.flame,14,lnk=False),e,0,.095,G+.058,0,1.1)
    fill_flowers(k,e,[(-.12,.105,G+.022,'m'),(-.08,.115,G+.022,'m'),(.08,.115,G+.022,'m'),(.12,.105,G+.022,'m')],.021)
def P_parivaar(k,r):
    e=openbox(k,r)
    for i in range(5):
        for j in range(3):put(k._lad,e,-.096+i*.048,-.108+j*.048,G+.028,i*j,1.08)
    jar(k,e,-.10,.085,G+.01,'nut',1.2);jar(k,e,-.03,.085,G+.01,'card',1.2);jar(k,e,.04,.085,G+.01,'nut',1.2);jar(k,e,.11,.085,G+.01,'rose',1.2)
def P_vanya(k,r):
    e=openbox(k,r);jar(k,e,-.10,.06,G+.01,'saf',1.45);jar(k,e,-.0,.07,G+.01,'card',1.45);jar(k,e,.10,.06,G+.01,'rose',1.45)
    b=lathe('ab',[(0,0),(.022,0),(.026,.004),(.03,.022),(.022,.04),(.008,.048),(.008,.058),(.0065,.058),(.0065,.047),(.02,.039),(.028,.022),(.024,.005),(0,.004)],k.glass,48,lnk=False);bl=lathe('al',[(0,.0045),(.0235,.0052),(.0272,.022),(.021,.036),(0,.0362)],k.attar,48,lnk=False);bs=lathe('as',[(.0085,.054),(.0085,.064),(.004,.066),(.009,.074),(.004,.084),(0,.085)],k.brass,40,lnk=False)
    for q in(b,bl,bs):put(q,e,-.085,-.075,G+.012,0,1.15)
    tin(k,e,.095,-.075,G+.012,.95,k.pista);fill_flowers(k,e,[(-.02,-.08,G+.03,'r'),(.02,-.06,G+.03,'i'),(.012,-.105,G+.028,'r'),(-.03,-.115,G+.026,'i')],.021)
PR=dict(vivaah=(P_vivaah,'#6e3358'),saptapadi=(P_saptapadi,'#8c5562'),karya=(P_karya,'#a9b78f'),sabha=(P_sabha,'#5b2a4d'),naam=(P_naam,'#b98282'),deepa=(P_deepa,'#3b1433'),parivaar=(P_parivaar,'#bccaa3'),vanya=(P_vanya,'#7f8f68'))
def lights():
    area((-1.1,-.9,1.5),(0,0,.1),.55,40,(1,.93,.85));area((1.3,-.3,.9),(0,0,.1),.8,14,(1,.8,.62));area((.4,1.2,1.5),(0,0,.1),.6,20,(1,.88,.75))
def camera(p,t,lens,fs=5.6,foc=None):
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.sensor_fit='HORIZONTAL';c.dof.use_dof=True;c.dof.aperture_fstop=fs;c.dof.focus_distance=foc or (Vector(t)-Vector(p)).length*.95;bpy.context.scene.camera=o;return o
def render(fn):
    if os.path.exists(fn):return
    t=time.time();bpy.context.scene.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',fn.split('/')[-1],round(time.time()-t,1),flush=True)
def product(n,frames,w,h,spp,out):
    fn,bg=PR[n];scene(n,w,h,spp,bg);k=mats();small(k);r=bpy.data.objects.new('r',None);link(r);fn(k,r);lights()
    top=n=='saptapadi';camera((0,-1.25,1.02 if not top else .72),(0,.03,.13 if not top else .165),70 if not top else 66);os.makedirs(out,exist_ok=True)
    for i in frames:r.rotation_euler=(0,0,.42+i/16*2*math.pi);render(f'{out}/{n}-{i:02d}.png')
def still(n,q=1,spp=40):
    if n=='personal':
        scene(n,int(1600*q),int(1200*q),spp,'#b98282');k=mats();small(k)
        cd=k.box[5];im=img('tex/card.png');r=bpy.data.objects.new('r',None);link(r);P_naam(k,r);lights();r.rotation_euler=(0,0,.12);co=camera((.02,-.52,.86),(0,.02,.10),52,8)
        from bpy_extras.object_utils import world_to_camera_view as wv
        bpy.context.view_layer.update();c=[o for o in bpy.data.objects if o.name.startswith('card')][0]
        print('CARD2',[(round(p.x,4),round(1-p.y,4)) for p in (wv(bpy.context.scene,co,c.matrix_world@Vector(v)) for v in((-.09,.06,.0002),(.09,.06,.0002),(.09,-.06,.0002),(-.09,-.06,.0002)))],flush=True)
    if n=='corporate':
        scene(n,int(1920*q),int(1080*q),spp,'#a9b78f');k=mats();r=bpy.data.objects.new('r',None);link(r)
        src=bpy.data.collections.new('src');giftbox(src,k.box,contents=False)
        for i in range(-4,5):
            for j in range(-3,6):
                e=bpy.data.objects.new('i',None);e.instance_type='COLLECTION';e.instance_collection=src;link(e);e.location=(i*.42,j*.40,0 if not(i==1 and j==0) else .12)
        area((-2.4,-1,2.0),(0,0,0),.7,120,(1,.93,.85));area((2,2.5,2.2),(0,.5,0),1.2,50,(1,.8,.65));camera((.1,-1.15,1.75),(.16,.25,.05),38,4)
    if n=='macro':
        scene(n,int(1600*q),int(1000*q),spp,'#3b1433');k=mats();r=bpy.data.objects.new('r',None);link(r);closed(k,r,(0,0,0),.35);area((-.7,.9,.55),(0,0,.14),.25,9,(1,.88,.72));area((.8,-.6,.8),(0,0,.14),.5,5,(1,.85,.8));camera((-.12,-.40,.32),(.035,.0,.135),60,1.8,.44)
    os.makedirs(R+'stills',exist_ok=True);render(f'{R}stills/{n}{"" if q==1 else "-t"}.png')
if __name__=='__main__':
    if sys.argv[1]=='test':
        for n in PR:product(n,[0],256,320,12,R+'pt')
        for n in('personal','corporate','macro'):still(n,.25,10)
    elif sys.argv[1]=='go':
        for n in('personal','corporate','macro'):still(n)
        for n in PR:product(n,range(16),600,750,20,R+'pr')
