// CPU rasterizer for parallel projections from the campus GLB meshes.
// x,y are device coordinates. Positive eye depth is toward the camera.
// Interpolants are linear because both projections are orthographic.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstddef>
#include <vector>
using U8=uint8_t;
using namespace std;
struct V {
    float x,y,z,level;
    float rgb[3],u,v;
    float s,t,w,sun;
    float sky;
};
constexpr float NONE=-1.e7f;
struct Table {
    float srgb[256];
    U8 code[4097];
    Table(){
        for(int i=0;i<256;i++)srgb[i]=powf(i/255.f,2.2f);
        for(int i=0;i<=4096;i++)code[i]=(U8)(.5f+255.f*powf(i/4096.f,1.f/2.2f));
    }
};
const Table LUT;
static inline int texel(float n,int m){
    return min(m-1,int((n-floorf(n))*m));
}
#ifdef _WIN32
#define PUBLIC extern "C" __declspec(dllexport)
#else
#define PUBLIC extern "C"
#endif
// dim=0 renders the light's depth buffer, dim>0 shades against it.
PUBLIC void draw(const V* vert,const uint32_t* tris,int n,const U8* tex,int tw,int th,
                 float cut,float* depth,U8* out,int width,int height,const float* shadow,int dim,float bias){
    for(int i=0;i<n;i+=3){
        const V &a=vert[tris[i]],&b=vert[tris[i+1]],&c=vert[tris[i+2]];
        if(max({a.level,b.level,c.level})<-.014f)continue;
        float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y,det=bx*cy-cx*by;
        if(abs(det)<1e-6f)continue;
        int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(width-1,int(floorf(max({a.x,b.x,c.x}))));
        int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(height-1,int(floorf(max({a.y,b.y,c.y}))));
        if(x0>x1||y0>y1)continue;
        bx/=det;by/=det;cx/=det;cy/=det;
        for(int y=y0;y<=y1;y++){
            const float yb=(y-a.y)*cx,yc=(y-a.y)*bx;
            for(int x=x0;x<=x1;x++){
                const float B=(x-a.x)*cy-yb,C=yc-(x-a.x)*by,A=1.f-B-C;
                if(min({A,B,C})<-1e-5f)continue;
                #define mix(f) (A*a.f+B*b.f+C*c.f)
                int j=y*width+x;
                float z=mix(z);
                if(z<=depth[j]||mix(level)<-.014f)continue;
                if(!dim&&cut<=0.f){depth[j]=z;continue;}
                const U8* map=tex+4*(texel(mix(v),th)*tw+texel(mix(u),tw));
                if(map[3]<cut)continue;
                depth[j]=z;
                if(!dim)continue;
                float lamp=mix(sun),sky=mix(sky);
                if(lamp>.0005f){
                    float s=mix(s),t=mix(t),l=mix(w)+bias*(2.1f-min(1.f,lamp));
                    int u=(int)s,v=(int)t;
                    if(u>0&&u<dim-2&&v>0&&v<dim-2){
                        const float* q=shadow+v*dim+u;
                        const float U=s-u,T=t-v;
                        const float occl=(1.f-T)*((1.f-U)*(q[0]>l)+U*(q[1]>l))
                                          +T*((1.f-U)*(q[dim]>l)+U*(q[dim+1]>l));
                        lamp*=1.f-.95f*occl;
                    }
                }
                const float light[3]={.55f*sky+.71f*lamp,.593f*sky+.659f*lamp,.687f*sky+.553f*lamp};
                for(int m=0;m<3;m++){
                    float power=mix(rgb[m])*LUT.srgb[map[m]]*light[m]; // linear RGB
                    if(power>.81f)power=.81f+.19f*(power-.81f)/(power-.62f);
                    out[3*j+m]=LUT.code[clamp(int(power*4096.f+.5f),0,4096)];
                }
                #undef mix
            }
        }
    }
}
// Crease lines at the outer silhouette and softer contact ink at depth steps.
PUBLIC void lines(const float* depth,U8* rgb,int w,int h,float ppm){
    const int offsets[8]={-1,1,-w,w,-w-1,-w+1,w-1,w+1};
    for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){
        int i=y*w+x;
        float z=depth[i];
        if(z<NONE)continue;
        float near=0.f,far=0.f;
        for(int k=0;k<8;k++){
            float dz=(z-depth[i+offsets[k]])*ppm;
            far+=clamp((dz-2.5f)*.18f,0.f,1.f);
            near+=clamp((-dz-1.4f)*.2f,0.f,1.f);
        }
        float factor=1.f-min(.52f,near*.055f+far*.088f);
        for(int k=3*i;k<3*i+3;k++)rgb[k]=(U8)(rgb[k]*factor+.5f);
    }
}
