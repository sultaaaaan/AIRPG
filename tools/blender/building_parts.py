"""Run headless in Blender 4.2 LTS. Coordinates are metres, +Y towards street
in the helpers, mapped to Blender -Y and then glTF +Z. The pivot is floor centre.
"""
from pathlib import Path
from math import sin, cos, pi, sqrt, atan2
from random import Random
from contextlib import contextmanager
from mathutils import Vector, Matrix, Euler
import bpy

ROOT = Path(__file__).resolve().parents[2]
r = Random()
def begin(seed):
    r.seed(seed)
    parts.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0

wood='502921'
oak='855039'
honey='b47544'
ink='292128'
stone='afa08d'
cream='f4d59a'
lime='d6ad80'
brass='d69642'
gold='ffda76'
blue='23515a'
sea='347775'
red='912736'
wine='591b2a'
glass='fbaf4e'
slate='3f434e'
cloth=[red,'cf6e38','e2a443',blue,sea,'784568','637441',cream]
leaves=['38543c','59723f','819347','a5a44c']
parts={}
unit=Matrix.Identity(4)
transform=unit
section='Base'
def tint(c,f):
    if isinstance(c,str):
        c=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))
    return tuple(min(1.,f*v) for v in c)

@contextmanager
def place(p=(0,0,0),angle=0):
    global transform
    saved=transform
    transform=saved @ Matrix.Translation(p) @ Matrix.Rotation(angle,4,'Z')
    yield
    transform=saved

def mesh(points,polys,c,shade=True):
    vs,fs,cs=parts.setdefault(section,([],[],[]))
    i=len(vs)
    rgb=tint(c,r.uniform(.94,1.045))
    z0=min(p[2] for p in points)
    dz=max(.01,max(p[2] for p in points)-z0)
    for p in points:
        x,y,z=transform @ Vector(p)
        vs.append((x,-y,z))
        k=(.78+.24*(p[2]-z0)/dz) if shade else 1
        cs.extend((*tint(rgb,k),1))
    fs.extend([i+j for j in reversed(poly)] for poly in polys)

def loft(rings,c,closed=True,shade=True):
    n=len(rings[0])
    faces=[list(range(n))[::-1],list(range((len(rings)-1)*n,len(rings)*n))] if closed else []
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    mesh([p for ring in rings for p in ring],faces,c,shade)

def box(x,y,z,w,d,h,c,bevel=0,rot=None):
    a,b,t=w/2,d/2,h/2
    e=min(bevel,a*.6,b*.6,t*.6)
    rings=[]
    m=Euler(rot).to_matrix() if rot else None
    for u,zz in ([(e,-t),(0,-t+e),(0,t-e),(e,t)] if e else [(0,-t),(0,t)]):
        ring=[]
        for xx,yy in [(-a+u,-b+u),(a-u,-b+u),(a-u,b-u),(-a+u,b-u)]:
            v=m @ Vector((xx,yy,zz)) if m else (xx,yy,zz)
            ring.append((x+v[0],y+v[1],z+v[2]))
        rings.append(ring)
    loft(rings,c)

def rod(a,b,t,c,n=8,end=None):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()
    q=v.cross(Vector((0,0,1) if abs(v.z)<.99 else (1,0,0))).normalized()
    s=v.cross(q)
    loft([[p+(q*cos(2*pi*i/n)+s*sin(2*pi*i/n))*rad for i in range(n)]
          for p,rad in ((a,t),(b,t if end is None else end))],c)

def line(points,t,c,n=6):
    for a,b in zip(points,points[1:]):
        rod(a,b,t,c,n)

def bead(x,y,z,rad,c,ratio=1,n=7):
    loft([[(x+rad*cos(2*pi*i/n)*f,y+rad*sin(2*pi*i/n)*f,z+rad*v*ratio)
          for i in range(n)] for v,f in [(-.9,.45),(-.25,1),(.52,.87),(.93,.32)]],c)

def beam(x,y,z,u,v,h,t,c=wood):
    a,b=Vector((x,y,z)),Vector((u,v,h))
    mid=(a+b)/2
    box(*mid,t,t,(b-a).length,c,.016,(b-a).to_track_quat('Z','Y').to_euler())

def poly_xz(poly,y,d,c):
    # CCW in XZ, so the first ring is on the street side.
    loft([[(x,v,z) for x,z in poly] for v in [y+d*.5,y-d*.5]],c)

def arc(x,y,z,a,h,c,t=.075,n=12):
    line([(x+a*cos(pi*k/n),y,z+h*sin(pi*k/n)) for k in range(n+1)],t,c)

def crest(x,y,z,size):
    with place((x,y,z)):
        for s in (-1,1):
            line([(0,.04,.8*size),(s*.32*size,.04,.1*size),(0,.04,-.8*size)],size*.047,gold)
        rod((0,.045,-size*.35),(0,.045,size*.39),size*.12,brass)
        for k in range(5):
            rod((0,.045,(k-2)*size*.118),(0,.045,(k-2)*size*.118+.08*size),size*.145,gold)

def lantern(x,y,z,scale=1):
    global section
    saved=section
    rod((x,y,z+.28),(x,y,z+.56),.027,ink)
    for i in (-1,1):
        rod((x,y,z+i*.25),(x,y,z+i*.41),.255,ink,6,.066)
        rod((x,y,z+i*.225),(x,y,z+i*.275),.255,brass,6)
    section=saved+'Glow'
    rod((x,y,z-.24),(x,y,z+.24),.205,glass,6)
    section=saved
    for i in range(6):
        a=x+.20*cos(pi*i/3)
        b=y+.20*sin(pi*i/3)
        rod((a,b,z-.235),(a,b,z+.235),.021,ink,5)

def bouquet(x,y,z,rad=.28,count=14):
    for k in range(count):
        a=r.random()*2*pi
        u=x+rad*cos(a)*r.random()
        v=y+rad*sin(a)*r.random()
        h=z+rad*r.uniform(.1,1.12)
        bead(u,v,h,rad*r.uniform(.19,.42),r.choice(leaves),1.25,5)
        if k%3==0:
            bead(u,v,h+rad*.44,rad*.21,r.choice(['ffbe3d','fb7f67','f8d893','ae3744']),1,5)

def window(x,y,z,w=1.32,h=1.78,planter=False,shutters=True):
    global section
    with place((x,y,z)):
        a=w*.5
        ht=h-a*.7
        for edge in [-1,1]:
            box(edge*a,0,ht*.5,.12,.14,ht+.09,wood,.015)
        arc(0,.04,ht,a+.04,a*.71,wood,.114)
        old=section
        section=old+'Glass'
        # One two-sided sheet prevents doubling the tint at oblique angles.
        pane=[(-a,.074,0),(a,.074,0)]+[(a*cos(pi*i/12),.074,ht+a*.70*sin(pi*i/12)) for i in range(13)]
        mesh(pane,[tuple(reversed(range(len(pane))))],'c6e1ee',False)
        section=old
        for s in [-1,1]:
            box(s*a,.137,ht*.5,.095,.14,ht+.06,oak,.013)
            if shutters:
                for j in range(3):
                    box(s*(a+.14+j*.129),.03,ht*.52,.123,.16,ht-.05,blue,.016)
                for dz in [.24,ht-.18]:
                    box(s*(a+.26),.127,dz,.42,.075,.086,sea)
                beam(s*(a+.12),.125,.3,s*(a+.42),.125,ht-.25,.058,sea)
        arc(0,.13,ht,a,a*.70,oak,.062)
        box(0,.125,ht,w,.11,.095,wood)
        box(0,.13,ht*.5,.075,.115,ht,wood)
        for j in [-2,-1,0,1,2]:
            for s in (-1,1):
                off=j*.52
                lo=max(-a,(-ht*.5-off)/.99)
                hi=min(a,(ht*.5-off)/.99)
                if hi>lo:
                    rod((s*lo,.109,ht/2+off+.99*lo),(s*hi,.109,ht/2+off+.99*hi),.018,wood,4)
        for j in range(1,6):
            rod((0,.13,ht),(a*cos(j*pi/6),.13,ht+a*.7*sin(j*pi/6)),.024,wood,5)
        box(0,.075,-.065,w+.39,.48,.17,honey,.028)
        if planter:
            box(0,.32,-.155,w+.23,.41,.35,oak,.025)
            for s in [-1,1]:
                box(s*a*.83,.54,-.15,.09,.06,.38,ink)
            for j in range(5):
                bouquet((j-2)*w*.2,.34,.01,.22,10)

def pierced_wall(width,y,depth,base,top,openings,paint):
    # Keep the arch and its reveals aligned with the twelve segments of the frame.
    start=-width/2
    for x,z,w,h in sorted(openings):
        a=w*.5
        left=x-a
        if left>start:
            box((start+left)*.5,y,(top+base)*.5,left-start,depth,top-base,paint)
        box(x,y,(base+z)*.5,w,depth,z-base,paint)
        curve=[(x-a*cos(pi*k/12),z+h-a*.7+a*.7*sin(pi*k/12)) for k in range(13)]
        for l,rgt in zip(curve,curve[1:]):
            poly_xz([l,rgt,(rgt[0],top),(l[0],top)],y,depth,paint)
        start=x+a
    if start<width/2:
        box((width/2+start)*.5,y,(base+top)*.5,width/2-start,depth,top-base,paint)

def roof(half,depth,z,rise,palette,detail=True):
    # Main ridge runs along X. One course overlaps the next and casts its own shadow.
    pitch=atan2(rise,depth)
    sl=sqrt(depth**2+rise**2)
    count=round(sl/.415)
    for s in (-1,1):
        box(0,s*depth/2,z+rise/2-.075,half*2,sl,.22,wood,0,(-s*pitch,0,0))
        for j in range(count):
            v=(j+.5)/count
            num=round(half*2/.43)+j%2
            width=half*2/num
            for i in range(num):
                x=(i+.5)*width-half
                cy=s*depth*v
                cz=z+rise*(1-v)+.077+r.uniform(-.017,.017)
                k=width*.49
                tile=tint(r.choice(palette),r.uniform(.86,1.09))
                t=sl/count*.61
                pts=[(-k,-t),(k,-t),(k,t*.68),(.69*k,t),(-.69*k,t),(-k,t*.68)]
                m=Euler((-s*(pitch+.068),0,0)).to_matrix()
                loft([[m@Vector((a,b*s,h))+Vector((x,cy,cz)) for a,b in (pts if s==1 else pts[::-1])] for h in [-.045,.04]],tile,shade=False)
        box(0,s*depth,z-.12,2*half+.21,.28,.29,wood,.04)
        for x in [-half,half]:
            beam(x,s*depth,z,x,0,z+rise,.24,oak)
    for i in range(round(half*3.5)):
        a=half*2/round(half*3.5)
        rod((-half+i*a,0,z+rise+.09),(-half+(i+1)*a,0,z+rise+.09),.204,r.choice(palette),10,.174)
    for s in [-1,1]:
        with place((s*(half-.48),0,0),-s*pi/2):
            if detail:
                side=depth-.27
                edge=z+rise-(rise+.12)*.74/side
                for sign in [-1,1]:
                    pts=[(.74*sign,z-.12),(side*sign,z-.12),(.74*sign,edge)]
                    poly_xz(pts if sign>0 else pts[::-1],0,.22,lime)
                poly_xz([(-.74,edge),(.74,edge),(0,z+rise)],0,.22,lime)
                pierced_wall(1.48,0,.22,z-.12,edge,[(0,z+.42,1.24,1.65)],lime)
            else:
                poly_xz([(-depth+.27,z-.12),(depth-.27,z-.12),(0,z+rise)],0,.22,lime)
            box(0,.13,z,depth*2,.22,.26,wood)
            for j in range(-int(depth/1.16),int(depth/1.16)+1):
                x=j*1.12
                h=rise*(1-abs(x)/depth)
                if detail and j==0:
                    box(x,.13,z+(h+2.1)*.5,.15,.18,h-2.1,wood)
                else:
                    box(x,.13,z+h*.5,.15,.18,h,wood)
            if detail:
                window(0,.25,z+.42,1.24,1.65)
        if detail:
            rod((s*half,0,z+rise-.28),(s*half,0,z+rise+.65),.115,ink,8,.025)
            bead(s*half,0,z+rise+.47,.108,gold)

tiles=['8c3826','a4402d','b14f34','9e4228','80352b','a74832']
turq=['275058','236269','315565','346b6c','386468']
def table(x,y,w,d):
    box(x,y,.85,w,d,.14,oak,.03)
    box(x,y,.71,w-.11,d-.1,.16,wood,.02)
    for s in [-1,1]:
        for a in [-1,1]:
            u=x+s*(w*.5-.15)
            v=y+a*(d*.5-.15)
            rod((u,v,.08),(u,v,.76),.103,oak)
            for h in [.13,.59]:
                rod((u,v,h),(u,v,h+.069),.132,honey)

def pot(x,y,z,t):
    loft([[(x+cos(j*pi/6)*a*t,y+sin(j*pi/6)*a*t,z+h*t) for j in range(12)]
          for h,a in [(0,.6),(.34,.89),(1.12,.98),(1.49,.7),(1.62,.79)]],oak)
    for h,a in [(.42,.947),(1.23,.954),(1.56,.81)]:
        rod((x,y,z+h*t),(x,y,z+(h+.09)*t),t*a,brass,12)

def runner(x,y,z,w,length,c):
    box(x,y,z,w,length,.028,c)
    for s in [-1,1]:
        for f in [.083,.18]:
            box(x+s*(w/2-f),y,z+.021,.037,length,.017,brass)
            box(x,y+s*(length/2-f),z+.022,w,.037,.017,brass)
        for i in range(int(w/.085)):
            box(x-w/2+.04+i*.085,y+s*(length/2+.051),z,.043,.118,.02,cream)
    for i in range(3):
        v=y+(i-1)*length*.26
        size=min(w*.47,length*.18)
        for k,col in [(1,brass),(.83,blue),(.57,cream),(.36,c)]:
            box(x,v,z+.031+(1-k)*.015,size*k,size*k,.009,col,0,(0,0,pi/4))

def stool(x,y):
    rod((x,y,.54),(x,y,.65),.35,honey,10)
    for j in range(3):
        a=j*2*pi/3
        rod((x+.29*cos(a),y+.29*sin(a),.075),(x+.19*cos(a),y+.19*sin(a),.58),.05,oak)

def partition(x,y,w,h):
    box(x,y,h*.5,w,.15,h,lime)
    for a in [-1,1]:
        box(x+a*(w-.14)/2,y,h/2,.17,.22,h,wood,.02)
    for z in [.23,h]:
        box(x,y,z,w+.1,.21,.16,oak,.015)

def export(blend_name, glb_name):
    # One section per independently hidden element. Vertex pigments travel in COLOR_0.
    materials={}
    for name,(vertices,faces,colors) in parts.items():
        glow=name.endswith('Glow')
        pane=name.endswith('Glass')
        key='WindowGlass' if pane else ('Amber' if glow else 'Gouache')
        if key not in materials:
            mat=bpy.data.materials.new(key)
            mat.use_nodes=True
            nodes=mat.node_tree.nodes
            shader=nodes.get('Principled BSDF')
            shader.inputs['Roughness'].default_value=.86
            vc=nodes.new('ShaderNodeVertexColor')
            vc.layer_name='Pigment'
            mat.node_tree.links.new(vc.outputs[0],shader.inputs['Base Color'])
            if pane:
                shader.inputs['Alpha'].default_value=.16
                shader.inputs['Roughness'].default_value=.2
                mat.surface_render_method='BLENDED'
                mat.diffuse_color=(.58,.78,.88,.16)
                mat.show_transparent_back=False
            if glow:
                shader.inputs['Emission Color'].default_value=(1,.37,.065,1)
                shader.inputs['Emission Strength'].default_value=.55
            mat.use_backface_culling=False
            materials[key]=mat
        data=bpy.data.meshes.new(name)
        data.from_pydata(vertices,[],faces)
        data.update()
        data.materials.append(materials[key])
        layer=data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
        layer.data.foreach_set("color",colors)
        obj=bpy.data.objects.new(name,data)
        bpy.context.scene.collection.objects.link(obj)
        print(glb_name,name,len(faces))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.shading.color_type='VERTEX'
            space.shading.show_cavity=True
            space.overlay.show_overlays=False
            space.region_3d.view_location=(0,0,4.5)
            space.region_3d.view_rotation=Euler((1.22,0,-.38)).to_quaternion()
            space.region_3d.view_distance=27
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'docs/art/city'/blend_name),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets/models/world'/glb_name),
        export_format='GLB',export_yup=True,export_animations=False,export_cameras=False,
        export_vertex_color='MATERIAL',export_texcoords=False,export_normals=True)

