#include <cmath>
#include <vector>
#include <fstream>
#include <iostream>
#include <string>
#include <algorithm>
using namespace std;
struct Cell{float a[19];};
int main(int argc,char** v){
 string id=v[1],prefix=v[2];int h=atoi(v[3]),n=lround(320./h);n+=n%2;
 int N=n*n*n,steps=atoi(v[4]);float wind=atof(v[5]),side=atof(v[6]),T=atof(v[7]),fault=atof(v[8]);const float U=130,rho=1.204;
 vector<Cell>a(N),b(N);vector<float>solid(N),acc(N),sponge(N),vel(N*3);vector<int>rot(N,-1);
 ifstream in(id+to_string(h)+".bin",ios::binary);in.read((char*)solid.data(),4*N);if(!in)return 3;
 int X[19]={0,1,-1,0,0,0,0,1,-1,1,-1,1,-1,1,-1,0,0,0,0},Y[19]={0,0,0,1,-1,0,0,1,-1,-1,1,0,0,0,0,1,-1,1,-1},Z[19]={0,0,0,0,0,1,-1,0,0,0,0,1,-1,-1,1,1,-1,-1,1};
 float W[19],init[19],sum[4]={};int off[19];
 for(int j=0;j<19;j++){W[j]=(j==0?1.f/3:j<7?1.f/18:1.f/36);off[j]=X[j]+n*(Y[j]+n*Z[j]);float u=(X[j]*wind+Y[j]*side)/U;init[j]=W[j]*(1+3*u+4.5*u*u-1.5*(wind*wind+side*side)/(U*U));}
 for(int i=0;i<N;i++){
 int x=i%n,y=i/n%n,z=i/n/n;float xx=(x-n/2+.5)*h,yy=(y-n/2+.5)*h,zz=(z-n/2+.5)*h;
 int r=(xx>0)+2*(yy>0);double d=hypot(abs(xx)-32.5,abs(yy)-32.5);
 if(d<=27.5&&abs(zz-20)<h){rot[i]=r;acc[i]=1-abs(zz-20)/h;sum[r]+=acc[i];}
 float d0=min({x,y,z,n-1-x,n-1-y,n-1-z});sponge[i]=.35*max(0.f,1-d0/6);
 for(int j=0;j<19;j++)a[i].a[j]=b[i].a[j]=init[j];}
 ofstream log(prefix+".csv");log<<"step,mm_s_sim,SW,SE,NW,NE,minrho,maxrho\n";
 for(int step=1;step<=steps;step++){
 double mean[4]={};float low=10,hi=-10;
 for(int z=1;z<n-1;z++)for(int y=1;y<n-1;y++)for(int x=1;x<n-1;x++){
 int i=x+n*(y+n*z);float f[19],s=0,u=0,w=0,t=0;
 for(int j=0;j<19;j++){float p=a[i-off[j]].a[j];f[j]=p;s+=p;u+=p*X[j];w+=p*Y[j];t+=p*Z[j];}
 low=min(low,s);hi=max(hi,s);u/=s;w/=s;t/=s;
 int r=rot[i];float force=r<0?0:-T*.25f*(r==3?fault:1)*acc[i]/sum[r]/(rho*h*h*1.e-6f*U*U)*min(1.f,step/50.f);
 float p=solid[i];float damp=p/(.35f+.65f*p);float k=1-damp;
 float vz=t+.5f*force; if(r>=0)mean[r]-=vz*U*acc[i]/sum[r];
 if(step==steps){vel[3*i]=u*U;vel[3*i+1]=w*U;vel[3*i+2]=vz*U;}
 float sq=1-1.5f*(u*u+w*w+vz*vz);const float omega=1/.57f;
 for(int j=0;j<19;j++){
 int opp=j==0?0:(j%2?j+1:j-1);
 float c=u*X[j]+w*Y[j]+vz*Z[j];
 float g=f[j]+omega*(W[j]*s*(sq+3*c+4.5f*c*c)-f[j])+(1-.5f*omega)*W[j]*force*(3*(Z[j]-vz)+9*c*Z[j]);
 b[i].a[j]=(1-sponge[i])*(k*g+damp*f[opp])+sponge[i]*init[j];}
 }
 if(step%10==0){log<<step<<","<<step*h/U;for(int r=0;r<4;r++)log<<","<<mean[r];log<<","<<low<<","<<hi<<endl;if(!(low>.6&&hi<1.4))return 2;}
 a.swap(b);
 }
 ofstream out(prefix+".raw",ios::binary);out.write((char*)vel.data(),12*N);
}
