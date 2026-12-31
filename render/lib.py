import bpy, json, re, math, random, numpy as np
from mathutils import Vector, Matrix
import os
R=os.path.join(os.environ.get('ADARA_WORK','work'),'')
L=json.load(open(R+'logo.json'))
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
JAMUN,PISTA,BRASS,IVORY,ROSE=map(lin,('#4A1C40','#CBD8B4','#D9A94E','#F5EFE4','#B98282'))
def paths(d,n=10):
    out=[];cur=None
    for cmd,args in re.findall(r'([MLCZ])([^MLCZ]*)',d):
        v=list(map(float,args.split()))
        if cmd=='M': cur=[(v[0],v[1])]
        elif cmd=='L': cur.append((v[0],v[1]))
        elif cmd=='C':
            p0=np.array(cur[-1]);p1,p2,p3=[np.array(v[i:i+2]) for i in (0,2,4)]
            for k in range(1,n+1):
                t=k/n;cur.append(tuple((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3))
        else:
            o=[cur[0]]
            for p in cur[1:]:
                if math.dist(p,o[-1])>.35:o.append(p)
            if math.dist(o[0],o[-1])<.35:o.pop()
            out.append(o)
    return out
def link(o,c=None): (c or bpy.context.scene.collection).objects.link(o); return o
def curve(name,polys,ext,bev,mat,c=None,res=2):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=ext;cu.bevel_depth=bev;cu.bevel_resolution=res
    for p in polys:
        s=cu.splines.new('POLY');s.points.add(len(p)-1)
        for q,(x,y) in zip(s.points,p): q.co=(x,y,0,1)
        s.use_cyclic_u=True
    if mat: cu.materials.append(mat)
    return link(bpy.data.objects.new(name,cu),c)
def mesh(name,v,f,mat=None,smooth=False,uv=None,c=None,lnk=True):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f])
    if uv is not None:
        u=m.uv_layers.new()
        for p in m.polygons:
            for li in p.loop_indices:u.data[li].uv=uv[m.loops[li].vertex_index]
    if mat:m.materials.append(mat)
    if smooth:
        for p in m.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,m)
    return link(o,c) if lnk else o
def lathe(name,prof,mat,n=48,flute=None,c=None,lnk=True):
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for k in range(n):
            a=2*math.pi*k/n;rr=r*(1+(flute(a,z) if flute else 0));v.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n;f.append((a,b,b+n,a+n))
    return mesh(name,v,f,mat,True,c=c,lnk=lnk)
def inst(o,loc,rot=(0,0,0),s=1,c=None):
    n=bpy.data.objects.new(o.name,o.data);n.location=loc;n.rotation_euler=rot;n.scale=(s,)*3 if not hasattr(s,'__len__') else s
    return link(n,c)
def mat(name,col,rough=.5,metal=0,coat=0,trans=0,sheen=0,bump=0,bscale=200,sub=0,emit=None,es=0,var=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    i=b.inputs;i['Base Color'].default_value=col;i['Roughness'].default_value=rough;i['Metallic'].default_value=metal
    i['Coat Weight'].default_value=coat;i['Coat Roughness'].default_value=.08;i['Transmission Weight'].default_value=trans
    i['Sheen Weight'].default_value=sheen;i['Subsurface Weight'].default_value=sub;i['Subsurface Radius'].default_value=(.02,.01,.006)
    if emit:i['Emission Color'].default_value=emit;i['Emission Strength'].default_value=es
    if bump or var:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale;n.inputs['Detail'].default_value=6
        tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],n.inputs['Vector'])
        if bump:
            bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.002
            t.links.new(n.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],i['Normal'])
        if var:
            oi=t.nodes.new('ShaderNodeObjectInfo');hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Color'].default_value=col
            mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=1-var;mr.inputs[4].default_value=1+var
            t.links.new(oi.outputs['Random'],mr.inputs[0]);t.links.new(mr.outputs[0],hs.inputs['Value']);t.links.new(hs.outputs[0],i['Base Color'])
    return m
def img(p,cs='sRGB'):
    i=bpy.data.images.load(p if p[0]=='/' else R+p,check_existing=True);i.colorspace_settings.name=cs;return i
def texmat(name,im,rough=.5,bump=.15,foil=None,coat=0):
    m=mat(name,(1,1,1,1),rough,coat=coat,bump=bump,bscale=500);t=m.node_tree;b=t.nodes['Principled BSDF']
    x=t.nodes.new('ShaderNodeTexImage');x.image=img(im);t.links.new(x.outputs[0],b.inputs['Base Color'])
    if foil:
        y=t.nodes.new('ShaderNodeTexImage');y.image=img(foil,'Non-Color')
        g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.8;t.links.new(y.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Metallic'])
        r=t.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=rough;r.inputs[4].default_value=.25;t.links.new(y.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
# rigid box -------------------------------------------------------------
def slab(name,x0,x1,y0,y1,z0,z1,mats,uvf,c,bev=.0016):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    F=[('b',(0,2,3,1)),('t',(4,5,7,6)),('f',(0,1,5,4)),('k',(2,6,7,3)),('l',(0,4,6,2)),('r',(1,3,7,5))]
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],[f for _,f in F]);u=m.uv_layers.new()
    for q in mats:m.materials.append(q)
    for p,(k,_) in zip(m.polygons,F):
        for li in p.loop_indices:
            co=m.vertices[m.loops[li].vertex_index].co;mi,uv=uvf(k,co);p.material_index=mi;u.data[li].uv=uv
    o=link(bpy.data.objects.new(name,m),c);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE';return o
def giftbox(c,mats,W=.34,D=.32,H=.14,LH=None,contents=True):
    """mats: lid,band,pista,inner,ivory,card ; returns lid empty, base parts"""
    lid,band,pi,inner,iv,card=mats;LH=LH or H*.62;T=.004;w,d=W/2,D/2
    base=bpy.data.objects.new('base',None);link(base,c);L_=bpy.data.objects.new('lidpivot',None);link(L_,c);L_.location=(0,d,H)
    flat=lambda k,co:(0,(co.x*3,co.y*3+co.z*3));g=.0035
    parts=[slab('bb',-w+g,w-g,-d+g,d-g,0,T,[pi],flat,c)]
    parts+=[slab('bw',a,b_,e,f,0,H-.006,[pi],flat,c) for a,b_,e,f in((-w+g,w-g,-d+g,-d+g+T),(-w+g,w-g,d-g-T,d-g),(-w+g,-w+g+T,-d+g,d-g),(w-g-T,w-g,-d+g,d-g))]
    TH=D+2*LH*(D/ D)
    def uvl(k,co):
        x=co.x/W+.5
        if k=='t':return 0,(x,(co.y+d+LH)/(D+2*LH))
        if k=='f':return 0,(x,(co.z-(H-LH))/(D+2*LH))
        if k=='k':return 0,(x,1-(co.z-(H-LH))/(D+2*LH))
        if k in'lr':return 1,((co.z-(H-LH))/LH,(co.y/D+.5)*1.15)
        return 2,(x,co.y/D+.5)
    ls=[slab('lt',-w,w,-d,d,H-T,H,[lid,band,inner],uvl,c)]
    ls+=[slab('lw',a,b_,e,f,H-LH,H-T*.5,[lid,band,pi],uvl,c) for a,b_,e,f in((-w,w,-d,-d+.003),(-w,w,d-.003,d),(-w,-w+.003,-d,d),(w-.003,w,-d,d))]
    for o in ls:o.parent=L_;o.location=(0,-d,-H)
    for o in parts:o.parent=base
    if contents:
        n=36;v=[];f=[]
        for j in range(n+1):
            for i in range(n+1):
                x,y=i/n*2-1,j/n*2-1;e=(1-x**6)*(1-y**6);z=H*.45+.035*e**.35+.004*math.sin(x*9+y*4)*math.cos(y*7-x*3)*e
                v.append((x*(w-g-T),y*(d-g-T),z))
        for j in range(n):
            for i in range(n):a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
        t=mesh('tissue',v,f,iv,True,c=c);t.parent=base
        cd=mesh('card',[(-.09,-.06,0),(.09,-.06,0),(.09,.06,0),(-.09,.06,0)],[(0,1,2,3)],card,uv=[(0,0),(1,0),(1,1),(0,1)],c=c)
        s=cd.modifiers.new('s','SOLIDIFY');s.thickness=.0012;cd.location=(0,-.01,H*.45+.041);cd.rotation_euler=(.0,.0,.09);cd.parent=base
    return L_,base
def boxmats():
    iv=mat('tissue',IVORY,.7,bump=.5,bscale=60,sheen=.3)
    return [texmat('lid','tex/lid.png',.5,.12,'tex/foil.png'),texmat('band','tex/band.png',.55),mat('pista',PISTA,.6,bump=.15,bscale=500),texmat('inner','tex/inner.png',.6),iv,texmat('card','tex/card.png',.75,.25)]
def flower(name,m,n=70,seed=1):
    random.seed(seed);v=[];f=[]
    for i in range(n):
        z=1-2*(i+.5)/n*.98;a=i*2.39996;r=math.sqrt(max(0,1-z*z));d=Vector((r*math.cos(a),r*math.sin(a),z));up=Vector((0,0,1)) if abs(z)<.95 else Vector((1,0,0))
        s=d.cross(up).normalized();t=s.cross(d);w=.3+random.random()*.12;tw=random.uniform(-.5,.5);s2=s*math.cos(tw)+t*math.sin(tw);t2=t*math.cos(tw)-s*math.sin(tw)
        k=len(v);v+=[d*.45-s2*w*.4,d*.45+s2*w*.4,d*.85+s2*w+t2*.12,d*.85-s2*w+t2*.12,d*1.05+s2*w*.75+t2*.34,d*1.0-s2*w*.75+t2*.3]
        f+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4,k+5)]
    return mesh(name,v,f,m,True,lnk=False)
def area(loc,to,size,power,col,c=None):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=power;l.color=col[:3];o=link(bpy.data.objects.new('a',l),c);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def setup(w,h,spp):
    s=bpy.context.scene
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    s.render.engine='CYCLES';cy=s.cycles;cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=4;cy.transparent_max_bounces=6
    cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    if not s.world:s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True
    return s
