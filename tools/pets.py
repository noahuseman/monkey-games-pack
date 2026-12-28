"""The club's own monkeys, the things they wear, the spawn banana and the season trim.

Monkeys are built in a 16 unit cube with their feet on y=0 and their face to the
north, which is the way an item display points.
"""
import io,json,random
from PIL import Image, ImageDraw
from crates import mix,rgb,separate

FUR,DEEP,SKIN,INNER,EYE,GLINT,NOSE,RED,GREEN,GOLD,GEM,LENS,YELLOW,PEEL,STEM,SPOT=range(16)

def cube(x1,y1,z1,x2,y2,z2,kind):
    return dict(lo=[x1,y1,z1],hi=[x2,y2,z2],kind=kind)

def pair(x1,y1,z1,x2,y2,z2,kind):
    return [cube(x1,y1,z1,x2,y2,z2,kind),cube(16-x2,y1,z1,16-x1,y2,z2,kind)]

#        fur        shadow     face       inner ear
COATS={'brown':('#8a5a36','#5e3a22','#f0c9a0','#e59a86'),
       'snow':('#e8eef6','#b3c0d4','#ffe3d6','#f6a6b4'),
       'shadow':('#3a3352','#221e36','#b9a9d9','#8d5fc4'),
       'golden':('#f2b72c','#b77a14','#fff1b8','#ffcf7a'),
       'banana':('#ffdd3d','#d9a81c','#fff6c4','#ffc36b')}

def sheet(coat,seed=5):
    fur,deep,skin,inner=map(rgb,coat)
    noise=random.Random(seed)
    im=Image.new('RGB',(64,64),fur)
    def fill(kind,base,rough=0.0,light=None,dark=None):
        tx,ty=kind%4,kind//4
        for y in range(16):
            for x in range(16):
                c=base
                r=noise.random()
                if light and r<rough: c=light
                elif dark and r>1-rough: c=dark
                im.putpixel((tx*16+x,ty*16+y),c)
    white=(255,255,255)
    fill(FUR,fur,.16,mix(fur,white,.18),mix(fur,deep,.55))
    fill(DEEP,deep,.14,mix(deep,fur,.5),mix(deep,(0,0,0),.2))
    fill(SKIN,skin,.05,mix(skin,white,.3),mix(skin,deep,.12))
    fill(INNER,inner,.08,mix(inner,white,.2),None)
    fill(EYE,(24,18,30)); fill(GLINT,white); fill(NOSE,mix(deep,(0,0,0),.35))
    fill(RED,(205,52,62),.18,(235,98,92),(150,30,48))
    fill(GREEN,(62,126,66),.18,(104,170,84),(38,84,50))
    fill(GOLD,(250,196,52),.14,(255,240,160),(176,118,22))
    fill(GEM,(92,222,255),.2,(230,252,255),(40,128,200))
    fill(LENS,(22,24,40),.04,(120,150,205),None)
    fill(YELLOW,(255,218,48),.1,(255,240,140),(224,170,26))
    fill(PEEL,(255,243,190),.08,(255,252,226),(236,214,140))
    fill(STEM,(104,72,30),.2,(146,108,44),(66,44,18))
    fill(SPOT,(150,100,32))
    return im

def shimmer(im,frames=12):
    """A light crossing the fur now and then, for the golden coat."""
    strip=Image.new('RGB',(64,64*frames))
    for f in range(frames):
        frame=im.copy()
        for kind in (FUR,DEEP,SKIN):
            tx,ty=kind%4,kind//4
            for y in range(16):
                for x in range(16):
                    gap=abs((x+y)-(f*5-4))
                    if f<8 and gap<=2:
                        at=(tx*16+x,ty*16+y)
                        frame.putpixel(at,mix(frame.getpixel(at),(255,255,255),(.7,.45,.2)[gap]))
        strip.paste(frame,(0,64*f))
    return strip

def element(part):
    (x1,y1,z1),(x2,y2,z2)=part['lo'],part['hi']
    tx,ty=part['kind']%4,part['kind']//4
    size=dict(north=(x2-x1,y2-y1),south=(x2-x1,y2-y1),west=(z2-z1,y2-y1),
              east=(z2-z1,y2-y1),up=(x2-x1,z2-z1),down=(x2-x1,z2-z1))
    faces={n:dict(uv=[tx*4,ty*4,round(tx*4+min(w,16)/4,3),round(ty*4+min(h,16)/4,3)],texture='#skin')
           for n,(w,h) in size.items()}
    return {'from':part['lo'],'to':part['hi'],'faces':faces}

def monkey(pose=1,blink=False):
    """Pose 1 is at rest; 0 and 2 swing the tail to either side and breathe."""
    sway=(-.9,0,.9)[pose]
    p=[]
    p+=pair(4.8,0,5.4,7.2,1.6,10,DEEP)                 # feet
    p+=pair(5.1,0,4.8,6.9,.9,5.6,SKIN)                 # toes
    p.append(cube(5,1.4,6,11,7.2,11,FUR))              # body
    p.append(cube(6,2,5.6,10,6,6.2,SKIN))              # belly
    p+=pair(3.5,2.6,6.8,5.2,6.8,9,FUR)                 # arms
    p+=pair(3.4,1.6,6.6,5.1,2.8,8.8,SKIN)              # hands
    p.append(cube(3.4,7,4,12.6,14,11.6,FUR))           # head
    p.append(cube(4.4,7.6,3.6,11.6,11.6,4.2,SKIN))     # face
    p+=pair(5,11.4,3.6,7.6,12.6,4.2,SKIN)              # brow, a heart shaped face
    p.append(cube(5.8,7.4,3,10.2,9.6,3.9,SKIN))        # muzzle
    if blink:
        p+=pair(5.5,10.4,3.2,6.9,11.4,3.7,SKIN)         # lids
        p+=pair(5.5,9.9,3.2,6.9,10.4,3.7,NOSE)
    else:
        p+=pair(5.5,9.8,3.2,6.9,11.4,3.7,EYE)
        p+=pair(6.3,10.7,3,6.8,11.2,3.3,GLINT)
    p+=pair(7.1,8.9,2.8,7.6,9.3,3.1,NOSE)
    p.append(cube(6.9,7.9,2.8,9.1,8.3,3.1,NOSE))       # mouth
    p+=pair(1.4,9,7,3.6,12.6,8.6,FUR)                  # ears
    p+=pair(1.9,9.6,6.7,3.2,12,7.1,INNER)
    p.append(cube(7,14,6,9,14.8,8,FUR))                # tuft
    p.append(cube(7.5,14.8,6.4,8.5,15.6,7.2,DEEP))
    p.append(cube(7.3,2,10.8,8.7,3.4,13.4,DEEP))       # tail, curled up
    p.append(cube(7.3+sway*.5,3,12.4,8.7+sway*.5,8.4,13.8,DEEP))
    p.append(cube(7.3+sway,7.6,13,8.7+sway,9,15.4,DEEP))
    p.append(cube(7.3+sway,6,14.4,8.7+sway,8,15.8,DEEP))
    p.append(cube(7.3+sway,6,13.6,8.7+sway,7,14.6,FUR))
    return p

def cap():
    p=[cube(3.2,13.6,3.8,12.8,15.2,11.8,GREEN),cube(4.4,15.2,4.8,11.6,16.4,10.8,GREEN),
       cube(4,13.4,1.6,12,14.2,4,STEM),cube(3,14,3.6,13,14.7,12,STEM)]
    for i in range(4):
        p.append(cube(11.4+i*.7,15+i*.9,8+i*.4,12.6+i*.7,16.2+i*.9,9+i*.4,RED if i<3 else GOLD))
    return p

def scarf():
    p=[cube(3.8,6.2,4.8,12.2,7.7,12,RED),cube(8.6,3,4.6,10.4,6.6,5.6,RED),
       cube(8.6,2.2,4.6,9,3,5.6,GOLD),cube(9.4,2.2,4.6,9.8,3,5.6,GOLD),
       cube(9.9,4,4.3,11.2,6.4,5,RED)]
    return p

def shades():
    p=pair(4.6,9.7,2.3,7.5,11.6,2.9,LENS)
    p+=pair(4.3,11.4,2.2,7.7,11.9,3,GOLD)
    p.append(cube(7.5,11,2.3,8.5,11.6,2.9,GOLD))
    p+=pair(3.1,11,2.4,4.4,11.6,7,GOLD)
    p+=pair(5.1,10.9,2,5.9,11.3,2.4,GLINT)
    return p

def crown():
    p=[]
    for x1,z1,x2,z2 in ((5,5,11,6),(5,9.4,11,10.4),(5,6,6,9.4),(10,6,11,9.4)):
        p.append(cube(x1,14,z1,x2,15.6,z2,GOLD))
    for x,z in ((5,5),(10,5),(5,9.4),(10,9.4)):
        p.append(cube(x,15.6,z,x+1,17,z+1,GOLD))
        p.append(cube(x+.2,17,z+.2,x+.8,17.6,z+.8,GEM))
    p.append(cube(7.4,15.6,5,8.6,17.4,6,GOLD))
    p.append(cube(7.3,14.3,4.7,8.7,15.4,5.1,RED))
    return p

def peel():
    p=[cube(4.4,14,5,11.6,15.4,11,YELLOW),cube(5.6,15.4,6,10.4,16.6,10,YELLOW),
       cube(7.3,16.6,7.3,8.7,18.2,8.7,STEM)]
    # Three flaps flopping down the sides and back, pale inside.
    p+=pair(2.6,12.6,6,4.4,14.6,10,YELLOW)
    p+=pair(1.6,10.8,6.4,3,13,9.6,YELLOW)
    p+=pair(3,13,6.2,3.6,14.2,9.8,PEEL)
    p+=pair(1.4,10.2,7.2,2.4,10.8,8.8,STEM)
    p.append(cube(6,12.6,10.8,10,14.6,13,YELLOW))
    p.append(cube(6.4,10.6,12.2,9.6,13,13.6,YELLOW))
    p.append(cube(7.2,10,12.6,8.8,10.6,13.4,STEM))
    return p

EXTRAS=dict(cap=cap,scarf=scarf,shades=shades,crown=crown,peel=peel)

def banana():
    """A curve of blocks: thick in the middle, turned up at both ends."""
    p=[cube(6,4,6,10,7.4,10,YELLOW),
       cube(3.6,4.6,6.2,6,8,9.8,YELLOW),cube(10,4.6,6.2,12.4,8,9.8,YELLOW),
       cube(1.8,6,6.6,3.6,9.4,9.4,YELLOW),cube(12.4,6,6.6,14.2,9.4,9.4,YELLOW),
       cube(.8,8,7,2.2,11,9,YELLOW),cube(13.8,8,7,15,10.4,9,YELLOW),
       cube(.9,11,7.4,2.1,13,8.6,STEM),cube(13.9,10.4,7.4,14.9,11.2,8.6,SPOT),
       cube(4.4,5.6,5.9,5.2,6.4,6.3,SPOT),cube(9,4.8,5.8,9.6,5.4,6.1,SPOT),
       cube(6.4,7.2,7.2,9.6,7.6,7.6,PEEL)]
    return p

def build(files):
    def write(path,obj):
        files['assets/guild/'+path+'.json']=json.dumps(obj,separators=(',',':')).encode()
    def png(path,im):
        b=io.BytesIO(); im.save(b,'PNG')
        files['assets/guild/textures/'+path+'.png']=b.getvalue()
    def export(name,parts,texture,display):
        separate(parts,.03)
        write('models/item/'+name,dict(textures=dict(skin=texture,particle=texture),
              elements=[element(p) for p in parts],display=display))
        write('items/item/'+name if name=='banana' else 'items/'+name,
              dict(model=dict(type='minecraft:model',model='guild:item/'+name)))
    def shown(scale,turn=(12,160,0),lift=0):
        return dict(gui=dict(rotation=list(turn),translation=[0,lift,0],scale=[scale]*3))
    for coat,colours in COATS.items():
        im=sheet(colours)
        if coat=='golden':
            png('item/monkey_'+coat,shimmer(im))
            files['assets/guild/textures/item/monkey_golden.png.mcmeta']=json.dumps({'animation':{
                'frametime':2,'frames':[dict(index=f,time=40 if f==11 else 2) for f in range(12)]}}).encode()
        else:
            png('item/monkey_'+coat,im)
        export('pet/monkey_'+coat,monkey(),'guild:item/monkey_'+coat,shown(.82,lift=-.5))
        for frame,pose,blink in (('0',0,False),('2',2,False),('blink',1,True)):
            export(f'pet/monkey_{coat}_{frame}',monkey(pose,blink),'guild:item/monkey_'+coat,shown(.82,lift=-.5))
    png('item/monkey_gear',sheet(COATS['brown']))
    for name,make in EXTRAS.items():
        export('pet/extra_'+name,make(),'guild:item/monkey_gear',shown(.82,lift=-2))
    display=shown(.95,(0,180,-35))
    hand=dict(rotation=[0,90,0],translation=[0,3,1],scale=[.55]*3)
    display.update(ground=dict(translation=[0,3,0],scale=[.5]*3),thirdperson_righthand=hand,
                   thirdperson_lefthand=hand,
                   firstperson_righthand=dict(rotation=[0,100,10],translation=[1,3,1],scale=[.6]*3),
                   firstperson_lefthand=dict(rotation=[0,100,10],translation=[1,3,1],scale=[.6]*3))
    export('banana',banana(),'guild:item/monkey_gear',display)
    trim(files,png,write)

def trim(files,png,write):
    """The season trim: banana yellow piping, a leaf green hem and a banana on the chest."""
    gold,light,leaf=(255,206,40,255),(255,245,160,255),(92,178,72,255)
    emblem=['00001','00011','00110','11100','01000']
    for layer in ['humanoid','humanoid_leggings']:
        skin=Image.new('RGBA',(64,32))
        d=ImageDraw.Draw(skin)
        for x,y,w,h in [(8,8,8,8),(24,8,8,8),(20,20,8,12),(32,20,8,12),
                        (4,20,4,12),(12,20,4,12),(44,20,4,12),(52,20,4,12)]:
            d.line((x,y,x+w-1,y),fill=gold)
            d.line((x,y+h-2,x+w-1,y+h-2),fill=leaf)
            for j in range(w):
                d.point((x+j,y+1),fill=light if j%3==0 else gold)
                if j%4==1: d.point((x+j,y+h-3),fill=leaf)
        if layer=='humanoid':
            for y,row in enumerate(emblem):
                for x,k in enumerate(row):
                    if k=='1': d.point((21+x,23+y),fill=light if y<2 else gold)
        png('entity/equipment/'+layer+'/trim/banana',skin)
    for base in ['diamond','netherite','iron','gold','chainmail','copper']:
        write('equipment/trim/banana_'+base,dict(layers={layer:[dict(texture='minecraft:'+base),
            dict(texture='guild:trim/banana')] for layer in ['humanoid','humanoid_leggings']}))
