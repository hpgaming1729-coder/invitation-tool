"""Usage: python build.py <original.pdf> <label for file names> <work folder>   (writes card.json there)"""
import pymupdf as f,sys,json,base64,re
src,label,S=sys.argv[1:]
d=f.open(src)
# The designer's stray line is part of the page 1 background photo: blend it out from the rows above and below.
bg=d[0].get_images()[0][0]; px=f.Pixmap(d.extract_image(bg)['image'])
for x in range(226,270):
    a,z=px.pixel(x,906),px.pixel(x,912)
    for y in range(907,912): px.set_pixel(x,y,tuple(round(u+(v-u)*(y-906)/6) for u,v in zip(a,z)))
d.update_stream(bg,px.tobytes('jpeg',jpg_quality=93),compress=False); d.xref_set_key(bg,'Filter','/DCTDecode')
# Remove the "revised on" notes.
for p in d:
    n=0
    for c in p.get_contents():
        s,k=re.subn(rb'BT\s+[\d.]+ [\d.]+ TD\s+/F37 20\.0000 Tf.*?ET',b'',d.xref_stream(c),flags=re.S)
        if k: d.update_stream(c,s); n+=k
    assert n==1
trim=[f.Rect(53.9,22.51,665.9,805.5),f.Rect(30.62,29.91,617.38,798.09),f.Rect(30.62,29.91,617.38,798.09)]
trim=[r+(.6,.6,-.6,-.6) for r in trim]
rgb=[(0x7a,0x50,0x33),(0x95,0x60,0x3c)]
areas=[f.Rect(221.1,408,498.7,488),f.Rect(190.8,196,499.5,226)]
rows=[[dict(x=48,y=18.5),dict(x=4,y=42.9),dict(x=4,y=67.3)],[dict(x=5,y=16.5)]]
for i,(a,c) in enumerate(zip(areas,rgb)):
    p=d[i]; p.wrap_contents()
    m=d.get_new_xref(); d.update_object(m,f'<</Type/XObject/Subtype/Image/Width 1/Height {i+1}/ColorSpace/DeviceGray/BitsPerComponent 8/NameMask {i+1}>>'); d.update_stream(m,bytes(i+1))
    im=d.get_new_xref(); d.update_object(im,f'<</Type/XObject/Subtype/Image/Width 1/Height 1/ColorSpace/DeviceRGB/BitsPerComponent 8/SMask {m} 0 R>>'); d.update_stream(im,bytes(c))
    d.xref_set_key(p.xref,'Resources/XObject/GuestName',f'{im} 0 R')
    c=d.get_new_xref(); d.update_object(c,'<<>>'); d.update_stream(c,f'\nq {a.width:.3f} 0 0 {a.height:.3f} {a.x0:.3f} {p.mediabox.height-a.y1:.3f} cm /GuestName Do Q\n'.encode())
    cs=p.get_contents(); d.xref_set_key(p.xref,'Contents','['+' '.join(f'{x} 0 R' for x in cs+[c])+']')
for p,r in zip(d,trim): p.set_cropbox(r)
d.save(S+'/base.pdf',garbage=1,deflate=True,use_objstms=0)
raw=open(S+'/base.pdf','rb').read(); b=f.open(S+'/base.pdf')
masks=[next(x for x in range(1,b.xref_length()) if b.xref_get_key(x,'NameMask')[1]==str(i)) for i in (1,2)]
boxes=[]
for a,t,r in zip(areas,trim,rows):
    boxes.append(dict(w=a.width,h=a.height,rows=r,l=(a.x0-t.x0)/t.width*100,t=(a.y0-t.y0)/t.height*100,pw=a.width/t.width*100,ph=a.height/t.height*100))
cfg=dict(label=label,masks=masks,size=b.xref_length(),root=b.pdf_catalog(),prev=int(re.findall(rb'startxref\s+(\d+)',raw)[-1]),colours=['#%02x%02x%02x'%c for c in rgb],boxes=boxes)
assert raw[cfg['prev']:cfg['prev']+4]==b'xref'
img=[base64.b64encode(b[i].get_pixmap(dpi=130).tobytes('jpeg',jpg_quality=88)).decode() for i in (0,1)]
json.dump(dict(cfg=cfg,img=img,pdf=base64.b64encode(raw).decode()),open(S+'/card.json','w'))
