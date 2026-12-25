import numpy as np,cv2
cat=np.concatenate
def base(o,y=14):
    """пятна здания на земле: дома карты под ними убираем"""
    T=[d['P'][d['T']] for (a,m),d in o['g'].items() if a!='cityd' or m[:3]=='fac'];T=cat(T);T=T[T[:,:,1].min(1)<y][:,:,[0,2]];x0,z0=np.floor(T.reshape(-1,2).min(0))-8;w,h=(np.ceil(T.reshape(-1,2).max(0))-[x0,z0]).astype(int)+16;M=np.zeros((h,w),np.uint8)
    for t in T: cv2.fillPoly(M,[np.round((t-[x0,z0])*16).astype(np.int32)],255,cv2.LINE_8,4)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));C,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);return [[(float(p[0][0]+x0),float(p[0][1]+z0)) for p in cv2.approxPolyDP(c,1.2,True)] for c in C if cv2.contourArea(c)>25]
