"""A player-shaped item model: one tinted face per skin pixel.

The server fills the tints from somebody's skin, so the pack never needs to
know who they are. The face order here must match Doll.java.
"""
import io,json
from PIL import Image

# name, origin, size (w,h,d). Model units are skin pixels; the player faces south.
def parts(arm):
    return [((4,16,4),(8,8,8)),((4,4,6),(8,12,4)),((4-arm,4,6),(arm,12,4)),
            ((12,4,6),(arm,12,4)),((4,-8,6),(4,12,4)),((8,-8,6),(4,12,4))]
FACES=['south','west','east','north','up']

def quads(origin,size):
    (x,y,z),(w,h,d)=origin,size
    top,x1,z1=y+h,x+w,z+d
    for face in FACES:
        cols=w if face in ('south','north','up') else d
        rows=d if face=='up' else h
        for j in range(rows):
            for i in range(cols):
                if face=='south': a,b=(x+i,top-j-1,z1),(x+i+1,top-j,z1)
                elif face=='north': a,b=(x1-i-1,top-j-1,z),(x1-i,top-j,z)
                elif face=='west': a,b=(x,top-j-1,z+i),(x,top-j,z+i+1)
                elif face=='east': a,b=(x1,top-j-1,z1-i-1),(x1,top-j,z1-i)
                else: a,b=(x+i,top,z+j),(x+i+1,top,z+j+1)
                yield face,a,b

def build(files):
    def write(path,obj):
        files['assets/guild/'+path+'.json']=json.dumps(obj,separators=(',',':')).encode()
    out=io.BytesIO()
    Image.new('RGBA',(16,16),(255,255,255,255)).save(out,'PNG')
    files['assets/guild/textures/item/white.png']=out.getvalue()
    for shape,arm in (('wide',4),('slim',3)):
        elements=[]
        def add(face,a,b,tint):
            elements.append({'from':list(a),'to':list(b),'shade':False,
                'faces':{face:{'uv':[0,0,16,16],'texture':'#p','tintindex':tint}}})
        n=0
        for origin,size in parts(arm):
            for face,a,b in quads(origin,size):
                add(face,a,b,n); n+=1
        # The plinth, tinted with the player's place colour.
        for face,a,b in [('south',(2,-10,12),(14,-8,12)),('north',(2,-10,4),(14,-8,4)),
                ('west',(2,-10,4),(2,-8,12)),('east',(14,-10,4),(14,-8,12)),('up',(2,-8,4),(14,-8,12))]:
            add(face,a,b,n)
        write('models/item/doll/'+shape,dict(textures=dict(p='guild:item/white',particle='guild:item/white'),
            gui_light='front',elements=elements))
        for turn in range(8):
            name=f'{shape}_{turn}'
            write('models/item/doll/'+name,dict(parent='guild:item/doll/'+shape,
                display=dict(gui=dict(rotation=[8,(25+45*turn)%360,0],translation=[0,0,0],scale=[3.6]*3))))
            write('items/doll/'+name,dict(oversized_in_gui=True,model=dict(type='minecraft:model',
                model='guild:item/doll/'+name,
                tints=[dict(type='minecraft:custom_model_data',index=i,default=-1) for i in range(n+1)])))
