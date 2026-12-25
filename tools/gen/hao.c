// Затенение неба по карте высот + свет ламп без теней. gcc -O3 -march=native -ffast-math -shared -fPIC -o libhao.so hao.c -lm
#include <math.h>
#include <stdlib.h>
static const float DS[]={1.2f,2.1f,3.2f,4.6f,6.5f,9.f,12.5f,17.f,23.f,31.f,42.f,56.f,75.f,100.f};
void hao(int n,const float*P,const float*N,int nx,int nz,float x0,float z0,const float*H,int nd,const float*D,float off,float*out){
 for(int i=0;i<n;i++){const float*n_=N+i*3;float px=P[i*3]+n_[0]*off,py=P[i*3+1]+n_[1]*.05f+.05f,pz=P[i*3+2]+n_[2]*off;
  float a=fabsf(n_[1])<.9f?0:1,ux=1-a,uy=0; float tx,ty,tz;/* базис */ if(fabsf(n_[1])<.95f){tx=n_[2];ty=0;tz=-n_[0];}else{tx=1;ty=0;tz=0;}
  float l=sqrtf(tx*tx+tz*tz+1e-9f);tx/=l;tz/=l;float bx=n_[1]*tz-n_[2]*ty,by=n_[2]*tx-n_[0]*tz,bz=n_[0]*ty-n_[1]*tx;(void)ux;(void)uy;
  float s=0;for(int d=0;d<nd;d++){const float*q=D+d*3;float dx=tx*q[0]+n_[0]*q[1]+bx*q[2],dy=ty*q[0]+n_[1]*q[1]+by*q[2],dz=tz*q[0]+n_[2]*q[1]+bz*q[2];
   if(dy<=0.f){s+=.42f;/* свет, отражённый снегом */ continue;}int hit=0;for(int k=0;k<14;k++){float t=DS[k];int ix=(int)(px+dx*t-x0),iz=(int)(pz+dz*t-z0);if(ix<0||iz<0||ix>=nx||iz>=nz)break;if(H[iz*nx+ix]>py+dy*t){hit=1;break;}}s+=hit?.10f:1.f;}
  out[i]=s/nd;}}
void lights(int n,const float*P,const float*N,int m,const float*L,float*out){
 for(int i=0;i<n;i++)for(int j=0;j<m;j++){const float*l=L+j*7;float dx=l[0]-P[i*3],dy=l[1]-P[i*3+1],dz=l[2]-P[i*3+2],r2=dx*dx+dy*dy+dz*dz;if(r2>1600.f)continue;float r=sqrtf(r2)+1e-4f,c=(dx*N[i*3]+dy*N[i*3+1]+dz*N[i*3+2])/r;c=c*.8f+.2f;if(c<=0)continue;float e=l[6]*c/(39.5f*(r2+.35f))*(1.f-r2/1600.f);out[i*3]+=e*l[3];out[i*3+1]+=e*l[4];out[i*3+2]+=e*l[5];}}
