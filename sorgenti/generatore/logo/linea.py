import numpy as np, logo as L
m=L.m; xs=np.arange(228,934); top=np.array([np.argmax(m[:,x]) for x in xs],float)
P=[(xs[0]-3,357)]
for x,y in zip(xs,top):
    if abs(y-P[-1][1])>5: P.append((x,P[-1][1]))
    P.append((x,y))
P.append((937,357))
def rdp(p,e):
    a,b=np.array(p[0],float),np.array(p[-1],float); q=np.array(p,float); d=b-a; n=np.hypot(*d) or 1; h=np.abs(d[0]*(q[:,1]-a[1])-d[1]*(q[:,0]-a[0]))/n; k=int(h.argmax())
    return rdp(p[:k+1],e)[:-1]+rdp(p[k:],e) if h[k]>e else [p[0],p[-1]]
def linea(e):
    q=[list(p) for p in rdp(P,e)]
    for a,b in zip(q,q[1:]):
        if abs(b[1]-a[1])<2.2 and abs(b[0]-a[0])>9: b[1]=a[1]
        elif abs(b[0]-a[0])<2.2 and abs(b[1]-a[1])>6: b[0]=a[0]
    q[0]=[q[0][0]-3,357]; o=[q[0]]
    for p in q[1:]:
        if np.hypot(p[0]-o[-1][0],p[1]-o[-1][1])>3.4: o.append(p)
    # il campanile ha le proporzioni e la cornice di quello del modello, visto dalla posa finale del filmato
    i=min(range(len(o)),key=lambda j:o[j][1]); o=o[:i-1]+[(432,190),(432,121),(429.4,117),(453.5,66),(477.6,117),(475,121),(475,189.5)]+o[i+3:]
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in o)
R,B,N='#b4232a','#f6efe0','#101617'; X=lambda x,k,ox:ox+(x-226)*k
def pezzo(e,sw,k,ox,oy,ct,cl,h,sp,base=True,dy=20,cx=580):
    g=f'<g transform="translate({ox} {oy}) scale({k}) translate(-226 -357)"><path d="{linea(e)}{"Z" if base else ""}" fill="none" stroke="{cl}" stroke-width="{sw}" stroke-linejoin="miter" stroke-miterlimit="3" stroke-linecap="square"/></g>'
    return g+f'<g fill="{ct}">{L.scritta("SAVONA 1525",X(cx,k,ox),oy-dy,h,sp)[0]}</g>'
def due(t,cs,ca):   # nome e anno di colore diverso
    return t
k=1.55; ox,oy=50,560
L.svg('F.svg',1200,820,f'<rect width="1200" height="820" fill="{B}"/>'+pezzo(1.6,3.6,k,ox,oy,R,R,84,20,True,30))
L.svg('G.svg',1200,820,f'<rect width="1200" height="820" fill="{B}"/>'+pezzo(3.2,3.6,k,ox,oy,R,R,84,20,False,14))
L.svg('H.svg',1200,820,f'<rect width="1200" height="820" fill="{N}"/>'+pezzo(1.6,3.6,k,ox,oy,B,R,84,20,False,14))
L.svg('I.svg',1200,820,f'<rect width="1200" height="820" fill="{R}"/>'+pezzo(1.6,3.6,k,ox,oy,B,B,84,20,False,14))
