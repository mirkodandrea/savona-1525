#!/usr/bin/env python3
"""Tracciato del volo nel vicolo (scrive tracciato.js): asse del vico, arco di raggio R nella svolta stretta, piazza, salita sopra i tetti. Poi lisciato. I raggi li controlla prova_volo.js (CONTROLLA_VOLO)."""
import math,json
R=7.6; Z1=lambda x:-432.2-.0862*(x+.1); ZT=-436.15; XT=61.3
G=[]
for x in range(-3,42,3): G.append((x,Z1(x),9.75+.02*x))
G+= [(45,-435.75,10.55),(48,-435.9,10.6),(51,-436.05,10.6)]
cx,cz=XT-R,ZT-R
for k in range(0,10): a=k/9*math.pi/2; G.append((cx+R*math.sin(a),cz+R*math.cos(a),10.65))
G+= [(61.1,-446.5,10.5),(60.5,-450,10.3),(59.4,-453.5,10.3),(58.2,-457,10.5),(57,-461,10.9),(56.1,-465,11.8),(55.7,-469.3,13.6),(56,-473.2,16),(57.2,-477,19),(59.5,-480.4,22.4),(63.1,-483.3,26.2),(68,-485.4,30.2),(73.5,-486.6,33.8),(80,-487,37.2),(88,-486.6,40.2),(97,-485.3,42.2),(108,-482.5,43.6),(120,-478.5,44.6)]
D=[(0,)+G[0]]
for a,b in zip(G,G[1:]):
    l=math.dist(a,b); n=max(1,int(l/.1))
    for i in range(1,n+1): D.append((D[-1][0]+l/n,)+tuple(a[k]+(b[k]-a[k])*i/n for k in range(3)))
def liscia(A,s):
    r=int(3*s/.1); W=[math.exp(-(i*.1/s)**2/2) for i in range(-r,r+1)]; T=sum(W); N=len(A); o=[]
    for i in range(N): 
        q=[0,0,0]
        for j,w in zip(range(i-r,i+r+1),W):
            m=max(0,min(N-1,j)); 
            for k in range(3): q[k]+=w*A[m][k]
        o.append([v/T for v in q])
    return o
A=[d[1:] for d in D]; S=liscia(A,1.3); Y=liscia(A,2.6)
P=[[round(S[i][0],3),round(Y[i][2],3),round(S[i][1],3)] for i in range(40,len(S)-40,14)]
open(__file__.replace('.py','.js'),'w').write('// tracciato del volo nei vicoli (tracciato.py)\nwindow.TRACCIATO='+json.dumps(P)+';\n'); print(len(P),len(P)*1.4)
