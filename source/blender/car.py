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

CP=mat('carpaint',(.3,.3,.32),.28,.5,coat=1);GL=mat('glass',(.004,.004,.008),.04,.7);HL=mat('headlight',(.8,.8,.8),.2,0,(1,.95,.85),6)
def sec(y,z,w,h,p,tw=0):return (y,z,w,h,p,0,tw)
loft([sec(-2.2,.72,.74,.16,5,.05),sec(-2.14,.68,.86,.27,5,.05),sec(-1.7,.66,.92,.32,5.5,.06),sec(-.9,.64,.92,.33,6,.08),sec(.3,.63,.91,.32,6,.08),sec(1.3,.6,.91,.28,5.5,.1),sec(1.95,.55,.86,.21,5,.1),sec(2.2,.5,.72,.14,4,.1)],CP,n=28)
loft([sec(-1.75,.95,.6,.04,4,.2),sec(-1.35,1.08,.7,.17,5,.32),sec(-.75,1.14,.73,.25,5,.38),sec(.1,1.14,.73,.25,5,.38),sec(.65,1.04,.7,.16,5,.3),sec(1.15,.9,.62,.05,4,.2)],GL,n=28)
loft([sec(-1.12,1.33,.5,.02,4),sec(-.75,1.38,.57,.028,5),sec(.1,1.375,.57,.028,5),sec(.42,1.31,.5,.02,4)],CP)
for s in(-1,1):
    tube([(s*.7,-1.72,.95),(s*.62,-1.3,1.2),(s*.56,-.8,1.375),(s*.56,.1,1.37),(s*.64,.6,1.17),(s*.7,1.2,.88)],.035,CP);tube([(s*.79,-.3,.93),(s*.6,-.28,1.36)],.03,BK)
    for y in(-1.38,1.4):
        lathe((s*.84,y,.345),[(-.1,.2),(-.115,.28),(-.09,.335),(0,.345),(.09,.335),(.115,.28),(.1,.2)],RB,56);lathe((s*.88,y,.345),[(-.02,0),(0,.05),(-.03*s,.19),(.03*s,.225),(.03*s,.21)],DM,40)
        for i in range(10):
            a=i/10*2*math.pi;box((s*.925,y+math.cos(a)*.115,.345+math.sin(a)*.115),(.02,.022,.18),MT,(a+math.pi/2,0,0),.004)
        lathe((s*.80,y,.36),[(-.12,.40),(.13,.40),(.13,.365),(-.12,.365)],BK,48)
    loft([(.55,.98,.07,.045,3,s*.98),(.62,.985,.1,.06,3,s*.98),(.7,.98,.07,.045,3,s*.98)],CP)
    box((s*.62,-2.185,.79),(.36,.03,.055),RL,(0,0,s*.10),.012);box((s*.62,-2.17,.72),(.34,.03,.03),BK,(0,0,s*.10),.008);box((s*.7,-2.18,.60),(.12,.03,.022),AM,(0,0,s*.12),.006)
    lathe((s*.48,-2.2,.37),[(0,.035),(-.03,.05),(.0,.055),(.12,.05)],MT,28,'y');box((s*.915,-.35,.80),(.012,.16,.025),MT,(0,0,0),.005)
    box((s*.93,-.35,.6),(.006,.008,.46),BK,(0,0,0),0);box((s*.93,.62,.6),(.006,.008,.46),BK,(0,0,0),0);box((s*.6,2.08,.62),(.3,.1,.07),HL,(0,0,-s*.25),.02)
box((0,-2.225,.79),(.9,.02,.014),RL,(0,0,0),.004);box((0,-2.13,.45),(1.5,.2,.17),BK,(0,0,0),.04)
for i in range(6):box((-.35+i*.14,-2.2,.37),(.012,.14,.11),DM,(0,0,0),.003)
box((0,-2.235,.62),(.42,.012,.12),PL,(0,0,0),.006);box((0,-2.215,.62),(.5,.02,.17),BK,(0,0,0),.012);box((0,-2.02,1.0),(1.3,.16,.025),CP,(-.12,0,0),.01)
tube([(-.45,-1.25,1.2),(0,-1.32,1.2),(.45,-1.25,1.2)],.006,BK);box((0,-.55,1.42),(.05,.16,.05),BK,(0,0,0),.015);box((0,.0,.33),(1.6,3.6,.08),BK,(0,0,0),.02)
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
