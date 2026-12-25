#include <math.h>
#include <stdlib.h>
// растеризация атрибутов по развёртке: out[H*W*k], id[H*W]
void ras(const float*uv,const int*tri,int nt,const float*at,int k,int W,int H,float*out,int*id,const int*tid){
 for(int t=0;t<nt;t++){const int*q=tri+t*3;const float*a=uv+q[0]*2,*b=uv+q[1]*2,*c=uv+q[2]*2;float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(d)<1e-9)continue;
  for(int y=(int)fmaxf(0,floorf(y0-1));y<=y1+1&&y<H;y++)for(int x=(int)fmaxf(0,floorf(x0-1));x<=x1+1&&x<W;x++){float px=x+.5f,py=y+.5f;float u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/d,v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/d,w=1-u-v;const float e=-.02f;if(u<e||v<e||w<e)continue;float*o=out+((long)y*W+x)*k;for(int i=0;i<k;i++)o[i]=w*at[q[0]*k+i]+u*at[q[1]*k+i]+v*at[q[2]*k+i];id[(long)y*W+x]=tid[t];}}}
