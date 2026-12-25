import bpy,math,sys,random
from mathutils import Vector as Ve
out,pv=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(4)
def mat(n,c,r=.4,m=0.,e=None,es=0,coat=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.08
    if e:b.inputs['Emission Color'].default_value=(*e,1);b.inputs['Emission Strength'].default_value=es
    return x
PA=mat('paint',(.75,.13,.012),.32,.25,coat=1);BK=mat('black',(.012,.012,.015),.38,.1);MT=mat('metal',(.42,.42,.45),.28,1);DM=mat('darkmetal',(.07,.07,.08),.38,.9);RB=mat('rubber',(.012,.012,.012),.72);LE=mat('leather',(.02,.019,.022),.42);HE=mat('helmet',(.6,.6,.62),.18,.1,coat=1);VI=mat('visor',(.005,.005,.01),.05,.6);RL=mat('taillight',(.5,.01,.01),.3,0,(1,.03,.02),14);CY=mat('ring',(.02,.3,.4),.3,0,(.05,.75,1),7);AM=mat('amber',(.5,.2,.01),.3,0,(1,.32,.03),5);PL=mat('plate',(.75,.75,.7),.5);CA=mat('canvas',(.035,.04,.045),.85);WH=mat('white',(.7,.7,.7),.4)
def fin(o,m,bev=0,sub=0,sm=True):
    o.data.materials.append(m);bpy.context.view_layer.objects.active=o
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3;q.limit_method='ANGLE';q.harden_normals=False
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    for p in o.data.polygons:p.use_smooth=sm
    if bev and not sub:q=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def new(n,v,f):
    m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);o=bpy.data.objects.new(n,m);sc.collection.objects.link(o);return o
def box(c,s,m,rot=(0,0,0),bev=.008,mir=False):
    x,y,z=[q/2 for q in s];o=new('b',[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o.location=c;o.rotation_euler=rot;fin(o,m,bev)
    if mir:box((-c[0],c[1],c[2]),s,m,(rot[0],-rot[1],-rot[2]),bev)
    return o
def lathe(c,prof,m,n=64,ax='x'):
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=i/n*2*math.pi
        for (h,r) in prof:v.append((h,r*math.cos(a),r*math.sin(a)) if ax=='x' else (r*math.cos(a),h,r*math.sin(a)))
    for i in range(n):
        for j in range(k-1):f.append((i*k+j,i*k+j+1,(i+1)%n*k+j+1,(i+1)%n*k+j))
    o=new('l',v,f);o.location=c;fin(o,m);q=o.modifiers.new('e','EDGE_SPLIT');q.split_angle=.7;return o
def tube(p,r,m,mir=False,res=12):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;s=cu.splines.new('NURBS');s.points.add(len(p)-1);s.order_u=min(4,len(p));s.use_endpoint_u=True;s.resolution_u=res;cu.use_fill_caps=True
    for i,q in enumerate(p):s.points[i].co=(*q,1)
    o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);cu.materials.append(m)
    if mir:tube([(-x,y,z) for x,y,z in p],r,m,False,res)
def loft(S,m,n=20,sub=2,cap=True):
    # section: y, zc, halfwidth, halfheight, power, xoffset
    v=[];f=[]
    for s in S:
        y,z,w,h,p=s[:5];xo=s[5] if len(s)>5 else 0;tw=s[6] if len(s)>6 else 0
        for i in range(n):
            a=i/n*2*math.pi;c,q=math.cos(a),math.sin(a);X=w*math.copysign(abs(c)**(2/p),c);Z=h*math.copysign(abs(q)**(2/p),q);X*=1-tw*(q)*.5;v.append((X+xo,y,z+Z))
    for j in range(len(S)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    if cap:f.append(tuple(range(n)));f.append(tuple((len(S)-1)*n+i for i in reversed(range(n))))
    o=new('lo',v,f);fin(o,m,0,sub);return o
def lom(S,m,**k):
    loft(S,m,**k);loft([(*s[:5],-s[5],*(s[6:])) for s in S],m,**k)
def wheel(y,z,R,w):
    lathe((0,y,z),[(-w*.42,R*.66),(-w*.5,R*.78),(-w*.47,R*.9),(-w*.3,R*.975),(0,R),(w*.3,R*.975),(w*.47,R*.9),(w*.5,R*.78),(w*.42,R*.66)],RB,96)
    for i in range(46):
        a=i/46*2*math.pi
        for s in(-1,1):box((s*w*.22,y+math.cos(a)*R*.976,z+math.sin(a)*R*.976),(w*.34,.016,.004),BK,(a+math.pi/2,0,s*.55),0)
    lathe((0,y,z),[(-w*.42,R*.67),(-w*.44,R*.62),(-w*.3,R*.56),(0,R*.53),(w*.3,R*.56),(w*.44,R*.62),(w*.42,R*.67)],DM,72)
    for s in(-1,1):
        lathe((s*w*.45,y,z),[(-.004,R*.645),(.005*s,R*.655),(.004,R*.625),(-.004,R*.62)],CY,72)
        lathe((s*w*.34,y,z),[(0,R*.5),(.01*s,R*.5),(.01*s,R*.32),(0,R*.32)],MT,64)
        for i in range(7):
            a=i/7*2*math.pi;box((s*w*.2,y+math.cos(a)*R*.33,z+math.sin(a)*R*.33),(.03,.045,R*.5),DM,(a+math.pi/2+.0,0,0),.008)
    lathe((0,y,z),[(-w*.55,.0),(-w*.55,.04),(-w*.3,.055),(w*.3,.055),(w*.55,.04),(w*.55,0)],MT,32)
wheel(-.8,.35,.35,.27);wheel(.88,.33,.33,.18)
# frame, swingarm, suspension, engine
box((.2,-.5,.4),(.05,.72,.1),DM,(-.1,0,0),.015,True);box((0,-.22,.5),(.4,.12,.2),DM,(0,0,0),.02);tube([(.19,-.8,.35),(.25,-.8,.35)],.03,MT,True)
for i in range(9):lathe((0,-.4+i*.021,.58+i*.022),[(-.008,.05),(0,.058),(.008,.05)],AM if i%9==4 else MT,20,'y')
box((0,.12,.45),(.38,.5,.36),DM,(0,0,0),.04)
for i in range(7):box((0,.14,.38+i*.035),(.44,.36,.012),MT,(0,0,0),.003)
lom([(-.1,.4,.05,.09,2.5,.2),(.12,.42,.06,.11,2.5,.21),(.3,.42,.04,.08,2.5,.19)],MT)
# exhausts, high under the tail, heat glow inside
for s in(-1,1):
    lathe((s*.17,-1.02,.72),[(-.02,.05),(-.025,.062),(0,.066),(.1,.064),(.36,.05),(.5,.035)],MT,40,'y');lathe((s*.17,-1.0,.72),[(0,0),(0,.04)],BK,32,'y');lathe((s*.17,-1.004,.72),[(0,.041),(0,.049)],AM,40,'y');lathe((s*.17,-.92,.72),[(0,.068),(.02,.071),(.04,.068)],DM,40,'y')
    tube([(s*.17,-.55,.7),(s*.2,-.3,.6),(s*.24,0,.36),(s*.2,.25,.3)],.032,MT)
# bodywork
loft([(-1.16,1.0,.045,.018,2.6),(-1.12,1.0,.12,.04,2.8),(-.98,.965,.16,.062,3),(-.75,.92,.175,.075,3),(-.5,.87,.16,.075,3),(-.3,.84,.13,.06,3)],PA)
lom([(-1.1,.93,.02,.03,2.6,.135),(-.9,.86,.035,.06,2.6,.17),(-.55,.78,.045,.09,2.6,.19),(-.25,.7,.04,.09,2.6,.19)],BK)
loft([(-.66,.985,.1,.02,2.6),(-.55,.985,.15,.035,2.6),(-.3,.93,.155,.05,2.6),(-.1,.92,.1,.05,2.6)],LE)
loft([(-.12,.93,.09,.06,2.4),(.0,.97,.16,.12,2.4),(.22,.99,.2,.15,2.5),(.42,.96,.17,.13,2.5),(.52,.92,.1,.08,2.4)],PA)
lom([(-.02,.7,.02,.12,2.4,.2),(.2,.68,.04,.26,2.6,.235),(.5,.7,.05,.29,2.6,.24),(.8,.78,.045,.22,2.6,.2),(1.02,.86,.02,.1,2.4,.12)],PA)
lom([(.0,.4,.02,.06,2.4,.18),(.25,.33,.03,.1,2.6,.2),(.55,.36,.035,.12,2.6,.18),(.75,.42,.02,.06,2.4,.13)],BK)
loft([(.55,1.02,.2,.05,2.6),(.75,1.0,.21,.1,2.6),(.98,.93,.15,.1,2.4),(1.12,.88,.05,.04,2.2)],PA)
loft([(.5,1.2,.12,.012,2.4),(.62,1.16,.15,.03,2.4),(.8,1.08,.14,.04,2.4)],VI)
lom([(.7,.48,.03,.03,2.4,.12),(.88,.68,.05,.02,2.4,.06)],BK)
loft([(-1.12,.73,.03,.008,3),(-.95,.75,.13,.012,3),(-.7,.745,.13,.012,3),(-.5,.7,.1,.012,3)],BK)
# tail light: one wide split strip, signals, plate
for s in(-1,1):
    box((s*.075,-1.135,1.0),(.115,.02,.018),RL,(0,0,s*-.22),.004);box((s*.1,-1.105,.968),(.09,.02,.009),RL,(0,0,s*-.25),.003);tube([(s*.1,-1.0,.86),(s*.2,-1.05,.86)],.008,BK);box((s*.225,-1.05,.86),(.06,.03,.022),AM,(0,0,0),.006)
box((0,-1.12,.86),(.02,.12,.18),BK,(.45,0,0),.005);box((0,-1.175,.8),(.19,.008,.125),PL,(.28,0,0),.004)
t=bpy.data.curves.new('tx','FONT');t.body='AIQ 56';t.size=.058;t.align_x='CENTER';t.align_y='CENTER';t.extrude=.001;o=bpy.data.objects.new('tx',t);sc.collection.objects.link(o);o.location=(0,-1.183,.802);o.rotation_euler=(math.pi/2+.28,0,0);t.materials.append(BK)
# bars, mirrors, forks, pegs, cables
tube([(.12,.5,1.06),(.24,.47,1.08),(.37,.4,1.05)],.013,DM,True);tube([(.29,.44,1.066),(.38,.39,1.047)],.02,RB,True);tube([(.2,.62,1.1),(.3,.62,1.18),(.36,.6,1.24)],.008,BK,True)
lom([(.57,1.26,.05,.028,3,.4),(.6,1.26,.06,.036,3,.4),(.64,1.26,.03,.02,3,.4)],BK);box((.4,.562,1.26),(.095,.004,.05),MT,(0,0,-.1),.002,True)
tube([(.11,.62,1.0),(.11,.88,.33)],.027,MT,True);tube([(.2,-.25,.42),(.31,-.27,.42)],.014,MT,True)
for k in range(5):tube([(.1+.02*k,.52,1.02),(.12,.58+.02*k,.9),(.15,.5,.75),(.16,.3,.6-.02*k)],.006,BK,k%2==0)
# rider: union of soft forms, voxel remesh, cloth folds
def body(L,m,vox,sm,disp,name):
    obs=[]
    for a,b,r1,r2 in L:
        a,b=Ve(a),Ve(b);n=max(3,int((b-a).length/.025));
        for i in range(n+1):
            k=i/n;bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=r1+(r2-r1)*k,location=a.lerp(b,k));obs.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT')
    for q in obs:q.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=vox;q=o.modifiers.new('s','SMOOTH');q.factor=.5;q.iterations=sm
    if disp:
        for sc_,st,tp in((.09,disp,'CLOUDS'),(.04,disp*.4,'CLOUDS')):
            try:t=bpy.data.textures.new('t',tp)
            except TypeError:t=bpy.data.textures.new('t','CLOUDS')
            t.noise_scale=sc_
            q=o.modifiers.new('d','DISPLACE');q.texture=t;q.strength=st;q.mid_level=.5;q.texture_coords='LOCAL'
        q=o.modifiers.new('s2','SMOOTH');q.factor=.5;q.iterations=5
    return fin(o,m)
J=[((0,-.42,1.06),(0,-.2,1.2),.135,.15),((0,-.2,1.2),(0,.08,1.36),.15,.165),((-.1,-.05,1.31),(.1,-.05,1.31),.13,.13),((-.17,.1,1.39),(.17,.1,1.39),.092,.092),((0,.12,1.42),(0,.2,1.48),.07,.065)]
for s in(-1,1):J+=[((s*.18,.1,1.39),(s*.33,.22,1.2),.078,.06),((s*.33,.22,1.2),(s*.335,.4,1.07),.058,.042)]
body(J,LE,.011,9,.011,'jacket')
L=[]
for s in(-1,1):L+=[((s*.08,-.42,1.02),(s*.15,-.3,.99),.125,.12),((s*.15,-.3,.99),(s*.27,.1,.83),.11,.075),((s*.27,.1,.83),(s*.255,-.2,.52),.072,.05)]
body(L,BK,.011,9,.009,'legs')
F=[]
for s in(-1,1):F+=[((s*.255,-.2,.54),(s*.26,-.24,.44),.056,.052),((s*.26,-.26,.42),(s*.265,-.08,.4),.047,.04)]
body(F,RB,.01,4,.004,'boots')
G=[]
for s in(-1,1):G+=[((s*.335,.38,1.08),(s*.335,.43,1.06),.046,.046),((s*.31,.45,1.05),(s*.37,.42,1.04),.032,.03)]
body(G,LE,.008,4,.004,'gloves')
loft([(.1,1.55,.05,.07,2.2),(.13,1.565,.105,.115,2.2),(.21,1.58,.132,.142,2.2),(.31,1.57,.13,.14,2.2),(.4,1.54,.105,.11,2.2),(.45,1.52,.05,.06,2.2)],HE,n=28);loft([(.3,1.59,.134,.06,2.4),(.38,1.575,.122,.062,2.4),(.44,1.55,.08,.045,2.4)],VI,n=28)
loft([(.12,1.58,.018,.108,2.4),(.2,1.59,.03,.136,2.4),(.31,1.58,.03,.134,2.4),(.38,1.56,.02,.115,2.4)],PA,n=20);box((0,.085,1.56),(.09,.012,.012),RL,(0,0,0),.004);box((0,.13,1.47),(.2,.05,.03),BK,(0,0,0),.012)
# backpack lying on the leaning back
bk=(-.52,0,0)
def BP(c,s,m,b=.02):
    y,z=c[1],c[2];a=.56;return box((c[0],-.13+y*math.cos(a)-z*math.sin(a),1.43+y*math.sin(a)+z*math.cos(a)),s,m,(a,0,0),b)
BP((0,0,.03),(.27,.4,.12),CA,.045);BP((0,-.05,.105),(.2,.22,.05),CA,.022);BP((0,.1,.1),(.24,.02,.012),BK,.004);BP((0,-.05,.135),(.12,.012,.006),CY,.002)
for s in(-1,1):BP((s*.1,.03,.095),(.022,.38,.012),BK,.004);BP((s*.146,-.05,.03),(.03,.2,.08),CA,.014)

box((0,-1.172,1.004),(.25,.014,.02),RL,(0,0,0),.005)
for sx in(-1,1):
    for (y,z) in((-.9,.845),(-.6,.79),(-.35,.72)):lathe((sx*.215,y,z),[(0,0),(0,.011),(.006*sx,.009),(.006*sx,0)],MT,14)
    box((sx*.168,-.72,.955),(.012,.34,.02),WH,(0,sx*.5,0),.003);box((sx*.172,-.72,.925),(.012,.3,.008),BK,(0,sx*.3,0),.002)
    box((sx*.13,-.62,.905),(.02,.004,.13),BK,(0,0,0),0)
    tube([(sx*.12,-.55,.62),(sx*.17,-.75,.55),(sx*.13,-.8,.42)],.008,BK)
box((0,-.86,1.001),(.075,.2,.004),BK,(.04,0,0),.001)
# preview
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=sc.objects[0]
for o in list(sc.objects):
    if o.type in('CURVE','FONT'):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
        for p in bpy.context.object.data.polygons:p.use_smooth=True
bpy.ops.object.select_all(action='DESELECT');by={}
for o in list(sc.objects):
    bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.convert(target='MESH')
for o in list(sc.objects):by.setdefault(o.data.materials[0].name,[]).append(o)
for k,os in by.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in os:o.select_set(True)
    bpy.context.view_layer.objects.active=os[0]
    if len(os)>1:bpy.ops.object.join()
    bpy.context.object.name='bike_'+k
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_apply=True)
print('TRIS',sum(len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons) for o in sc.objects))
