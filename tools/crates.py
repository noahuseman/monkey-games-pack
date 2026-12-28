"""The four themed crate chests.

Each is a base and a lid, so CrateProp.java can swing the lid, plus a whole
model for menus. The front faces north. Coordinates are written for the closed
chest; the lid is shifted onto its hinge on export.
"""
import io,json,random
from PIL import Image, ImageDraw

THEMES=['ember','glacier','grove','eclipse']
#        dark       wood       wood light trim       glow       metal
PALETTE=[('#2a0c12','#7c1f26','#a8362c','#ffab34','#fff2a0','#3d2a30'),
         ('#0b1b3c','#1f4f8f','#2f77b8','#8eeaff','#f4ffff','#40547a'),
         ('#10261d','#2f5d32','#487c3a','#b4e85a','#fbf6c0','#4a4032'),
         ('#140c28','#3d1c5e','#5c2c86','#e286ff','#fff4cc','#2c2546')]

PLANK,METAL,TRIM,GEM,DARK=range(5)
# Where each material sits in the 64x64 sheet, in 16 pixel tiles.
TILES={PLANK:(0,0),METAL:(1,0),TRIM:(2,0),GEM:(3,0),DARK:(0,1)}
FRAMES=16

def mix(a,b,k):
    return tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))

def rgb(h):
    return tuple(int(h[i:i+2],16) for i in (1,3,5))

def sheet(colours):
    dark,wood,light,trim,glow,metal=map(rgb,colours)
    noise=random.Random(7)
    im=Image.new('RGB',(64,64),dark)
    def fill(kind,pick):
        tx,ty=TILES[kind]
        for y in range(16):
            for x in range(16):
                im.putpixel((tx*16+x,ty*16+y),pick(x,y))
    def plank(x,y):
        if y%4==3: return mix(wood,dark,.75)
        board=y//4
        c=mix(wood,light,.55) if y%4==0 else wood
        if (x+board*5)%16==0: return mix(wood,dark,.6)
        grain=noise.random()
        if grain<.14: return mix(c,dark,.3)
        if grain>.9: return mix(c,light,.7)
        return c
    def iron(x,y):
        c=mix(metal,(255,255,255),.22 if y%8==0 else 0)
        if x%5==2 and y%5==2: return mix(metal,(255,255,255),.6)
        if x%5==3 and y%5==3: return mix(metal,(0,0,0),.5)
        return mix(c,(0,0,0),.25*noise.random())
    def gold(x,y):
        if y%4==0: return mix(trim,glow,.75)
        if y%4==3: return mix(trim,dark,.4)
        return mix(trim,dark,.12*noise.random())
    def gem(x,y):
        d=(abs(x%6-2.5)+abs(y%6-2.5))/5
        return mix(glow,trim,min(1,d*1.3))
    fill(PLANK,plank); fill(METAL,iron); fill(TRIM,gold); fill(GEM,gem)
    fill(DARK,lambda x,y:mix(dark,wood,.18*noise.random()))
    return im

def animated(im):
    """A glint that sweeps the metalwork and gems, then rests. The wood stays put."""
    strip=Image.new('RGB',(64,64*FRAMES))
    for f in range(FRAMES):
        frame=im.copy()
        for kind in (TRIM,GEM,METAL):
            tx,ty=TILES[kind]
            for y in range(16):
                for x in range(16):
                    gap=abs((x+y)-(f*3-4))
                    if f<12 and gap<=2:
                        at=(tx*16+x,ty*16+y)
                        k=(.55,.35,.18)[gap]*(.5 if kind==METAL else 1)
                        frame.putpixel(at,mix(frame.getpixel(at),(255,255,255),k))
        strip.paste(frame,(0,64*f))
    return strip

def cube(x1,y1,z1,x2,y2,z2,kind):
    return dict(lo=[x1,y1,z1],hi=[x2,y2,z2],kind=kind)

def pair(x1,y1,z1,x2,y2,z2,kind):
    """A part and its mirror image on the other side of the chest."""
    return [cube(x1,y1,z1,x2,y2,z2,kind),cube(16-x2,y1,z1,16-x1,y2,z2,kind)]

def design(theme):
    base,lid=[],[]
    # Claw feet and a stepped plinth.
    for z1,z2 in ((1.2,4),(12,14.8)):
        base+=pair(.4,0,z1,3.2,1.6,z2,METAL)
        base+=pair(.8,1.6,z1+.4,2.8,2.4,z2-.4,TRIM)
    base.append(cube(1.4,1.4,2.4,14.6,3,13.6,DARK))
    # The body: planks, framed by corner posts and two straps.
    base.append(cube(1.6,3,2.6,14.4,8,13.4,PLANK))
    for z1,z2 in ((1.8,3.8),(12.2,14.2)):
        base+=pair(.8,2.4,z1,2.8,8.2,z2,METAL)
        for y in (3.4,6.4):
            base+=pair(.5,y,z1+.6,1.2,y+.9,z2-.6,TRIM)
    base+=pair(3.6,2.6,2.1,5,8.2,13.9,METAL)
    for y in (3.6,6.2):
        base+=pair(3.9,y,1.8,4.7,y+.8,14.2,TRIM)
    # Rim under the lid.
    base.append(cube(1,8,2,15,9,14,TRIM))
    # Ring handles on both ends.
    base+=pair(.6,5.6,5.6,1.8,7,6.6,TRIM)
    base+=pair(.6,5.6,9.4,1.8,7,10.4,TRIM)
    base+=pair(.2,4.4,5.8,1,5.4,10.2,TRIM)
    base+=pair(.2,5.4,5.8,1,6,6.4,TRIM)
    base+=pair(.2,5.4,9.6,1,6,10.2,TRIM)
    # Lock plate with a keyhole.
    base.append(cube(5.8,3.6,1.6,10.2,8,2.8,TRIM))
    base.append(cube(6.4,4.2,1.2,9.6,7.4,1.8,METAL))
    base.append(cube(7.5,5.4,.9,8.5,6.6,1.4,DARK))
    base.append(cube(7.7,4.5,.9,8.3,5.6,1.4,DARK))

    # A rounded lid in four tiers, with the straps carried over each.
    lid.append(cube(.9,9,1.9,15.1,10.2,14.1,METAL))
    tiers=[(1.4,10.2,2.4,14.6,11.8,13.6),(1.8,11.8,3.3,14.2,13,12.7),(2.4,13,4.6,13.6,14,11.4)]
    for x1,y1,z1,x2,y2,z2 in tiers:
        lid.append(cube(x1,y1,z1,x2,y2,z2,PLANK))
        lid+=pair(3.6,y1,z1-.45,5,y2+.4,z2+.45,METAL)
        lid+=pair(x1-.35,y1,z1-.35,x1+1,y2+.25,z1+1,TRIM)
        lid+=pair(x1-.35,y1,z2-1,x1+1,y2+.25,z2+.35,TRIM)
    # The hasp hanging over the lock.
    lid.append(cube(6.8,9.2,1.1,9.2,10.8,2.2,TRIM))
    lid.append(cube(7.2,7.6,.5,8.8,9.6,1.2,TRIM))
    lid.append(cube(7.5,7.9,.2,8.5,8.9,.7,GEM))
    lid+=CRESTS[theme]()
    return base,lid

def ember():
    out=[]
    # Curling horns and a three tongued flame.
    for x,y,z,w,h in ((1.6,13,6.4,2,1.8),(.8,14.4,6.6,1.6,1.8),(.6,15.8,6.9,1.1,1.7)):
        out+=pair(x,y,z,x+w,y+h,z+w,TRIM)
    out+=pair(.8,17.2,7.1,1.4,18.4,7.7,GEM)
    out.append(cube(6.2,14,6.6,9.8,15.2,9.4,TRIM))
    out.append(cube(7,15.2,7,9,17,9,GEM))
    out.append(cube(7.5,17,7.5,8.5,18.6,8.5,GEM))
    out+=pair(6.2,15.2,7.3,7,16.4,8.7,TRIM)
    return out

def glacier():
    out=[]
    # A crystal cluster, leaning out in steps.
    out.append(cube(6.6,14,6.6,9.4,17,9.4,GEM))
    out.append(cube(7.3,17,7.3,8.7,19,8.7,GEM))
    out+=pair(4.8,14,7,6.6,15.8,8.8,TRIM)
    out+=pair(5.2,15.8,7.4,6.2,17.2,8.4,GEM)
    for z in (3.2,11.2):
        out+=pair(1.6,13,z,3.2,15,z+1.6,GEM)
        out+=pair(2,15,z+.4,2.8,16.4,z+1.2,TRIM)
    # Icicles under the rim.
    for x,drop in ((2.2,1.6),(5.6,.9),(10,1.3),(12.8,2)):
        out.append(cube(x,9-drop,1.4,x+.8,9.2,2.1,GEM))
    return out

def grove():
    out=[]
    # A sprouting sapling with two broad leaves.
    out.append(cube(7.4,14,7.4,8.6,17,8.6,METAL))
    out+=pair(3.6,15.6,6.4,7.4,16.4,9.6,TRIM)
    out+=pair(2.6,16.4,7,5,17,9,GEM)
    out.append(cube(6.6,17,6.6,9.4,18.2,9.4,TRIM))
    # Vines trailing off the lid, and two toadstools on top.
    for x,drop in ((2,3),(5.6,1.4),(11.4,2.2),(13,4)):
        out.append(cube(x,10.2-drop,1.3,x+.7,10.6,2,TRIM))
        out.append(cube(x-.3,9.6-drop,1,x+1,10.4-drop,2.3,GEM))
    for x,z in ((2.6,9.6),(11.6,4.8)):
        out.append(cube(x+.6,13,z+.6,x+1.2,14.6,z+1.2,GEM))
        out.append(cube(x,14.6,z,x+1.8,15.5,z+1.8,TRIM))
    return out

def eclipse():
    out=[]
    # A floating crescent with an orb in its curve, and four obelisks.
    for x1,y1,x2,y2 in ((6,15,10,16.2),(4.8,16.2,6.4,17.4),(4.2,17.4,5.4,19.6),
                        (4.8,19.6,6.4,20.8),(6,20.8,9,22)):
        out.append(cube(x1,y1,7.4,x2,y2,8.6,TRIM))
    out.append(cube(7.4,17.4,7,9.8,19.8,9,GEM))
    for z in (3,11.6):
        out+=pair(1.4,13,z,2.8,15.6,z+1.4,DARK)
        out+=pair(1.7,16.2,z+.3,2.5,17,z+1.1,GEM)
    return out

CRESTS=[ember,glacier,grove,eclipse]

# Face: axis, whether it is the high side.
FACES=dict(west=(0,False),east=(0,True),down=(1,False),up=(1,True),
           north=(2,False),south=(2,True))

def separate(parts,gap=.04):
    """No two faces pointing the same way may share a plane, or they flicker.

    Later parts are the decorations, so they are the ones nudged outward.
    """
    for i,part in enumerate(parts):
        for axis,high in FACES.values():
            side='hi' if high else 'lo'
            others=[a for a in range(3) if a!=axis]
            def clash():
                return any(abs(o[side][axis]-part[side][axis])<gap*.9 and
                           all(min(o['hi'][a],part['hi'][a])-max(o['lo'][a],part['lo'][a])>1e-3
                               for a in others) for o in parts[:i])
            while clash():
                part[side][axis]=round(part[side][axis]+(gap if high else -gap),3)

def element(part):
    (x1,y1,z1),(x2,y2,z2)=part['lo'],part['hi']
    tx,ty=TILES[part['kind']]
    size=dict(north=(x2-x1,y2-y1),south=(x2-x1,y2-y1),west=(z2-z1,y2-y1),
              east=(z2-z1,y2-y1),up=(x2-x1,z2-z1),down=(x2-x1,z2-z1))
    # One sheet pixel per model unit, so the grain matches on every part.
    faces={name:dict(uv=[tx*4,ty*4,round(tx*4+min(w,16)/4,3),round(ty*4+min(h,16)/4,3)],
                     texture='#skin') for name,(w,h) in size.items()}
    return {'from':part['lo'],'to':part['hi'],'faces':faces}

def build(files):
    def write(path,obj):
        files['assets/guild/'+path+'.json']=json.dumps(obj,separators=(',',':')).encode()
    for index,(theme,colours) in enumerate(zip(THEMES,PALETTE)):
        texture='guild:item/crate_'+theme
        b=io.BytesIO(); animated(sheet(colours)).save(b,'PNG')
        files[f'assets/guild/textures/item/crate_{theme}.png']=b.getvalue()
        files[f'assets/guild/textures/item/crate_{theme}.png.mcmeta']=json.dumps({'animation':{
            'frametime':2,'frames':[dict(index=f,time=30 if f==FRAMES-1 else 2)
                                    for f in range(FRAMES)]}}).encode()
        base,lid=design(index)
        separate(base+lid)
        def export(name,parts,scale,lift):
            write('models/item/'+name,dict(textures=dict(skin=texture,particle=texture),
                elements=[element(p) for p in parts],
                display=dict(gui=dict(rotation=[23,145,0],translation=[0,lift,0],scale=[scale]*3))))
            write('items/'+name,dict(model=dict(type='minecraft:model',model='guild:item/'+name)))
        export('crate/'+theme,base+lid,.6,-1.5)
        export('crate/'+theme+'_base',base,.78,0)
        hinged=[dict(p,lo=[p['lo'][0],round(p['lo'][1]-1,3),round(p['lo'][2]-6,3)],
                       hi=[p['hi'][0],round(p['hi'][1]-1,3),round(p['hi'][2]-6,3)]) for p in lid]
        export('crate/'+theme+'_lid',hinged,.78,0)
