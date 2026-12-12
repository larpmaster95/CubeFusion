/* CubeFusion original textured world decorations and profile capes. */
#include "FusionDecor.h"
#include "Fusion.h"
#include "FusionChunks.h"
#include "Graphics.h"
#include "Bitmap.h"
#include "Entity.h"
#include "Stream.h"
#include "Http.h"
#include "String_.h"
#include "Platform.h"
#include "Funcs.h"
#include "Utils.h"
#include "ExtMath.h"
#include "Camera.h"
#include "World.h"
#include "Block.h"
#define SURFACES 32
struct Surface { struct Bitmap bmp; GfxResourceID tex; int x,y,z,kind,dir,received,req,rot; cc_bool complete; };
struct Cape { struct Bitmap bmp; GfxResourceID tex; int req; char url[64]; };
static struct Surface surfaces[SURFACES];
static struct Cape capes[256];
static GfxResourceID vb;
static void DropSurface(struct Surface* s) { if(s->req)Http_TryCancel(s->req); Gfx_DeleteTexture(&s->tex); Mem_Free(s->bmp.scan0); Mem_Set(s,0,sizeof(*s)); }
static void DropCape(struct Cape* c){if(c->req)Http_TryCancel(c->req);Gfx_DeleteTexture(&c->tex);Mem_Free(c->bmp.scan0);Mem_Set(c,0,sizeof(*c));}
void FusionDecor_Reset(void){int i;for(i=0;i<SURFACES;i++)DropSurface(&surfaces[i]);for(i=0;i<256;i++)DropCape(&capes[i]);Gfx_DeleteVb(&vb);}
void FusionDecor_Lost(void){int i;for(i=0;i<SURFACES;i++)Gfx_DeleteTexture(&surfaces[i].tex);for(i=0;i<256;i++)Gfx_DeleteTexture(&capes[i].tex);Gfx_DeleteVb(&vb);}
void FusionDecor_Packet(cc_uint8* p){int id=p[1],i,n,offset,w,h,v;struct Surface* s;struct Cape* c;cc_string url,old,prefix;char raw[64];if(p[0]==45){c=&capes[id];for(i=0;i<61&&p[i+2];i++)raw[i]=p[i+2];raw[i]=0;url=String_FromReadonly(raw);old=String_FromReadonly(c->url);if(String_Equals(&url,&old))return;DropCape(c);prefix=String_FromReadonly("http://127.0.0.1:");if(!String_CaselessStarts(&url,&prefix))return;{int j=prefix.length,k;while(raw[j]>='0'&&raw[j]<='9')j++;if(j==prefix.length||raw[j]!='/'||raw[j+1]!='s'||raw[j+2]!='/'||i-j!=23)return;for(k=j+3;k<i;k++)if(!((raw[k]>='0'&&raw[k]<='9')||(raw[k]>='a'&&raw[k]<='f')))return;}/* Only our loopback image bridge. */Mem_Copy(c->url,raw,i+1);c->req=Http_AsyncGetData(&url,0);return;}if(id>=SURFACES)return;s=&surfaces[id];switch(p[0]){
 case 50:DropSurface(s);s->kind=3;s->dir=p[2];s->rot=p[3];s->x=(cc_int32)Mem_ReadU32_BE(p+4);s->y=(cc_int32)Mem_ReadU32_BE(p+8);s->z=(cc_int32)Mem_ReadU32_BE(p+12);if(s->y<0||s->y>255||s->x<-30000001||s->x>30000001||s->z<-30000001||s->z>30000001)return;for(i=0;i<47&&p[16+i];i++)raw[i]=p[16+i];raw[i]=0;url=String_FromReadonly(raw);prefix=String_FromReadonly("http://127.0.0.1:");if(!String_CaselessStarts(&url,&prefix))return;{int j=prefix.length,k;while(raw[j]>='0'&&raw[j]<='9')j++;if(j==prefix.length||i-j!=23||raw[j]!='/'||raw[j+1]!='s'||raw[j+2]!='/')return;for(k=j+3;k<i;k++)if(!((raw[k]>='0'&&raw[k]<='9')||(raw[k]>='a'&&raw[k]<='f')))return;}s->req=Http_AsyncGetData(&url,0);break;
 case 46:DropSurface(s);w=p[16];h=p[17];if(!((w==32&&h==64)||(w==128&&h==128))||p[2]>2)return;s->kind=p[2];s->dir=p[3];s->x=(cc_int32)Mem_ReadU32_BE(p+4);s->y=(cc_int32)Mem_ReadU32_BE(p+8);s->z=(cc_int32)Mem_ReadU32_BE(p+12);if(s->y<0||s->y>255||s->x<-30000001||s->x>30000001||s->z<-30000001||s->z>30000001)return;Bitmap_Allocate(&s->bmp,w,h);break;
 case 47:if(!s->bmp.scan0||s->complete)return;offset=Mem_ReadU16_BE(p+2);n=p[4];if(offset!=s->received||n<1||n>29||offset+n>s->bmp.width*s->bmp.height){DropSurface(s);return;}for(i=0;i<n;i++){v=Mem_ReadU16_BE(p+5+i*2);s->bmp.scan0[offset+i]=BitmapCol_Make(((v>>11)&31)*255/31,((v>>5)&63)*255/63,(v&31)*255/31,255);}s->received+=n;break;
 case 48:if(s->bmp.scan0&&s->received==s->bmp.width*s->bmp.height)s->complete=true;else DropSurface(s);break;
 case 49:DropSurface(s);break;
 }}
static void Vert(struct VertexTextured* v,float x,float y,float z,float u,float t,PackedCol col){v->x=x;v->y=y;v->z=z;v->U=u;v->V=t;v->Col=col;}
static void Quad(GfxResourceID tex,struct VertexTextured* verts){if(!tex)return;Gfx_SetVertexFormat(VERTEX_FORMAT_TEXTURED);if(!vb)vb=Gfx_CreateScratchVb(VERTEX_FORMAT_TEXTURED,4);Gfx_BindTexture(tex);Gfx_BindVb(vb);Gfx_SetScratchVbData(vb,verts,4);Gfx_DrawVb_IndexedTris(4);}
static void RenderHead(struct Surface* s,float x,float y,float z){
 static const int corners[6][4]={{0,1,2,3},{5,4,7,6},{4,0,3,7},{1,5,6,2},{4,5,1,0},{3,2,6,7}};
 static const int uv[6][2]={{8,8},{24,8},{0,8},{16,8},{8,0},{16,0}};
 struct VertexTextured v[4];float xyz[8][3],angle,cs,sn,a,b,cy;int f,i,k;float h=.251f;
 if(s->dir==2){z+=.25f;y+=.25f;angle=0;}else if(s->dir==3){z-=.25f;y+=.25f;angle=MATH_PI;}else if(s->dir==4){x+=.25f;y+=.25f;angle=MATH_PI/2;}else if(s->dir==5){x-=.25f;y+=.25f;angle=-MATH_PI/2;}else angle=s->rot*MATH_PI/8;
 cs=Math_CosF(angle);sn=Math_SinF(angle);cy=y-.25f;
 for(i=0;i<8;i++){a=(i==1||i==2||i==5||i==6)?h:-h;b=i<4?-h:h;xyz[i][0]=x+a*cs-b*sn;xyz[i][2]=z+a*sn+b*cs;xyz[i][1]=cy+((i==0||i==1||i==4||i==5)?h:-h);}
 for(f=0;f<6;f++){for(i=0;i<4;i++){k=corners[f][i];Vert(&v[i],xyz[k][0],xyz[k][1],xyz[k][2],(uv[f][0]+((i==1||i==2)?8:0))/64.0f,(uv[f][1]+(i>=2?8:0))/(float)s->bmp.height,PACKEDCOL_WHITE);}Quad(s->tex,v);}
}
void FusionDecor_Render(void){int i;float x,y,z,angle,nx,nz,dx,dz,hw,hh,offset;struct Surface* s;struct VertexTextured verts[4];if(!Fusion_Ready||!Fusion_ChunkEpoch||!World.Loaded)return;Gfx_SetTexturing(true);Gfx_SetFaceCulling(false);for(i=0;i<SURFACES;i++){s=&surfaces[i];if(s->req){struct HttpRequest r;if(Http_GetResult(s->req,&r)){struct Stream st;struct Bitmap bmp;s->req=0;if(r.success){Stream_ReadonlyMemory(&st,r.data,r.size);if(!Png_Decode(&bmp,&st)){if(bmp.width==64&&(bmp.height==32||bmp.height==64)){s->bmp=bmp;s->complete=true;}else Mem_Free(bmp.scan0);}}HttpRequest_Free(&r);}}if(!s->complete)continue;x=(float)(s->x-Fusion_OriginX)+.5f;y=s->y+.5f;z=(float)(s->z-Fusion_OriginZ)+.5f;if(x<0||z<0||x>=World.Width||z>=World.Length)continue;if(!s->tex)s->tex=Gfx_CreateTexture(&s->bmp,0,false);if(s->kind==3){RenderHead(s,x,y,z);continue;}if(s->kind==0){angle=(s->dir&3)*MATH_PI/2;hw=hh=.49f;offset=-.43f;}else{angle=(s->dir&15)*MATH_PI/8;hw=.30f;hh=.61f;y+=s->kind==1?.50f:.0f;offset=s->kind==2?-.41f:.09f;}nx=-Math_SinF(angle);nz=Math_CosF(angle);x+=nx*offset;z+=nz*offset;dx=-nz*hw;dz=nx*hw;Vert(&verts[0],x-dx,y+hh,z-dz,0,0,PACKEDCOL_WHITE);Vert(&verts[1],x+dx,y+hh,z+dz,1,0,PACKEDCOL_WHITE);Vert(&verts[2],x+dx,y-hh,z+dz,1,1,PACKEDCOL_WHITE);Vert(&verts[3],x-dx,y-hh,z-dz,0,1,PACKEDCOL_WHITE);Quad(s->tex,verts);} }
void FusionDecor_Cape(struct Entity* e){int id;struct Cape* c;struct HttpRequest r;struct Stream stream;struct Bitmap bmp;struct VertexTextured verts[4];PackedCol col;float sway;if(!Fusion_Ready)return;for(id=0;id<256;id++)if(Entities.List[id]==e)break;if(id==256)return;c=&capes[id];if(c->req&&Http_GetResult(c->req,&r)){c->req=0;if(r.success){Stream_ReadonlyMemory(&stream,r.data,r.size);if(!Png_Decode(&bmp,&stream)){if(bmp.width==64&&bmp.height==32)c->bmp=bmp;else Mem_Free(bmp.scan0);}}HttpRequest_Free(&r);}if(!c->bmp.scan0)return;if(!c->tex)c->tex=Gfx_CreateTexture(&c->bmp,0,false);col=e->VTABLE->GetCol(e);sway=.18f+.14f*Math_AbsF(Math_SinF(e->Anim.LeftLegX));/* Local model coordinates, back face of torso. */Vert(&verts[0],-.3125f,1.49f,.18f,1/64.0f,1/32.0f,col);Vert(&verts[1],.3125f,1.49f,.18f,11/64.0f,1/32.0f,col);Vert(&verts[2],.3125f,.49f,.18f+sway,11/64.0f,17/32.0f,col);Vert(&verts[3],-.3125f,.49f,.18f+sway,1/64.0f,17/32.0f,col);Gfx_SetFaceCulling(false);Quad(c->tex,verts);}
