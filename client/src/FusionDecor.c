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
struct Surface { struct Bitmap bmp; GfxResourceID tex; int x,y,z,kind,dir,received; cc_bool complete; };
struct Cape { struct Bitmap bmp; GfxResourceID tex; int req; char url[64]; };
static struct Surface surfaces[SURFACES];
static struct Cape capes[256];
static GfxResourceID vb;
static void DropSurface(struct Surface* s) { Gfx_DeleteTexture(&s->tex); Mem_Free(s->bmp.scan0); Mem_Set(s,0,sizeof(*s)); }
static void DropCape(struct Cape* c){if(c->req)Http_TryCancel(c->req);Gfx_DeleteTexture(&c->tex);Mem_Free(c->bmp.scan0);Mem_Set(c,0,sizeof(*c));}
void FusionDecor_Reset(void){int i;for(i=0;i<SURFACES;i++)DropSurface(&surfaces[i]);for(i=0;i<256;i++)DropCape(&capes[i]);Gfx_DeleteVb(&vb);}
void FusionDecor_Lost(void){int i;for(i=0;i<SURFACES;i++)Gfx_DeleteTexture(&surfaces[i].tex);for(i=0;i<256;i++)Gfx_DeleteTexture(&capes[i].tex);Gfx_DeleteVb(&vb);}
void FusionDecor_Packet(cc_uint8* p){int id=p[1],i,n,offset,w,h,v;struct Surface* s;struct Cape* c;cc_string url,old,prefix;char raw[64];if(p[0]==45){c=&capes[id];for(i=0;i<61&&p[i+2];i++)raw[i]=p[i+2];raw[i]=0;url=String_FromReadonly(raw);old=String_FromReadonly(c->url);if(String_Equals(&url,&old))return;DropCape(c);prefix=String_FromReadonly("http://127.0.0.1:");if(!String_CaselessStarts(&url,&prefix))return;{int j=prefix.length,k;while(raw[j]>='0'&&raw[j]<='9')j++;if(j==prefix.length||raw[j]!='/'||raw[j+1]!='s'||raw[j+2]!='/'||i-j!=23)return;for(k=j+3;k<i;k++)if(!((raw[k]>='0'&&raw[k]<='9')||(raw[k]>='a'&&raw[k]<='f')))return;}/* Only our loopback image bridge. */Mem_Copy(c->url,raw,i+1);c->req=Http_AsyncGetData(&url,0);return;}if(id>=SURFACES)return;s=&surfaces[id];switch(p[0]){
 case 46:DropSurface(s);w=p[16];h=p[17];if(!((w==32&&h==64)||(w==128&&h==128))||p[2]>2)return;s->kind=p[2];s->dir=p[3];s->x=(cc_int32)Mem_ReadU32_BE(p+4);s->y=(cc_int32)Mem_ReadU32_BE(p+8);s->z=(cc_int32)Mem_ReadU32_BE(p+12);if(s->y<0||s->y>255||s->x<-30000001||s->x>30000001||s->z<-30000001||s->z>30000001)return;Bitmap_Allocate(&s->bmp,w,h);break;
 case 47:if(!s->bmp.scan0||s->complete)return;offset=Mem_ReadU16_BE(p+2);n=p[4];if(offset!=s->received||n<1||n>29||offset+n>s->bmp.width*s->bmp.height){DropSurface(s);return;}for(i=0;i<n;i++){v=Mem_ReadU16_BE(p+5+i*2);s->bmp.scan0[offset+i]=BitmapCol_Make(((v>>11)&31)*255/31,((v>>5)&63)*255/63,(v&31)*255/31,255);}s->received+=n;break;
 case 48:if(s->bmp.scan0&&s->received==s->bmp.width*s->bmp.height)s->complete=true;else DropSurface(s);break;
 case 49:DropSurface(s);break;
 }}
static void Vert(struct VertexTextured* v,float x,float y,float z,float u,float t,PackedCol col){v->x=x;v->y=y;v->z=z;v->U=u;v->V=t;v->Col=col;}
static void Quad(GfxResourceID tex,struct VertexTextured* verts){if(!tex)return;Gfx_SetVertexFormat(VERTEX_FORMAT_TEXTURED);if(!vb)vb=Gfx_CreateScratchVb(VERTEX_FORMAT_TEXTURED,4);Gfx_BindTexture(tex);Gfx_BindVb(vb);Gfx_SetScratchVbData(vb,verts,4);Gfx_DrawVb_IndexedTris(4);}
void FusionDecor_Render(void){int i;float x,y,z,angle,nx,nz,dx,dz,hw,hh,offset;struct Surface* s;struct VertexTextured verts[4];if(!Fusion_Ready||!Fusion_ChunkEpoch||!World.Loaded)return;Gfx_SetTexturing(true);Gfx_SetFaceCulling(false);for(i=0;i<SURFACES;i++){s=&surfaces[i];if(!s->complete)continue;x=(float)(s->x-Fusion_OriginX)+.5f;y=s->y+.5f;z=(float)(s->z-Fusion_OriginZ)+.5f;if(x<0||z<0||x>=World.Width||z>=World.Length)continue;if(!s->tex)s->tex=Gfx_CreateTexture(&s->bmp,0,false);if(s->kind==0){angle=(s->dir&3)*MATH_PI/2;hw=hh=.49f;offset=-.43f;}else{angle=(s->dir&15)*MATH_PI/8;hw=.30f;hh=.61f;y+=s->kind==1?.50f:.0f;offset=s->kind==2?-.41f:.09f;}nx=-Math_SinF(angle);nz=Math_CosF(angle);x+=nx*offset;z+=nz*offset;dx=-nz*hw;dz=nx*hw;Vert(&verts[0],x-dx,y+hh,z-dz,0,0,PACKEDCOL_WHITE);Vert(&verts[1],x+dx,y+hh,z+dz,1,0,PACKEDCOL_WHITE);Vert(&verts[2],x+dx,y-hh,z+dz,1,1,PACKEDCOL_WHITE);Vert(&verts[3],x-dx,y-hh,z-dz,0,1,PACKEDCOL_WHITE);Quad(s->tex,verts);} }
void FusionDecor_Cape(struct Entity* e){int id;struct Cape* c;struct HttpRequest r;struct Stream stream;struct Bitmap bmp;struct VertexTextured verts[4];PackedCol col;float sway;if(!Fusion_Ready)return;for(id=0;id<256;id++)if(Entities.List[id]==e)break;if(id==256)return;c=&capes[id];if(c->req&&Http_GetResult(c->req,&r)){c->req=0;if(r.success){Stream_ReadonlyMemory(&stream,r.data,r.size);if(!Png_Decode(&bmp,&stream)){if(bmp.width==64&&bmp.height==32)c->bmp=bmp;else Mem_Free(bmp.scan0);}}HttpRequest_Free(&r);}if(!c->bmp.scan0)return;if(!c->tex)c->tex=Gfx_CreateTexture(&c->bmp,0,false);col=e->VTABLE->GetCol(e);sway=.18f+.14f*Math_AbsF(Math_SinF(e->Anim.LeftLegX));/* Local model coordinates, back face of torso. */Vert(&verts[0],-.3125f,1.49f,.18f,1/64.0f,1/32.0f,col);Vert(&verts[1],.3125f,1.49f,.18f,11/64.0f,1/32.0f,col);Vert(&verts[2],.3125f,.49f,.18f+sway,11/64.0f,17/32.0f,col);Vert(&verts[3],-.3125f,.49f,.18f+sway,1/64.0f,17/32.0f,col);Gfx_SetFaceCulling(false);Quad(c->tex,verts);}
