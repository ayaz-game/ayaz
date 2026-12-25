"""Карта для экрана M и грубое покрытие дальней земли — из настоящих данных"""
import json,sys;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,cv2,realmap as RM,places as PL,lrt
W='/home/claude/ayaz3/site/w/';D=RM.load();X0,X1,Z0,Z1=-3261,1531,-2196,4060;S=.577
w,h=int((X1-X0)*S),int((Z1-Z0)*S);im=np.full((h,w,3),(30,24,19),np.uint8);px=lambda P:np.round((np.asarray(P,float)-[X0,Z0])*S*16).astype(np.int32)
for g in D['green']: cv2.fillPoly(im,[px(g)],(38,38,28),cv2.LINE_AA,4)
for q in D['water']: cv2.fillPoly(im,[px(q)],(78,58,38),cv2.LINE_AA,4)
R={'primary':(3.4,(132,128,120)),'trunk':(3.4,(132,128,120)),'motorway':(3.4,(132,128,120)),'secondary':(2.6,(112,108,100)),'tertiary':(1.8,(92,88,82)),'unclassified':(1.1,(72,70,64)),'residential':(1.1,(72,70,64)),'service':(.7,(54,52,46))}
for k in('service','residential','unclassified','tertiary','secondary','trunk','motorway','primary'):
    for c,P in D['roads']:
        if c==k: cv2.polylines(im,[px(P)],False,R[k][1],max(1,int(round(R[k][0]))),cv2.LINE_AA,4)
for b in D['b']: v=min(1,b['h']/90);cv2.fillPoly(im,[px(b['p'])],(int(84+70*v),int(80+66*v),int(72+62*v)),cv2.LINE_AA,4)
for i,c in((7681,(120,200,255)),(8043,(200,190,150)),(19,(170,220,130)),(7664,(200,190,170))):
    for b in D['b']:
        if b['i']==i: cv2.fillPoly(im,[px(b['p'])],c,cv2.LINE_AA,4)
for q in PL.HUL: cv2.fillPoly(im,[px(list(q.exterior.coords))],(150,150,132),cv2.LINE_AA,4)
cv2.imwrite(W+'map.webp',im,[cv2.IMWRITE_WEBP_QUALITY,80])
import real as RL
g=8;road=cv2.resize(np.maximum(RL.road,RL.path//2),(RL.GW//g,RL.GH//g),interpolation=cv2.INTER_AREA);wat=cv2.resize(RL.wat,(RL.GW//g,RL.GH//g),interpolation=cv2.INTER_AREA);r=np.clip(road.astype(float)*2.2,0,255);sn=np.clip(215-r*.55,0,255)
cv2.imwrite(W+'maskc.webp',np.dstack([sn,np.full_like(sn,200),r]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
J=json.load(open(W+'city.json'));J['maskc']=[RL.GX0,RL.GZ0,RL.GW,RL.GH];json.dump(J,open(W+'city.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print(im.shape,os.path.getsize(W+'map.webp'),os.path.getsize(W+'maskc.webp'))
