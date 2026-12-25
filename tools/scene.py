# Общи 3D модели: кен, цитруси, плодове. Рендира се с прозрачен фон.
# blender -b -P tools/scene.py -- <samples> <ширина> <изход-папка> <кадър> [<кадър> ...]
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=sys.argv[sys.argv.index('--')+1:]
SPP,WID,OUT,JOBS=int(A[0]),int(A[1]),A[2],A[3:]
RAD=float(os.environ.get('RAD','.33'))   # радиус на кена: .33 обикновен, .285 тънък
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
mix=lambda a,b,t: tuple(x+(y-x)*t for x,y in zip(a,b))
clamp=lambda x,a=0.,b=1.: max(a,min(b,x))
def smooth(a,b,x): t=clamp((x-a)/(b-a)); return t*t*(3-2*t)
def eout(t,p=4): return 1-(1-clamp(t))**p
def back(t,s=1.4): t=clamp(t)-1; return 1+t*t*((s+1)*t+s)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def link(o,c=None): (c or sc.collection).objects.link(o); return o
def mesh(name,v,f,mat=None,sm=True):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]); m.update()
    if sm: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m)
    if mat: m.materials.append(mat)
    return o
def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    for n,v in k.items():
        n=n.replace('_',' ')
        if n in b.inputs: b.inputs[n].default_value=v
        else: print('NO INPUT',n)
    return m
def N(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def bump(m,scale,strength,dist=.01,detail=3):
    t=m.node_tree; no=N(m,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=detail
    co=N(m,'ShaderNodeTexCoord'); t.links.new(co.outputs['Object'],no.inputs['Vector'])
    bu=N(m,'ShaderNodeBump'); bu.inputs['Strength'].default_value=strength; bu.inputs['Distance'].default_value=dist
    t.links.new(no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']); return no
def ramp(m,no,cols,inp='Base Color'):
    t=m.node_tree; r=N(m,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for x,(p,c) in zip(e,cols): x.position=p; x.color=c
    t.links.new(no.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],t.nodes['Principled BSDF'].inputs[inp])

# ---------- кен ----------
SEG=512
def smooth(prof,k=10,rmax=9):
    """заобля профила (центростремителен Catmull-Rom), за да няма ръбове по силуета"""
    P=[Vector((r,z)) for r,z in prof]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        t0=0; t1=t0+(b-a).length**.5; t2=t1+(c-b).length**.5; t3=t2+(d-c).length**.5
        for i in range(k):
            t=t1+(t2-t1)*i/k
            A1=a.lerp(b,(t-t0)/(t1-t0)); A2=b.lerp(c,(t-t1)/(t2-t1)); A3=c.lerp(d,(t-t2)/(t3-t2))
            B1=A1.lerp(A2,(t-t0)/(t2-t0)); B2=A2.lerp(A3,(t-t1)/(t3-t1)); C=B1.lerp(B2,(t-t1)/(t2-t1)); out.append((min(C.x,rmax),C.y))
    return out+[prof[-1]]
def lathe(prof,seg=SEG,uv=False):
    v=[];f=[]
    for r,z in prof:
        for i in range(seg):
            a=2*math.pi*i/seg; v.append((r*math.sin(a),-r*math.cos(a),z))
    n=len(prof)
    for j in range(n-1):
        for i in range(seg):
            k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return v,f
glass_drop=mat('drop',Base_Color=(1,1,1,1),Roughness=.02,IOR=1.33,Transmission_Weight=1.)
alu=mat('alu',Base_Color=(.86,.87,.89,1),Metallic=1.,Roughness=.22)
def can(fl,seed=1,drops=420,opened=False):
    root=bpy.data.objects.new('can_'+fl,None); link(root)
    R=RAD
    body=[(R*.80,.03),(R*.90,.055),(R*.97,.09),(R,.13)]+[(R,.13+.89*i/12) for i in range(1,13)]+[(R*.985,1.05),(R*.94,1.085),(R*.875,1.115),(R*.835,1.135)]
    v,f=lathe(smooth(body,8,R)); o=mesh('body',v,f)
    uv=o.data.uv_layers.new(name='UV'); z0,z1=.03,1.135
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi=o.data.loops[li].vertex_index; i=vi%SEG; u=i/SEG
            if p.index%SEG==SEG-1 and i==0: u=1
            uv.data[li].uv=((u+.5)%1. if not(p.index%SEG==SEG//2-1 and i==SEG//2) else 1.,(v[vi][2]-z0)/(z1-z0))
    m=mat('lbl_'+fl,Metallic=.12,Roughness=.3,Coat_Weight=.7,Coat_Roughness=.08)
    im=N(m,'ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{ROOT}/labels/{fl}.png'); im.extension='EXTEND'
    m.node_tree.links.new(im.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); o.data.materials.append(m); link(o).parent=root
    top=[(R*.835,1.135),(R*.85,1.15),(R*.865,1.165),(R*.86,1.18),(R*.835,1.182),(R*.815,1.17),(R*.80,1.13),(R*.77,1.12),(R*.74,1.135),(R*.4,1.138),(0.001,1.138)]
    v,f=lathe(smooth(top[:10],8)+[top[10]]); link(mesh('lid',v,f,alu)).parent=root
    v,f=lathe([(0.001,.06)]+smooth([(R*.5,.05),(R*.68,.015),(R*.74,0),(R*.785,.012),(R*.80,.03)],8)); link(mesh('bot',v,f,alu)).parent=root
    # езиче
    k=RAD/.33*.84; cu=bpy.data.curves.new('tab','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.003; cu.bevel_depth=.0045; cu.bevel_resolution=4
    def spl(w,y0,y1,e):
        sp=cu.splines.new('POLY'); n=72; sp.points.add(n-1); sp.use_cyclic_u=True
        for i in range(n):
            a=2*math.pi*i/n; c_,s_=math.cos(a),math.sin(a); f=lambda q:math.copysign(abs(q)**e,q)
            sp.points[i].co=(w*f(c_)*k,((y0+y1)/2+(y1-y0)/2*f(s_))*k,0,1)
    spl(.064,-.045,.150,.72); spl(.040,.045,.126,.8)
    t=bpy.data.objects.new('tab',cu); cu.materials.append(alu); link(t); t.parent=root; t.location=(0,-.045*k,1.156)
    if opened: t.rotation_euler=(.42,0,0); t.location.z+=.012
    bpy.ops.mesh.primitive_cylinder_add(radius=.020*k,depth=.024,vertices=64,location=(0,-.045*k,1.155)); t=bpy.context.object; t.data.materials.append(alu); t.parent=root
    if opened:
        blk=mat('hole',Base_Color=(.004,.004,.005,1),Roughness=.3)
        for sc_,z_,mm in [(1.12,1.1392,alu),(1.,1.1405,blk)]:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.062,segments=64,ring_count=32,location=(0,-RAD*.50,z_)); h=bpy.context.object; h.scale=(1.1*sc_,1.12*sc_,.03); h.data.materials.append(mm); h.parent=root
    for ob in root.children: 
        if ob.type=='MESH':
            for p in ob.data.polygons: p.use_smooth=True
    # капчици конденз
    rnd=random.Random(seed); V=[];F=[]
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); sv=[x.co.copy() for x in bm.verts]; sf=[[q.index for q in x.verts] for x in bm.faces]; bm.free()
    for _ in range(drops):
        a=rnd.uniform(-math.pi,math.pi); z=rnd.uniform(.12,1.04); r=.003+.010*rnd.random()**3.2; st=1+rnd.random()*(1.2 if r>.009 else .3)
        n=Vector((math.sin(a),-math.cos(a),0)); t=Vector((math.cos(a),math.sin(a),0)); b=len(V)
        for p in sv: V.append(n*(R+p.z*r*.55)+t*(p.x*r)+Vector((0,0,z+p.y*r*st)))
        F+=[[i+b for i in q] for q in sf]
    d=link(mesh('drops',V,F,glass_drop)); d.parent=root; d.visible_shadow=False
    return root

# ---------- плодове ----------
def uvs(rad=1,fn=None,su=64,sv=40):
    v=[];f=[]
    for j in range(sv+1):
        th=math.pi*j/sv
        for i in range(su):
            ph=2*math.pi*i/su; d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th))); p=d*rad
            if fn: p=fn(p,th,ph)
            v.append(p)
    for j in range(sv):
        for i in range(su): k=(i+1)%su; f.append((j*su+i,(j+1)*su+i,(j+1)*su+k,j*su+k))
    return v,f
def tube(pts,r,seg=10):
    v=[];f=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); s=d.cross(Vector((0,1,.01))).normalized(); u=d.cross(s); rr=r(i/(len(pts)-1)) if callable(r) else r
        for k in range(seg): a=2*math.pi*k/seg; v.append(p+(s*math.cos(a)+u*math.sin(a))*rr)
    for i in range(len(pts)-1):
        for k in range(seg): q=(k+1)%seg; f.append((i*seg+k,i*seg+q,(i+1)*seg+q,(i+1)*seg+k))
    return v,f
stem=mat('stem',Base_Color=(.16,.26,.04,1),Roughness=.5)
leafm=mat('leaf',Base_Color=(.05,.22,.02,1),Roughness=.32,Coat_Weight=.3,Subsurface_Weight=.15,Subsurface_Radius=(.05,.1,.02),Subsurface_Scale=.1)
wv=bump(leafm,9,.25,.02); ramp(leafm,wv,[(.3,(.03,.15,.012,1)),(.7,(.12,.36,.04,1))])
def leaf(L=.34,W=.15,lobed=False):
    v=[];f=[];nu,nv=28,14
    for i in range(nu+1):
        u=i/nu; w=W*math.sin(math.pi*u**.8)**.9*(1-.25*u)
        if lobed: w=W*1.5*math.sin(math.pi*u**.7)**.7*(1+.28*math.cos(u*15))
        for j in range(nv+1):
            s=j/nv*2-1; vein=.006*math.cos((abs(s)*2.2-u*7)*math.pi*2)*(abs(s)*(1-abs(s))*3)
            v.append((s*w,.22*L*u*u*1.6-.0*abs(s)+.10*abs(s)*w*3+vein-.012*math.exp(-(s*9)**2),u*L))
    for i in range(nu):
        for j in range(nv): a=i*(nv+1)+j; f.append((a,a+1,a+nv+2,a+nv+1))
    o=mesh('leaf',v,f,leafm); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.004; return link(o)
def emp(): return link(bpy.data.objects.new('g',None))
def P(o,p): o.parent=p; return o

def half_uv(y): pass
def petal_mat(name,c1,c2,sc=4,rough=.4,sub=.3):
    m=mat(name,Roughness=rough,Subsurface_Weight=sub,Subsurface_Radius=(.3,.2,.1),Subsurface_Scale=.05); ramp(m,bump(m,sc,.08),[(.3,lin(c1)),(.72,lin(c2))]); return m
def rind(name,c1,c2):
    m=mat(name,Roughness=.36,Coat_Weight=.35,Coat_Roughness=.25,Subsurface_Weight=.15,Subsurface_Radius=(.2,.1,.02),Subsurface_Scale=.05)
    t=m.node_tree; co=N(m,'ShaderNodeTexCoord'); vo=N(m,'ShaderNodeTexVoronoi',feature='SMOOTH_F1'); vo.inputs['Scale'].default_value=34; t.links.new(co.outputs['Object'],vo.inputs['Vector'])
    bu=N(m,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.02; t.links.new(vo.outputs['Distance'],bu.inputs['Height']); t.links.new(bu.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    no=N(m,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; t.links.new(co.outputs['Object'],no.inputs['Vector']); ramp(m,no,[(.3,lin(c1)),(.7,lin(c2))]); return m
CIT={'lime':('#4e8a12','#8dbb2a','#b9cf3f','#dfe88a',.0),'lemon':('#f2b705','#ffd52e','#f7dc4a','#fff2a8',.2),'grapefruit':('#f08a1c','#f9b545','#ee4a3a','#ff9a7c',.0),'orange':('#ee7a06','#fb9d1c','#fb8a0a','#ffc04a',.0)}
RM={}
def cit(k):
    if k not in RM:
        a,b,c,d,e=CIT[k]; pulp=mat('pulp'+k,Roughness=.16,Subsurface_Weight=.6,Subsurface_Radius=(.4,.25,.1),Subsurface_Scale=.05,Coat_Weight=.7,Coat_Roughness=.1)
        t=pulp.node_tree; uv=N(pulp,'ShaderNodeUVMap'); vo=N(pulp,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=1; t.links.new(uv.outputs[0],vo.inputs['Vector'])
        bu=N(pulp,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.01; bu.invert=True; t.links.new(vo.outputs['Distance'],bu.inputs['Height']); t.links.new(bu.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
        ramp(pulp,vo,[(.05,lin(d)),(.75,lin(c))])
        RM[k]=(rind('r'+k,a,b),pulp,petal_mat('pith'+k,'#f7f0d2','#fffbe9',9,.6,.3))
    return RM[k]
def lf(k=1.): g=emp(); P(leaf(.44,.17),g).location=(0,0,-.22); g.scale=(k,)*3; return g
def whole(k,R=.26):
    g=emp(); e=CIT[k][4]; r=cit(k)[0]
    def fn(p,th,ph):
        q=p.copy(); tip=math.exp(-(th/.32)**2)+math.exp(-((math.pi-th)/.30)**2)
        q.z*=1+e*.6+.16*tip*(1 if e else .22); return q*(1+.012*math.sin(ph*3+th*2))
    v,f=uvs(R,fn,96,64); P(link(mesh('w',v,f,r)),g)
    v,f=uvs(.022,None,16,10); s=P(link(mesh('nub',v,f,stem)),g); s.location=(0,0,R*(1+e*.6+(.14 if e else .02))); s.scale=(1,1,.5); return g
def face(g,k,R,y,sg=-1,n=10):
    """резен: месото на сегменти върху бяла кора; лице към камерата (-y)"""
    _,pulp,pith=cit(k); rr=R*.965; v=[(0,y,0)];f=[]
    for i in range(96): a=2*math.pi*i/96; v.append((rr*math.cos(a),y,rr*math.sin(a)))
    for i in range(96): f.append((0,1+i,1+(i+1)%96))
    P(link(mesh('pf',v,f,pith,False)),g)
    rnd=random.Random(5); V=[];F=[];UV=[]; nu,nv=22,14
    for s in range(n):
        a0=2*math.pi*s/n+.02; a1=2*math.pi*(s+1)/n+.02; b=len(V); ox=rnd.random()*9
        for i in range(nu+1):
            u=i/nu; rad=R*(.09+.785*u)
            gap=.012*R/rad*1.6; A0,A1=a0+gap,a1-gap; mid=(A0+A1)/2; hw=(A1-A0)/2
            cr=1-max(0,(u-.80)/.20)**3*.42; cr*=min(1,.35+u*6)     # заоблени ъгли
            for j in range(nv+1):
                w=j/nv*2-1; a=mid+w*hw*cr; ri=rad-R*.03*abs(w)**4*max(0,u-.5)*2
                h=.016*(1-abs(w)**5)*min(1,u*7)*min(1,(1-u)*9+.05)
                V.append((ri*math.cos(a),y+sg*(.003+h),ri*math.sin(a))); UV.append((u*3.4+ox,(w*hw*rad/R)*17+ox))
        for i in range(nu):
            for j in range(nv): a=b+i*(nv+1)+j; F.append((a,a+1,a+nv+2,a+nv+1))
    o=mesh('seg',V,F,pulp); l=o.data.uv_layers.new(name='UVMap')
    for lo in o.data.loops: l.data[lo.index].uv=UV[lo.vertex_index]
    P(link(o),g)
def slice_(k,R=.27,th=.055):
    g=emp(); r=cit(k)[0]; pf=[(R*.965,-th/2),(R*.99,-th/2+.004),(R,-th/4),(R,th/4),(R*.99,th/2-.004),(R*.965,th/2)]
    v,f=lathe(pf,128); o=P(link(mesh('ring',v,f,r)),g); o.rotation_euler=(math.pi/2,0,0)
    face(g,k,R,-th/2,-1); face(g,k,R,th/2,1); return g
def halfc(k,R=.27):
    g=emp(); r=cit(k)[0]; e=CIT[k][4]; pf=[(max(.0005,R*math.sin(a)),-R*(1+e*.7)*math.cos(a)) for a in np.linspace(0,math.pi/2,30)]
    v,f=lathe(pf,128); o=P(link(mesh('hs',v,f,r)),g); o.rotation_euler=(math.pi/2,0,0); face(g,k,R*1.036,0,-1); return g
def blossom(k=1.):
    g=emp(); pm=petal_mat('pet','#f3efe6','#ffffff',5,.45,.5); ym=petal_mat('sta','#f0b81e','#ffd75a',9,.6,.2)
    for i in range(5):
        v=[];f=[]
        for a in range(17):
            u=a/16; w=.075*math.sin(math.pi*min(1,u**.75*.97+.02))**.8
            for b in range(9): s=b/8*2-1; v.append((s*w,-.10*u*u*.2-.05*math.sin(u*2.6)+.03*(s*s)*-1-.0*u,.02+u*.21))
        for a in range(16):
            for b in range(8): q=a*9+b; f.append((q,q+1,q+10,q+9))
        o=mesh('pt',v,f,pm); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.006; P(link(o),g).rotation_euler=(0,2*math.pi*i/5+.1*(i%2),0)
    for i in range(16):
        a=2*math.pi*i/16; v,f=tube([Vector((0,-.01,0)),Vector((.03*math.cos(a),-.06,.03*math.sin(a))),Vector((.045*math.cos(a),-.105,.045*math.sin(a)))],.0028,6); P(link(mesh('f',v,f,pm)),g)
        v,f=uvs(.009,None,10,8); o=P(link(mesh('an',v,f,ym)),g); o.location=(.045*math.cos(a),-.108,.045*math.sin(a))
    g.scale=(k,)*3; return g
def peel(k,t,R=.27):
    """обелване: кората е спирала върху плода, която се отлепя отдолу и увисва като пружина; t 0..1"""
    g=emp(); r,pulp,pith=cit(k); e=CIT[k][4]
    v,f=uvs(R*.955,lambda p,th,ph:Vector((p.x,p.y,p.z*(1+e*.6)))*(1+.006*math.cos(ph*10)),96,64); P(link(mesh('in',v,f,pith)),g)
    turns=5.2; n=720; m=10; V=[];F=[]; s0=t*1.02
    def at(s,w):
        th=math.pi*(1-s); th=max(.02,min(math.pi-.02,th)); ph=turns*2*math.pi*s
        th2=max(.004,min(math.pi-.004,th-w*math.pi/turns*.498)); d=max(0,s0-s)*turns     # d: обиколки след отлепването
        rr=R*math.sin(th2); z=R*(1+e*.6)*math.cos(th2)
        if d<=0: return Vector((rr*math.cos(ph),rr*math.sin(ph),z))
        k1=smooth(0,.9,d); coil=R*(1.10+.03*math.sin(ph*.5)); wz=w*R*math.pi/turns*.485*.92
        zc=R*(1+e*.6)*math.cos(th); q=Vector((rr*math.cos(ph),rr*math.sin(ph),z)).lerp(Vector(((coil+wz*.25)*math.cos(ph),(coil+wz*.25)*math.sin(ph),zc+wz)),k1)
        q.z-=.060*d**1.4; return q
    for i in range(n+1):
        s=i/n; tp=min(1,s*16+.05)*min(1,(1-s)*16+.05)
        for j in range(m+1): V.append(at(s,(j/m*2-1)*tp))
    for i in range(n):
        for j in range(m): a=i*(m+1)+j; F.append((a,a+m+1,a+m+2,a+1))
    o=mesh('peel',V,F,r); o.data.materials.append(pith); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.014; md.offset=-1; md.material_offset=1; md.use_even_offset=False; P(link(o),g); return g
def apple(k=1.):
    g=emp(); m=mat('apple',Roughness=.2,Coat_Weight=.6,Coat_Roughness=.12,Subsurface_Weight=.2,Subsurface_Radius=(.2,.25,.05),Subsurface_Scale=.05)
    t=m.node_tree; co=N(m,'ShaderNodeTexCoord'); mp=N(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,1.1); no=N(m,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; t.links.new(co.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],no.inputs['Vector'])
    cr=N(m,'ShaderNodeValToRGB'); E=cr.color_ramp.elements; E[0].position=.3; E[0].color=lin('#6fae1c'); E[1].position=.75; E[1].color=lin('#b5d84a'); t.links.new(no.outputs[0],cr.inputs[0])
    vo=N(m,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=24; t.links.new(co.outputs['Object'],vo.inputs['Vector']); r2=N(m,'ShaderNodeValToRGB'); e=r2.color_ramp.elements; e[0].position=.05; e[0].color=(1,1,1,1); e[1].position=.10; e[1].color=(0,0,0,1); t.links.new(vo.outputs['Distance'],r2.inputs[0])
    mx=N(m,'ShaderNodeMix',data_type='RGBA'); mx.inputs[7].default_value=lin('#e6f0a8'); t.links.new(r2.outputs[0],mx.inputs[0]); t.links.new(cr.outputs[0],mx.inputs[6]); t.links.new(mx.outputs[2],t.nodes['Principled BSDF'].inputs['Base Color'])
    def fn(p,th,ph):
        w=math.sin(th)**.86*(1+.09*math.cos(th))*(1+.022*math.cos(5*ph)*(.3+max(0,-math.cos(th)))); z=.90*math.cos(th)-.30*math.exp(-(th/.42)**2)+.20*math.exp(-((math.pi-th)/.40)**2)
        return Vector((math.cos(ph)*w,math.sin(ph)*w,z))*.27
    v,f=uvs(.27,fn,128,96); P(link(mesh('ap',v,f,m)),g)
    v,f=tube([Vector((0,0,.13)),Vector((.005,0,.22)),Vector((.03,0,.33))],lambda u:.008+.005*max(0,u-.8)/.2); P(link(mesh('s',v,f,mat('wood',Base_Color=lin('#5a3a1a'),Roughness=.7))),g)
    l=P(leaf(.26,.10),g); l.location=(.01,0,.24); l.rotation_euler=(.3,1.05,-.2); g.scale=(k,)*3; return g
def strawberry(k=1.):
    g=emp(); n=230; sd=[]
    for i in range(n): z=1-2*(i+.5)/n; a=i*2.39996; sd.append((math.sqrt(1-z*z)*math.cos(a),math.sqrt(1-z*z)*math.sin(a),z))
    S=np.array(sd)
    def shape(d):
        th=math.acos(max(-1,min(1,d[2]))); w=math.sin(th)**.9*(1.0+.34*math.cos(th))*(1-.10*math.exp(-(th/.5)**2)); z=1.12*math.cos(th)-.12*math.exp(-(th/.5)**2)-.08; ph=math.atan2(d[1],d[0]); return Vector((math.cos(ph)*w,math.sin(ph)*w*.94,z))*.235
    def fn(p,th,ph):
        d=np.array(p.normalized()); c=S@d; dim=np.exp((c-1)/.0016).sum(); return shape(d)*(1-.055*min(1,dim))
    v,f=uvs(1,fn,260,180); m=mat('sb',Roughness=.2,Coat_Weight=.8,Coat_Roughness=.12,Subsurface_Weight=.3,Subsurface_Radius=(.4,.05,.03),Subsurface_Scale=.05); ramp(m,bump(m,3,.02),[(.25,lin('#b10d14')),(.75,lin('#e0201c'))]); P(link(mesh('sb',v,f,m)),g)
    sm=mat('seed',Roughness=.4); ramp(sm,bump(sm,6,.02),[(.3,lin('#d9a12a')),(.7,lin('#f0cf62'))]); v0,f0=uvs(1,lambda p,th,ph:Vector((p.x*.0062,p.y*.0034,p.z*.0105)),12,8); base=mesh('sd',v0,f0,sm).data
    for d in sd:
        if d[2]>.93: continue
        p=shape(d); nn=Vector((d[0],d[1],d[2]*.6+.12)).normalized(); o=P(link(bpy.data.objects.new('s',base)),g); o.location=p*.972; o.rotation_euler=nn.to_track_quat('Y','Z').to_euler()
    for i in range(10):
        l=P(leaf(.17+.03*(i%3),.05),g); l.location=(0,0,.205); l.rotation_euler=(0,0,0); a=2*math.pi*i/10; l.matrix_basis=Matrix.Translation((0,0,.215))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-1.5+.22*(i%2),4,'X')
    v,f=tube([Vector((0,0,.2)),Vector((.01,0,.29)),Vector((.05,0,.36))],.009); P(link(mesh('s',v,f,stem)),g); g.scale=(k,)*3; return g
def blueberry(k=1.):
    m=bpy.data.materials.get('bb')
    if not m: m=mat('bb',Roughness=.55,Sheen_Weight=.5,Coat_Weight=.15); ramp(m,bump(m,5,.05,detail=6),[(.3,lin('#1b2350')),(.72,lin('#5a6aa8'))])
    def fn(p,th,ph):
        cr=math.exp(-((th-.36)/.09)**2)*(.05+.07*max(0,math.cos(5*ph))**1.5); return p*(1-.20*math.exp(-(th/.26)**2)+cr)*Vector((1,1,.92)).x if False else Vector((p.x*(1+cr*.6),p.y*(1+cr*.6),p.z*.9-.04*math.exp(-(th/.27)**2)+cr*.22))
    g=emp(); v,f=uvs(.16,fn,96,64); P(link(mesh('b',v,f,m)),g); g.scale=(k,)*3; return g
def berries():
    g=emp()
    for x,z,y,k,a,b in [(-.17,-.10,0,1.05,-.9,-.35),(.16,-.12,-.05,1.0,-1.0,.4),(0,.13,.06,1.02,-.7,.1),(.29,.13,.12,.8,-.9,.5)]:
        o=P(blueberry(k),g); o.location=(x,y,z); o.rotation_euler=(-a,b,0)
    l=P(leaf(.3,.12),g); l.location=(-.1,.05,.2); l.rotation_euler=(.2,-.9,0); return g
# ---------- светлина ----------
def area(loc,rot,sx,sy,e,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e*.72; l.color=c
    o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=rot; o.visible_camera=False; return o
def look(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,sx,sy,e,t in [((-3.2,-2.6,1.6),.7,3.2,95,(0,0,.5)),((3.4,-2.2,1.4),.5,3.0,70,(0,0,.5)),((.3,-4.2,3.6),3,1.2,130,(0,0,.5)),((-1.6,2.0,2.4),1.5,1.5,120,(0,0,.6)),((2.3,2.0,2.2),1.5,1.5,120,(0,0,.6))]:
    look(area(loc,(0,0,0),sx,sy,e),t)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.40
# светла горница, тъмен под: металът и лакът имат какво да отразяват
_t=w.node_tree; _c=N(w,'ShaderNodeTexCoord'); _s=N(w,'ShaderNodeSeparateXYZ'); _r=N(w,'ShaderNodeValToRGB'); _m=N(w,'ShaderNodeMapRange'); _m.inputs[1].default_value=-1
_t.links.new(_c.outputs['Generated'],_s.inputs[0]); _t.links.new(_s.outputs['Z'],_m.inputs[0]); _t.links.new(_m.outputs[0],_r.inputs[0]); _t.links.new(_r.outputs[0],_t.nodes['Background'].inputs[0])
_e=_r.color_ramp.elements; _e[0].position=.12; _e[0].color=(.42,.42,.44,1); _e[1].position=1; _e[1].color=(1.9,1.9,1.9,1)
for _p,_v in ((.46,.62),(.54,1.05),(.72,.80)): _q=_e.new(_p); _q.color=(_v,_v,_v,1)
cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); sc.camera=co
r=sc.render; r.engine='CYCLES'; r.resolution_x=WID; r.resolution_y=round(WID*9/16); r.resolution_percentage=100
cy=sc.cycles; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.006; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=14; cy.transmission_bounces=12; cy.transparent_max_bounces=8; cy.glossy_bounces=14; cy.diffuse_bounces=6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=(d.type!='CPU')
cy.device='GPU'; r.use_persistent_data=False
sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'
def shoot(path): r.filepath=path; bpy.ops.render.render(write_still=True)


r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; cam.type='ORTHO'
ONE={'apple':apple,'strawberry':strawberry,'berries':berries,'blueberry':blueberry,'blossom':blossom,'leaf':lambda:lf(1.)}
for k in CIT: ONE[k]=(lambda k=k:whole(k)); ONE[k+'-slice']=(lambda k=k:slice_(k)); ONE[k+'-half']=(lambda k=k:halfc(k))
POSE={'apple':(.30,.12,.2),'strawberry':(.12,.32,.3),'berries':(0,0,0),'blueberry':(.95,.3,0),'blossom':(.25,0,.35),'leaf':(.2,.5,.3)}
def wipe():
    for o in list(bpy.data.objects):
        if o.type not in('LIGHT','CAMERA'): bpy.data.objects.remove(o,do_unlink=True)
def front(scale,w,h,z,cz=0): r.resolution_x=w; r.resolution_y=h; cam.ortho_scale=scale; cam.type='ORTHO'; co.location=(0,-6,z); look(co,(0,0,cz))
for J in JOBS:
    q=J.split(':'); tgt={'turn':f'{q[1]}-{int(q[2]):02d}' if q[0]=='turn' else '','peel':f'{int(q[2]):02d}' if q[0]=='peel' else ''}.get(q[0]) or J.replace(':','-')
    if os.path.exists(f'{OUT}/{tgt}.png') and not os.environ.get('FORCE'): continue
    wipe(); p=J.split(':'); m=p[0]; path=f'{OUT}/'+J.replace(':','-')
    if m=='fruit':
        g=ONE[p[1]](); g.rotation_euler=POSE.get(p[1],(.25,.15,.45) if 'slice' in p[1] or 'half' in p[1] else (.5,.35,.2)); g.location=(0,0,.5); front(.86,WID,WID,.6,.5)
    elif m=='can': c=can(p[1],drops=int(os.environ.get('DROPS','420'))); front(1.26,round(WID*.62),WID,1.15,.585)
    elif m=='turn':      # turn:<вкус>:<кадър>:<общо>
        c=can(p[1],drops=0); c.rotation_euler=(0,0,2*math.pi*int(p[2])/int(p[3])); front(1.26,round(WID*.62),WID,1.0,.585); path=f'{OUT}/{p[1]}-{int(p[2]):02d}'
    elif m=='top':       # поглед отгоре, за кашона
        c=can(p[1],drops=0); r.resolution_x=r.resolution_y=WID; cam.ortho_scale=RAD*2.1; co.location=(0,0,6); co.rotation_euler=(0,0,0)
    elif m=='lid':       # lid:<вкус>:<0 затворен, 1 отворен>
        c=can(p[1],drops=900,opened=p[2]=='1'); r.resolution_x=round(WID*1.0); r.resolution_y=WID; cam.type='PERSP'; cam.lens=128; co.location=(0,-2.05,2.95); look(co,(0,0,.98))
    elif m=='peel':      # peel:<плод>:<кадър>:<общо>
        g=peel(p[1],int(p[2])/(int(p[3])-1)); g.rotation_euler=(.12,.10,.6); g.location=(0,0,.5); front(1.42,round(WID*.8),WID,1.05,.20); path=f'{OUT}/{int(p[2]):02d}'
    shoot(path+'.tmp.png'); os.rename(path+'.tmp.png',path+'.png')
