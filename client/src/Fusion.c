/* CubeFusion native Java inventory and HUD. Original code, BSD-3-Clause. */
#include "Fusion.h"
#include "FusionDecor.h"
#include "FusionBaked.h"
#include "FusionContainers.h"
#include "MapRenderer.h"
#include "Stream.h"
#include "FusionChunks.h"
#include "Gui.h"
#include "Screens.h"
#include "Graphics.h"
#include "Drawer2D.h"
#include "String_.h"
#include "Inventory.h"
#include "Protocol.h"
#include "Server.h"
#include "Input.h"
#include "Window.h"
#include "Platform.h"
#include "Event.h"
#include "Funcs.h"
#include "Constants.h"
#include "Block.h"
#include "TexturePack.h"
#include "Game.h"
#include "Picking.h"
#include "Entity.h"
#include "Physics.h"
#include "ExtMath.h"
#include "Utils.h"
#define FUSION_CHANNEL 201
#define MAX_SLOTS 128
#define PAGE_SIZE 45
#define COLS 9
#define CELL_W 74
#define CELL_H 35
#define PANEL_W (COLS*CELL_W+20)
#define PAGESIZE 45
struct FItem { cc_uint16 id, damage; cc_uint8 count; BlockID block; char name[56]; };
struct FState { cc_bool ready, models; cc_uint8 mode, held, hp, food, window, count, pending, kind; char title[56]; struct FItem slots[MAX_SLOTS], hotbar[9], cursor; };
static struct FState state, incoming;
static struct FItem creative[PAGE_SIZE];
static int page, pages, creativeCount, scrollRow, hoverSlot=-1;
static cc_bool receiving,creativeReceiving;
static cc_bool creativeView, shown, suppressClose, released, panelDirty, hudDirty=true;
cc_bool Fusion_Ready, Fusion_Models, Fusion_Sneaking;
static cc_bool freshLeft,freshRight,usedEntityLeft,usedEntityRight;
static int moveFlags,xpLevel,xpBar,armorPoints;
static int furnaceValues[10],digProgress,airTicks=300;
static float effectSpeed=1.0f,effectJump=0.42f;
static Vec3 knockback, explosion;static cc_bool knockbackPending;
static struct Screen screen,deathScreen;
static cc_bool deathShown,respawnSent;
static double hurtTime=-10;
static void UpdateDeathScreen(void);
static struct Texture panel, hud, cursorTex, sidebar;
static char sidebarLines[16][64], sidebarIncoming[16][64];
static int sidebarCount;static cc_bool sidebarDirty=true;
static struct Bitmap itemAtlas, javaWidgets, javaIcons, javaInventory, javaCrafting, javaChest, javaFurnace;
static struct Bitmap extraGui[8];
static struct FusionContainerLayout extraLayout;
static struct FontDesc font;
static cc_bool fontReady;
static int panelX,panelY,panelW,panelH,cellW,cellH,visibleRows;
static int uiScale, panelKind, slotX[MAX_SLOTS],slotY[MAX_SLOTS];
static void Send(int type,int a,int b,int c,int d,int e,int f) {
 cc_uint8 p[64]={0};p[0]=type;p[1]=a;p[2]=b;p[3]=c;p[4]=d;p[5]=e;p[6]=f;CPE_SendPluginMessage(FUSION_CHANNEL,p);
}
static void CopyName(char* dst,const cc_uint8* src,int n) {int i;for(i=0;i<n-1&&src[i];i++){cc_uint8 c=src[i];dst[i]=(c!='&')?c:'?';}dst[i]=0;}
static void ReadItem(struct FItem* i,cc_uint8* p) {i->id=(p[2]<<8)|p[3];i->damage=(p[4]<<8)|p[5];i->count=p[6];i->block=p[7]|(p[63]<<8);CopyName(i->name,p+8,56);}
static int Cursor(float n){return n<=0?0:n>=1?15:(int)(n*16);}
void Fusion_Interact(cc_bool dig){struct RayTracer* r=&Game_SelectedPos;cc_uint8 p[64]={0};cc_bool fresh=dig?freshLeft:freshRight;static const cc_uint8 faces[]={4,5,2,3,0,1};if(!Fusion_Ready||state.hp==0)return;if((dig?usedEntityLeft:usedEntityRight))return;
 if(dig?freshLeft:freshRight){struct Entity* self=&Entities.CurPlayer->Base;Vec3 eye=Entity_GetEyePosition(self),dir=Vec3_GetDirVector(self->Yaw*MATH_DEG2RAD,self->Pitch*MATH_DEG2RAD),diff;int i,target=-1;float near=state.mode==1?4.5f:3.0f,t0,t1;if(r->valid){Vec3_Sub(&diff,&r->intersect,&eye);near=min(near,Math_SqrtF(Vec3_LengthSquared(&diff)));}for(i=0;i<127;i++){struct Entity* e=Entities.List[i];if(!e||!Intersection_RayIntersectsRotatedBox(eye,dir,e,&t0,&t1)||t0<0||t0>near)continue;near=t0;target=i;}if(dig)freshLeft=false;else freshRight=false;if(target>=0){Send(27,target,dig?1:0,0,0,0,0);if(dig)usedEntityLeft=true;else usedEntityRight=true;return;}}p[0]=dig?25:24;p[13]=fresh;if(r->valid&&r->pos.x>=0&&r->pos.x<256&&r->pos.y>=0&&r->pos.y<256&&r->pos.z>=0&&r->pos.z<256&&r->closest<6){p[1]=1;p[2]=r->pos.x;p[3]=r->pos.y;p[4]=r->pos.z;p[5]=faces[r->closest];p[6]=Cursor(r->intersect.x-r->pos.x);p[7]=Cursor(r->intersect.y-r->pos.y);p[8]=Cursor(r->intersect.z-r->pos.z);}Mem_WriteU32_BE(p+9,Fusion_ChunkEpoch);CPE_SendPluginMessage(FUSION_CHANNEL,p);}
void Fusion_CancelDig(void){freshLeft=usedEntityLeft=false;if(Fusion_Ready)Send(26,0,0,0,0,0,0);}
void Fusion_BeginClick(cc_bool dig){if(dig){freshLeft=true;usedEntityLeft=false;if(Fusion_Ready)Entities.CurPlayer->Base.Anim.FusionSwingStart=Game.Time;}else{freshRight=true;usedEntityRight=false;}}
void Fusion_EndUse(void){freshRight=usedEntityRight=false;if(Fusion_Ready)Send(29,0,0,0,0,0,0);}
void Fusion_Drop(cc_bool stack){if(Fusion_Ready)Send(30,stack,0,0,0,0,0);}
void Fusion_Movement(void){int flags;if(!Fusion_Ready)return;Fusion_Sneaking=!Gui.InputGrab&&Input_IsShiftPressed();flags=(Fusion_Sneaking?1:0)|(!Gui.InputGrab&&!Fusion_Sneaking&&Input_IsCtrlPressed()&&(state.food>6||state.mode==1)?2:0)|(Entities.CurPlayer->Hacks.Flying?4:0);if(flags!=moveFlags){moveFlags=flags;Send(28,flags,0,0,0,0,0);}if(knockbackPending){Entities.CurPlayer->Base.Velocity=knockback;knockbackPending=false;}Entities.CurPlayer->Base.Velocity.x+=explosion.x;Entities.CurPlayer->Base.Velocity.y+=explosion.y;Entities.CurPlayer->Base.Velocity.z+=explosion.z;Vec3_Set(explosion,0,0,0);}
void Fusion_SendPosition(void){struct Entity* e=&Entities.CurPlayer->Base;cc_uint8 p[64]={0};float yaw=e->Yaw-180.0f,pitch=e->Pitch;if(!Fusion_Ready)return;if(pitch>180)pitch-=360;p[0]=32;Mem_WriteU32_BE(p+1,(cc_int32)(e->Position.x*4096));Mem_WriteU32_BE(p+5,(cc_int32)(e->Position.y*4096));Mem_WriteU32_BE(p+9,(cc_int32)(e->Position.z*4096));Mem_WriteU32_BE(p+13,(cc_int32)(yaw*4096));Mem_WriteU32_BE(p+17,(cc_int32)(pitch*4096));p[21]=e->OnGround;Mem_WriteU32_BE(p+22,Fusion_ChunkEpoch);CPE_SendPluginMessage(FUSION_CHANNEL,p);}
float Fusion_MoveScale(void){return !Fusion_Ready?1.0f:effectSpeed*(moveFlags&1?0.3f:moveFlags&2?1.3f:1.0f);}
float Fusion_JumpSpeed(void){return effectJump;}
cc_bool Fusion_Sprinting(void){return Fusion_Ready&&(moveFlags&2)!=0;}
void Fusion_AtlasChanged(void){hudDirty=panelDirty=true;}
void Fusion_HUDLost(void) {FusionDecor_Lost();Gfx_DeleteTexture(&hud.ID);Gfx_DeleteTexture(&sidebar.ID);sidebarDirty=hudDirty=true;}
void Fusion_Reset(void) {if(deathShown)Gui_Remove(&deathScreen);hurtTime=-10;FusionDecor_Reset();Fusion_ChunkReset();receiving=creativeReceiving=false;Fusion_Ready=Fusion_Models=Fusion_Sneaking=false;moveFlags=xpLevel=xpBar=armorPoints=digProgress=0;airTicks=300;Mem_Set(furnaceValues,0,sizeof(furnaceValues));effectSpeed=1.0f;effectJump=0.42f;sidebarCount=0;Mem_Set(sidebarLines,0,sizeof(sidebarLines));Mem_Set(sidebarIncoming,0,sizeof(sidebarIncoming));knockbackPending=false;Vec3_Set(explosion,0,0,0);freshLeft=freshRight=usedEntityLeft=usedEntityRight=false;suppressClose=true;if(shown)Gui_Remove(&screen);suppressClose=false;Mem_Set(&state,0,sizeof(state));Mem_Set(&incoming,0,sizeof(incoming));Fusion_HUDLost();}
void Fusion_SelectSlot(int slot) {if(!Fusion_Ready||slot<0||slot>8)return;state.held=slot;hudDirty=true;Send(16,slot,0,0,0,0,0);}
void Fusion_Packet(cc_uint8* p) {
 int idx=p[1],oldWindow,i;if(p[0]>=45&&p[0]<=50){FusionDecor_Packet(p);return;}if(p[0]>=39&&p[0]<=44){Fusion_ChunkPacket(p);return;}switch(p[0]){
 case 1:receiving=true;Mem_Set(&incoming,0,sizeof(incoming));incoming.ready=p[1]!=0;incoming.mode=p[2];incoming.held=p[3]<9?p[3]:0;incoming.hp=p[4];incoming.food=p[5];incoming.window=p[6];incoming.count=p[7]<=MAX_SLOTS?p[7]:MAX_SLOTS;incoming.pending=p[8];incoming.models=p[63]!=0;incoming.kind=p[62];CopyName(incoming.title,p+9,56);break;
 case 2:if(receiving&&idx<MAX_SLOTS)ReadItem(&incoming.slots[idx],p);break;
 case 3:if(receiving&&idx<9)ReadItem(&incoming.hotbar[idx],p);break;
 case 4:if(receiving)ReadItem(&incoming.cursor,p);break;
 case 5:if(!receiving)break;receiving=false;oldWindow=state.window;if(state.ready&&incoming.ready&&state.hp!=255&&incoming.hp<state.hp)hurtTime=Game.Time;state=incoming;Fusion_Ready=state.ready;Fusion_Models=state.ready&&state.models;panelDirty=hudDirty=true;if(!Fusion_Ready){Fusion_Reset();return;}UpdateDeathScreen();Inventory.Offset=0;for(i=0;i<9;i++)Inventory.Table[i]=state.hotbar[i].block<BLOCK_COUNT?state.hotbar[i].block:0;Inventory.SelectedIndex=state.held;Event_RaiseVoid(&UserEvents.HeldBlockChanged);if(state.mode!=1)creativeView=false;if(oldWindow!=state.window){Mem_Set(furnaceValues,0,sizeof(furnaceValues));creativeView=false;scrollRow=0;if(state.window){if(shown){suppressClose=true;Gui_Remove(&screen);suppressClose=false;}Fusion_ShowInventory();}else if(shown){suppressClose=true;Gui_Remove(&screen);suppressClose=false;}}break;
 case 6:if(!Fusion_Ready||state.mode!=1)break;creativeReceiving=true;page=p[1];pages=p[2];creativeCount=p[3]<=PAGE_SIZE?p[3]:PAGE_SIZE;Mem_Set(creative,0,sizeof(creative));break;
 case 7:if(creativeReceiving&&idx<PAGE_SIZE)ReadItem(&creative[idx],p);break;
 case 8:if(creativeReceiving){creativeReceiving=false;panelDirty=true;}break;
 case 9:if(Fusion_Ready){knockback.x=(cc_int16)((p[1]<<8)|p[2])/8000.0f;knockback.y=(cc_int16)((p[3]<<8)|p[4])/8000.0f;knockback.z=(cc_int16)((p[5]<<8)|p[6])/8000.0f;knockbackPending=true;}break;
 case 51:if(idx<16){int j;for(j=0;j<60&&p[2+j];j++)sidebarIncoming[idx][j]=p[2+j];sidebarIncoming[idx][j]=0;}break;
 case 52:sidebarCount=min(16,idx);Mem_Copy(sidebarLines,sidebarIncoming,sizeof(sidebarLines));sidebarDirty=true;break;
 case 57:if(state.window&&p[1]==state.window&&p[2]<10){furnaceValues[p[2]]=(p[3]<<8)|p[4];panelDirty=true;}break;
 case 58:digProgress=min(100,p[1]);break;
 case 59:airTicks=min(300,(p[1]<<8)|p[2]);hudDirty=true;break;
 case 56:effectSpeed=((p[1]<<8)|p[2])/1000.0f;effectJump=((p[3]<<8)|p[4])/1000.0f;break;
 case 55:if(Fusion_Ready&&Entities.List[idx])Entities.List[idx]->Anim.FusionSwingStart=Game.Time;break;
 case 54:armorPoints=min(20,idx);hudDirty=true;break;
 case 53:if(Fusion_Ready){explosion.x+=(cc_int16)((p[1]<<8)|p[2])/8000.0f;explosion.y+=(cc_int16)((p[3]<<8)|p[4])/8000.0f;explosion.z+=(cc_int16)((p[5]<<8)|p[6])/8000.0f;}break;
 case 10:xpBar=p[1];xpLevel=(p[2]<<8)|p[3];hudDirty=true;break;
 case 11:if(Fusion_Ready){char raw[64];cc_string skin;CopyName(raw,p+1,63);skin=String_FromReadonly(raw);Entity_SetSkin(&Entities.CurPlayer->Base,&skin);}break;
 }
}
static void DrawLabel(struct Context2D* ctx,const char* str,int x,int y,int width) {struct DrawTextArgs a;cc_string s=String_FromReadonly(str);if(width<1)return;DrawTextArgs_Make(&a,&s,&font,false);Drawer2D_DrawClippedText(ctx,&a,x,y,width);}
struct FusionBakedModel Fusion_Baked[BLOCK_COUNT];
int Fusion_BakedMaxTexture;
static void ClearBaked(void) { int i; for(i=0;i<BLOCK_COUNT;i++){Mem_Free(Fusion_Baked[i].quads);Fusion_Baked[i].quads=NULL;Fusion_Baked[i].count=0;} Fusion_BakedMaxTexture=0; }
static void BakedModels(struct Stream* stream,const cc_string* name) {
 cc_uint8 h[6],buf[44];int n,i,j,k,id,count,tex,maxTex=0;struct FusionQuad* q; (void)name;
 ClearBaked();if(Stream_Read(stream,h,6)||h[0]!='C'||h[1]!='F'||h[2]!='M'||h[3]!='1')goto bad;
 n=Mem_ReadU16_LE(h+4);if(n>BLOCK_COUNT-1)goto bad;
 for(i=0;i<n;i++){
  if(Stream_Read(stream,h,4))goto bad;id=Mem_ReadU16_LE(h);count=Mem_ReadU16_LE(h+2);
  if(id<=0||id>=BLOCK_COUNT||count<1||count>96||Fusion_Baked[id].quads)goto bad;
  q=(struct FusionQuad*)Mem_TryAlloc(count,sizeof(*q));if(!q)goto bad;
  Fusion_Baked[id].quads=q;Fusion_Baked[id].count=count;
  for(j=0;j<count;j++){
   if(Stream_Read(stream,buf,44))goto bad;tex=Mem_ReadU16_LE(buf);if(tex>=Atlas2D.RowsCount*16||buf[2]>=6||buf[3])goto bad;
   q[j].tex=tex;q[j].face=buf[2];q[j].flags=0;maxTex=max(maxTex,tex);
   for(k=0;k<20;k++){q[j].p[k]=(cc_int16)Mem_ReadU16_LE(buf+4+k*2);if(q[j].p[k]<-512||q[j].p[k]>768)goto bad;}
  }
 }
 Fusion_BakedMaxTexture=maxTex;MapRenderer_Refresh();return;
 bad:ClearBaked();MapRenderer_Refresh();
}
static struct TextureEntry bakedEntry={"fusion-models.bin",BakedModels};
static void FreeBitmap(struct Bitmap* bmp){Mem_Free(bmp->scan0);bmp->scan0=NULL;}
void Fusion_FreeTextures(void){int i;for(i=0;i<8;i++)FreeBitmap(&extraGui[i]);ClearBaked();FreeBitmap(&itemAtlas);FreeBitmap(&javaWidgets);FreeBitmap(&javaIcons);FreeBitmap(&javaInventory);FreeBitmap(&javaCrafting);FreeBitmap(&javaChest);FreeBitmap(&javaFurnace);Fusion_AtlasChanged();}
static void LoadBitmap(struct Bitmap* dest,struct Stream* stream,int w,int h){struct Bitmap bmp;if(Png_Decode(&bmp,stream))return;if(bmp.width!=w||bmp.height!=h){Mem_Free(bmp.scan0);return;}FreeBitmap(dest);*dest=bmp;Fusion_AtlasChanged();}
static void ItemsPng(struct Stream* stream,const cc_string* name){LoadBitmap(&itemAtlas,stream,512,256);}
static void WidgetsPng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaWidgets,stream,256,256);}
static void IconsPng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaIcons,stream,256,256);}
static void InventoryPng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaInventory,stream,256,256);}
static void CraftingPng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaCrafting,stream,256,256);}
static void ChestPng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaChest,stream,256,256);}
static void FurnacePng(struct Stream* stream,const cc_string* name){LoadBitmap(&javaFurnace,stream,256,256);}
static void ExtraGui0(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[0],stream,256,256);}
static struct TextureEntry extraGuiEntry0={"fusion-dispenser.png",ExtraGui0};
static void ExtraGui1(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[1],stream,256,256);}
static struct TextureEntry extraGuiEntry1={"fusion-hopper.png",ExtraGui1};
static void ExtraGui2(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[2],stream,256,256);}
static struct TextureEntry extraGuiEntry2={"fusion-brewing_stand.png",ExtraGui2};
static void ExtraGui3(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[3],stream,256,256);}
static struct TextureEntry extraGuiEntry3={"fusion-enchanting_table.png",ExtraGui3};
static void ExtraGui4(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[4],stream,256,256);}
static struct TextureEntry extraGuiEntry4={"fusion-anvil.png",ExtraGui4};
static void ExtraGui5(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[5],stream,256,256);}
static struct TextureEntry extraGuiEntry5={"fusion-villager.png",ExtraGui5};
static void ExtraGui6(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[6],stream,256,256);}
static struct TextureEntry extraGuiEntry6={"fusion-beacon.png",ExtraGui6};
static void ExtraGui7(struct Stream* stream,const cc_string* name){LoadBitmap(&extraGui[7],stream,256,256);}
static struct TextureEntry extraGuiEntry7={"fusion-horse.png",ExtraGui7};
static struct TextureEntry furnaceEntry={"fusion-furnace.png",FurnacePng};
static struct TextureEntry itemsEntry={"fusion-items.png",ItemsPng}, widgetsEntry={"fusion-widgets.png",WidgetsPng}, iconsEntry={"fusion-icons.png",IconsPng}, invEntry={"fusion-inventory.png",InventoryPng}, craftEntry={"fusion-crafting.png",CraftingPng}, chestEntry={"fusion-chest.png",ChestPng};
void Fusion_RegisterTextures(void){TextureEntry_Register(&bakedEntry);TextureEntry_Register(&itemsEntry);TextureEntry_Register(&widgetsEntry);TextureEntry_Register(&iconsEntry);TextureEntry_Register(&invEntry);TextureEntry_Register(&craftEntry);TextureEntry_Register(&chestEntry);TextureEntry_Register(&furnaceEntry);TextureEntry_Register(&extraGuiEntry0);TextureEntry_Register(&extraGuiEntry1);TextureEntry_Register(&extraGuiEntry2);TextureEntry_Register(&extraGuiEntry3);TextureEntry_Register(&extraGuiEntry4);TextureEntry_Register(&extraGuiEntry5);TextureEntry_Register(&extraGuiEntry6);TextureEntry_Register(&extraGuiEntry7);}
static void Blit(struct Context2D* ctx,struct Bitmap* bmp,int sx,int sy,int w,int h,int dx,int dy,int scale){int x,y,xx,yy;BitmapCol color;if(!bmp->scan0||sx<0||sy<0||sx+w>bmp->width||sy+h>bmp->height)return;for(y=0;y<h*scale;y++){yy=dy+y;if(yy<0||yy>=ctx->height)continue;for(x=0;x<w*scale;x++){xx=dx+x;if(xx<0||xx>=ctx->width)continue;color=Bitmap_GetPixel(bmp,sx+x/scale,sy+y/scale);if(BitmapCol_A(color))Bitmap_GetPixel(&ctx->bmp,xx,yy)=color;}}}
static void IconFace(struct Context2D* ctx,BlockID b,int face,int x,int y,int size,float ox,float oy,float ux,float uy,float vx,float vy,int shade){
 int i,j,tx,ty,ts=Atlas2D.TileSize;float px,py,u,v,det=ux*vy-uy*vx;BitmapCol col;TextureLoc loc=Block_Tex(b,face);tx=Atlas2D_TileX(loc)*ts;ty=Atlas2D_TileY(loc)*ts;
 if(ts<1||tx+ts>Atlas2D.Bmp.width||ty+ts>Atlas2D.Bmp.height)return;
 for(j=0;j<size;j++)for(i=0;i<size;i++){px=(i+0.5f)/size-ox;py=(j+0.5f)/size-oy;u=(px*vy-py*vx)/det;v=(py*ux-px*uy)/det;if(u<0||u>=1||v<0||v>=1)continue;col=Bitmap_GetPixel(&Atlas2D.Bmp,tx+(int)(u*ts),ty+(int)(v*ts));if(BitmapCol_A(col))Bitmap_GetPixel(&ctx->bmp,x+i,y+j)=BitmapCol_Make(BitmapCol_R(col)*shade/255,BitmapCol_G(col)*shade/255,BitmapCol_B(col)*shade/255,BitmapCol_A(col));}
}
static cc_bool DrawIcon(struct Context2D* ctx,struct FItem* it,int x,int y,int size) {
 int u,v,tx,ty,ts;TextureLoc loc;BitmapCol color;struct Bitmap* bmp;cc_bool drew=false;
 if(size<1||x<0||y<0||x+size>ctx->width||y+size>ctx->height)return false;
 if(it->block&&it->block<BLOCK_COUNT&&Atlas2D.Bmp.scan0&&Atlas2D.TileSize>0&&Blocks.FullOpaque[it->block]){
  IconFace(ctx,it->block,FACE_XMIN,x,y,size,.06f,.26f,.44f,.22f,0,.48f,190);IconFace(ctx,it->block,FACE_ZMAX,x,y,size,.50f,.48f,.44f,-.22f,0,.48f,225);IconFace(ctx,it->block,FACE_YMAX,x,y,size,.06f,.26f,.44f,-.22f,.44f,.22f,255);return true;
 }
 if(it->block&&it->block<BLOCK_COUNT&&Atlas2D.Bmp.scan0&&Atlas2D.TileSize>0){bmp=&Atlas2D.Bmp;ts=Atlas2D.TileSize;loc=Block_Tex(it->block,FACE_YMAX);tx=Atlas2D_TileX(loc)*ts;ty=Atlas2D_TileY(loc)*ts;}
 else if(it->id<512&&itemAtlas.scan0){bmp=&itemAtlas;ts=16;tx=(it->id%32)*16;ty=(it->id/32)*16;}
 else return false;
 if(tx+ts>bmp->width||ty+ts>bmp->height)return false;
 for(v=0;v<size;v++)for(u=0;u<size;u++){color=Bitmap_GetPixel(bmp,tx+u*ts/size,ty+v*ts/size);if(BitmapCol_A(color)>0){Bitmap_GetPixel(&ctx->bmp,x+u,y+v)=color;drew=true;}}
 return drew;
}
static void DrawNumber(struct Context2D* ctx,const char* prefix,int val,int x,int y,int width) {char buf[64];cc_string s;String_InitArray_NT(s,buf);String_AppendConst(&s,prefix);String_AppendInt(&s,val);s.buffer[s.length]=0;DrawLabel(ctx,buf,x,y,width);}
static int ItemCount(void){return creativeView?creativeCount:state.count;}
static void SlotPos(int i,int x,int y){if(i<MAX_SLOTS){slotX[i]=x*uiScale;slotY[i]=y*uiScale;}}
static void Layout(void* obj) {
 int i,j,rows,n=ItemCount(),h,w=176,x,y;
 for(i=0;i<MAX_SLOTS;i++)slotX[i]=slotY[i]=-1;
 panelKind=creativeView?3:!state.window?1:state.kind==1?2:state.kind==2?4:state.kind==3?5:0;
 if(!creativeView&&state.window&&Fusion_ContainerLayout(state.kind,n,&extraLayout))panelKind=state.kind+2;
 rows=max(1,(n+8)/9);if(panelKind==4)rows=max(1,min(6,(n-36)/9));
 h=panelKind==1||panelKind==2||panelKind==5?166:panelKind==4?114+18*rows:panelKind==3?130:min(220,50+18*rows);
 if(panelKind>=6){w=extraLayout.w;h=extraLayout.h;}
 uiScale=(Window_Main.Width>=w*2+8&&Window_Main.Height>=h*2+16)?2:1;
 panelW=w*uiScale;panelH=h*uiScale;panelX=(Window_Main.Width-panelW)/2;panelY=(Window_Main.Height-panelH)/2;cellW=cellH=18*uiScale;
 visibleRows=panelKind==3?5:max(1,(h-45)/18);
 if(panelKind==1){SlotPos(0,144,36);for(i=0;i<4;i++){SlotPos(1+i,88+(i%2)*18,26+(i/2)*18);SlotPos(5+i,8,8+18*i);}for(i=9;i<36;i++)SlotPos(i,8+((i-9)%9)*18,84+((i-9)/9)*18);for(i=36;i<45;i++)SlotPos(i,8+(i-36)*18,142);}
 else if(panelKind==2){SlotPos(0,124,35);for(i=1;i<10;i++)SlotPos(i,30+((i-1)%3)*18,17+((i-1)/3)*18);for(i=10;i<37;i++)SlotPos(i,8+((i-10)%9)*18,84+((i-10)/9)*18);for(i=37;i<46;i++)SlotPos(i,8+(i-37)*18,142);}
 else if(panelKind==5){SlotPos(0,56,17);SlotPos(1,56,53);SlotPos(2,116,35);for(i=3;i<30;i++)SlotPos(i,8+((i-3)%9)*18,84+((i-3)/9)*18);for(i=30;i<39;i++)SlotPos(i,8+(i-30)*18,142);}
 else if(panelKind==4){int base=max(0,n-36);for(i=0;i<base;i++)SlotPos(i,8+(i%9)*18,18+(i/9)*18);for(j=0;j<27;j++)SlotPos(base+j,8+(j%9)*18,31+rows*18+(j/9)*18);for(j=0;j<9;j++)SlotPos(base+27+j,8+j*18,89+rows*18);}
 else if(panelKind>=6){for(i=0;i<n;i++){Fusion_ContainerSlot(state.kind,&extraLayout,i,&x,&y);SlotPos(i,x,y);}}
 else {scrollRow=min(scrollRow,max(0,rows-visibleRows));for(i=0;i<visibleRows*9;i++){j=i+scrollRow*9;if(j<n)SlotPos(j,8+(i%9)*18,22+(i/9)*18);}}
 panelDirty=true;
}
static void SlotBackground(struct Context2D* ctx,int x,int y,int s){Context2D_Clear(ctx,BitmapCol_Make(73,73,73,255),x-s,y-s,18*s,18*s);Context2D_Clear(ctx,BitmapCol_Make(139,139,139,255),x,y,16*s,16*s);Context2D_Clear(ctx,BitmapCol_Make(255,255,255,255),x+16*s,y,1*s,17*s);Context2D_Clear(ctx,BitmapCol_Make(255,255,255,255),x,y+16*s,17*s,1*s);}
static void BuildPanel(void) {
 struct Context2D ctx;int i,x,y,s,rows;struct FItem* it;cc_bool textured=false;char buf[128];cc_string text;
 if(!fontReady)return;Layout(NULL);s=uiScale;Gfx_DeleteTexture(&panel.ID);Context2D_Alloc(&ctx,panelW,panelH);
 Context2D_Clear(&ctx,BitmapCol_Make(31,31,31,255),0,0,panelW,panelH);Context2D_Clear(&ctx,BitmapCol_Make(198,198,198,255),s,s,panelW-2*s,panelH-2*s);Context2D_Clear(&ctx,BitmapCol_Make(255,255,255,255),s,s,panelW-3*s,s);Context2D_Clear(&ctx,BitmapCol_Make(255,255,255,255),s,s,s,panelH-3*s);
 if(panelKind==1&&javaInventory.scan0){Blit(&ctx,&javaInventory,0,0,176,166,0,0,s);textured=true;}
 if(panelKind==2&&javaCrafting.scan0){Blit(&ctx,&javaCrafting,0,0,176,166,0,0,s);textured=true;}
 if(panelKind==5&&javaFurnace.scan0){Blit(&ctx,&javaFurnace,0,0,176,166,0,0,s);textured=true;}
 if(panelKind==4&&javaChest.scan0){rows=max(1,min(6,(state.count-36)/9));Blit(&ctx,&javaChest,0,0,176,17+18*rows,0,0,s);Blit(&ctx,&javaChest,0,126,176,96,0,(17+18*rows)*s,s);textured=true;}
 if(panelKind>=6&&extraGui[state.kind-4].scan0){Blit(&ctx,&extraGui[state.kind-4],0,0,extraLayout.w,extraLayout.h,0,0,s);textured=true;}
 if(panelKind==9&&state.kind==7){for(i=0;i<3;i++){int yy=(14+19*i)*s;if(!textured)Context2D_Clear(&ctx,BitmapCol_Make(110,95,62,255),60*s,yy,106*s,18*s);DrawNumber(&ctx,furnaceValues[i]>0?"Level ":"- ",furnaceValues[i],82*s,yy+4*s,78*s);}}
 if(panelKind==5){int flame=furnaceValues[1]>0?min(14,14*furnaceValues[0]/furnaceValues[1]):0,arrow=furnaceValues[3]>0?min(24,24*furnaceValues[2]/furnaceValues[3]):0;if(javaFurnace.scan0){if(flame)Blit(&ctx,&javaFurnace,176,14-flame,14,flame,56*s,(36+14-flame)*s,s);if(arrow)Blit(&ctx,&javaFurnace,176,14,arrow,17,79*s,34*s,s);}else{Context2D_Clear(&ctx,BitmapCol_Make(75,75,75,255),56*s,36*s,14*s,14*s);if(flame)Context2D_Clear(&ctx,BitmapCol_Make(240,135,30,255),56*s,(50-flame)*s,14*s,flame*s);Context2D_Clear(&ctx,BitmapCol_Make(90,90,90,255),79*s,40*s,24*s,5*s);if(arrow)Context2D_Clear(&ctx,BitmapCol_Make(225,225,225,255),79*s,40*s,arrow*s,5*s);}}
 for(i=0;i<ItemCount();i++){x=slotX[i];y=slotY[i];if(x<0||y<0||y+17*s>panelH)continue;it=creativeView?&creative[i]:&state.slots[i];if(!textured)SlotBackground(&ctx,x,y,s);if(i==hoverSlot)Context2D_Clear(&ctx,BitmapCol_Make(191,191,191,255),x,y,16*s,16*s);if(it->count){if(!DrawIcon(&ctx,it,x,y,16*s))DrawNumber(&ctx,"",it->id,x,y+2*s,16*s);if(it->count>1)DrawNumber(&ctx,"",it->count,x+5*s,y+8*s,12*s);}}
 if(panelKind>=6){DrawLabel(&ctx,state.title,8*s,4*s,(extraLayout.w-16)*s);DrawLabel(&ctx,"Inventory",extraLayout.invX*s,(extraLayout.invY-11)*s,160*s);}else if(panelKind==5){DrawLabel(&ctx,"Furnace",8*s,4*s,160*s);DrawLabel(&ctx,"Inventory",8*s,73*s,160*s);}else if(panelKind==1){DrawLabel(&ctx,"Crafting",89*s,8*s,76*s);DrawLabel(&ctx,"Inventory",8*s,73*s,160*s);}else if(panelKind==2){DrawLabel(&ctx,"Crafting",8*s,4*s,160*s);DrawLabel(&ctx,"Inventory",8*s,73*s,160*s);}else if(panelKind==4){DrawLabel(&ctx,"Container",8*s,4*s,160*s);}else{DrawLabel(&ctx,creativeView?"Creative catalogue":state.title,8*s,5*s,160*s);}
 if(panelKind==3||panelKind==0){String_InitArray_NT(text,buf);if(creativeView){String_AppendConst(&text,"Page ");String_AppendInt(&text,page+1);String_AppendConst(&text,"/");String_AppendInt(&text,pages);}else String_AppendConst(&text,"Inventory");text.buffer[text.length]=0;DrawLabel(&ctx,buf,8*s,panelH-16*s,160*s);}
 Context2D_MakeTexture(&panel,&ctx);Context2D_Free(&ctx);panel.x=panelX;panel.y=panelY;
 Gfx_DeleteTexture(&cursorTex.ID);
 if(state.cursor.count|| (hoverSlot>=0&&hoverSlot<ItemCount())){
  it=state.cursor.count?&state.cursor:creativeView?&creative[hoverSlot]:&state.slots[hoverSlot];
  if(it->count){Context2D_Alloc(&ctx,state.cursor.count?24*s:170*s,state.cursor.count?24*s:16*s);if(state.cursor.count){DrawIcon(&ctx,it,0,0,16*s);if(it->count>1)DrawNumber(&ctx,"",it->count,5*s,8*s,18*s);}else{Context2D_Clear(&ctx,BitmapCol_Make(18,12,28,245),0,0,ctx.width,ctx.height);DrawLabel(&ctx,it->name,3*s,3*s,164*s);}Context2D_MakeTexture(&cursorTex,&ctx);Context2D_Free(&ctx);}
 }
 panelDirty=false;
}
static void Init(void* obj){shown=true;released=false;panelDirty=true;hoverSlot=-1;}
static void Lost(void* obj){Gfx_DeleteTexture(&panel.ID);Gfx_DeleteTexture(&cursorTex.ID);if(fontReady)Font_Free(&font);fontReady=false;}
static void Recreated(void* obj){Font_Make(&font,12,FONT_FLAGS_NONE);fontReady=true;panelDirty=true;}
static void Free(void* obj){shown=false;creativeView=false;if(Fusion_Ready&&!suppressClose)Send(18,state.window,0,0,0,0,0);}
static void Render(void* obj,float delta){if(panelDirty)BuildPanel();Gfx_Draw2DFlat(0,0,Window_Main.Width,Window_Main.Height,PackedCol_Make(0,0,0,120));if(panel.ID)Texture_Render(&panel);if(cursorTex.ID){cursorTex.x=max(0,min(Window_Main.Width-cursorTex.width,Pointers[0].x+8));cursorTex.y=max(0,min(Window_Main.Height-cursorTex.height,Pointers[0].y+8));Texture_Render(&cursorTex);}}
static void Page(int n){if(n<0)n=0;if(pages&&n>=pages)n=pages-1;scrollRow=0;hoverSlot=-1;Send(20,n,0,0,0,0,0);}
static int Click(void* obj,int id,int x,int y);
static int Key(void* obj,int key,struct InputDevice* dev){if(key==CCMOUSE_R){Click(obj,0,Pointers[0].x,Pointers[0].y);return true;}if((key==CCKEY_E||InputBind_Claims(BIND_INVENTORY,key,dev))&&released){Gui_Remove(&screen);return true;}if(key==CCKEY_ESCAPE){Gui_Remove(&screen);return true;}if(key==CCKEY_TAB&&state.mode==1&&!state.window){creativeView=!creativeView;scrollRow=0;hoverSlot=-1;panelDirty=true;if(creativeView)Page(0);Layout(NULL);return true;}if(creativeView&&key==CCKEY_PAGEUP)Page(page-1);if(creativeView&&key==CCKEY_PAGEDOWN)Page(page+1);if(!creativeView&&!state.pending&&hoverSlot>=0&&hoverSlot<ItemCount()){if(key>=CCKEY_1&&key<=CCKEY_9){state.pending=true;Send(33,state.window,hoverSlot,key-CCKEY_1,2,0,0);return true;}if(key==CCKEY_Q){state.pending=true;Send(33,state.window,hoverSlot,Input_IsCtrlPressed()?1:0,4,0,0);return true;}}if(key>=CCKEY_1&&key<=CCKEY_9)Inventory_SetSelectedIndex(key-CCKEY_1);return true;}
static void KeyUp(void* obj,int key,struct InputDevice* dev){if(key==CCKEY_E||InputBind_Claims(BIND_INVENTORY,key,dev))released=true;}
static int At(int x,int y){int i;x-=panelX;y-=panelY;for(i=0;i<ItemCount();i++)if(slotX[i]>=0&&x>=slotX[i]-uiScale&&x<slotX[i]+17*uiScale&&y>=slotY[i]-uiScale&&y<slotY[i]+17*uiScale)return i;return -1;}
static int Move(void* obj,int id,int x,int y){int i=At(x,y);if(i>=ItemCount())i=-1;if(i!=hoverSlot){hoverSlot=i;panelDirty=true;}return true;}
static int Click(void* obj,int id,int x,int y){int i=At(x,y);struct FItem* it;if(panelKind==9&&state.kind==7&&!state.pending&&!Input.Pressed[CCMOUSE_R]){int xx=(x-panelX)/uiScale,yy=(y-panelY)/uiScale;if(xx>=60&&xx<168&&yy>=14&&yy<71){int option=(yy-14)/19;if(furnaceValues[option]>0)Send(34,state.window,option,0,0,0,0);return TOUCH_TYPE_GUI;}}if(i<0||i>=ItemCount()){if(!creativeView&&!state.pending&&state.cursor.count&&(x<panelX||x>=panelX+panelW||y<panelY||y>=panelY+panelH)){state.pending=true;Send(33,state.window,255,Input.Pressed[CCMOUSE_R]?1:0,0,0,0);}return TOUCH_TYPE_GUI;}if(creativeView){it=&creative[i];if(it->count)Send(19,0,it->id>>8,it->id,it->damage>>8,it->damage,Input_IsShiftPressed()?1:64);}else if(!state.pending){state.pending=true;panelDirty=true;if(Input_IsShiftPressed())Send(33,state.window,i,Input.Pressed[CCMOUSE_R]?1:0,1,0,0);else Send(17,state.window,i,Input.Pressed[CCMOUSE_R]?1:0,0,0,0);}return TOUCH_TYPE_GUI;}
static int Scroll(void* obj,float delta){if(panelKind==1||panelKind==2||panelKind==4||panelKind>=5)return true;scrollRow=max(0,min(max(0,(ItemCount()+8)/9-visibleRows),scrollRow+(delta>0?-1:1)));panelDirty=true;return true;}
static int Pad(void* obj,struct PadAxisUpdate* upd){return false;}
static const struct ScreenVTABLE vtable={Init,Screen_NullUpdate,Free,Render,Screen_NullFunc,Key,KeyUp,Screen_TKeyPress,Screen_TText,Click,Screen_PointerUp,Move,Scroll,Layout,Lost,Recreated,Pad};
void Fusion_ShowInventory(void){if(!Fusion_Ready||shown||state.hp==0)return;Fusion_CancelDig();Fusion_EndUse();if(!state.window)Send(31,0,0,0,0,0,0);screen.VTABLE=&vtable;screen.grabsInput=true;screen.closable=true;screen.blocksWorld=false;creativeView=false;scrollRow=0;Gui_Add(&screen,GUI_PRIORITY_INVENTORY);}
void Fusion_HideInventory(void){if(shown)Gui_Remove(&screen);}
/* Modal Java death menu. No client-side respawn until server acknowledges it. */
static struct Texture deathTex;
static void DeathLost(void* obj){Gfx_DeleteTexture(&deathTex.ID);}
static void DeathRecreated(void* obj){struct Context2D ctx;struct FontDesc f;struct DrawTextArgs a;cc_string t;DeathLost(obj);Context2D_Alloc(&ctx,280,150);Font_Make(&f,18,FONT_FLAGS_NONE);t=String_FromReadonly("You died!");DrawTextArgs_Make(&a,&t,&f,true);Context2D_DrawText(&ctx,&a,(280-Drawer2D_TextWidth(&a))/2,12);Font_Free(&f);Font_Make(&f,12,FONT_FLAGS_NONE);for(int i=0;i<2;i++){int y=60+36*i;Context2D_Clear(&ctx,BitmapCol_Make(100,100,100,255),30,y,220,30);t=String_FromReadonly(i?"Disconnect":"Respawn");DrawTextArgs_Make(&a,&t,&f,true);Context2D_DrawText(&ctx,&a,(280-Drawer2D_TextWidth(&a))/2,y+7);}Font_Free(&f);Context2D_MakeTexture(&deathTex,&ctx);Context2D_Free(&ctx);}
static void DeathInit(void* obj){deathShown=true;respawnSent=false;}
static void DeathFree(void* obj){deathShown=false;}
static void DeathRender(void* obj,float delta){Gfx_Draw2DFlat(0,0,Window_Main.Width,Window_Main.Height,PackedCol_Make(110,0,0,125));deathTex.x=(Window_Main.Width-deathTex.width)/2;deathTex.y=(Window_Main.Height-deathTex.height)/2;if(deathTex.ID)Texture_Render(&deathTex);}
static void RequestRespawn(void){if(!respawnSent){respawnSent=true;Send(22,0,0,0,0,0,0);}}
static int DeathKey(void* obj,int key,struct InputDevice* dev){if(key==CCKEY_ENTER)RequestRespawn();return true;}
static int DeathClick(void* obj,int id,int x,int y){x-=deathTex.x;y-=deathTex.y;if(x>=30&&x<250){if(y>=60&&y<90)RequestRespawn();else if(y>=96&&y<126){cc_string msg=String_FromConst("/mc leave");Server.SendChat(&msg);}}return TOUCH_TYPE_GUI;}
static int DeathMove(void* obj,int id,int x,int y){return true;}
static int DeathScroll(void* obj,float delta){return true;}
static const struct ScreenVTABLE deathVtable={DeathInit,Screen_NullUpdate,DeathFree,DeathRender,Screen_NullFunc,DeathKey,KeyUp,Screen_TKeyPress,Screen_TText,DeathClick,Screen_PointerUp,DeathMove,DeathScroll,Screen_NullFunc,DeathLost,DeathRecreated,Pad};
static void UpdateDeathScreen(void){if(state.hp==0&&state.ready){if(!deathShown){if(shown){suppressClose=true;Gui_Remove(&screen);suppressClose=false;}deathScreen.VTABLE=&deathVtable;deathScreen.grabsInput=true;deathScreen.closable=false;deathScreen.blocksWorld=false;Gui_Add(&deathScreen,GUI_PRIORITY_MENU);}}else if(deathShown)Gui_Remove(&deathScreen);}

/* Minecraft layout in logical pixels; imported sprites optional. */
static void HudBox(struct Context2D* ctx,int x,int y,int w,int h,int s,BitmapCol c){Context2D_Clear(ctx,c,x*s,y*s,w*s,h*s);}
static void HudHeart(struct Context2D* ctx,int x,int y,int fill,int s){int a,b;static const char* shape[]={"0110110","1111111","1111111","0111110","0011100","0001000"};for(b=0;b<6;b++)for(a=0;a<7;a++)if(shape[b][a]=='1')HudBox(ctx,x+a+1,y+b+1,1,1,s,fill>=(a<4?1:2)?BitmapCol_Make(220,48,53,255):BitmapCol_Make(48,48,48,230));}
static void HudFood(struct Context2D* ctx,int x,int y,int fill,int s){HudBox(ctx,x+3,y+1,4,5,s,fill?BitmapCol_Make(181,104,44,255):BitmapCol_Make(52,47,41,230));HudBox(ctx,x+2,y+3,5,3,s,fill==2?BitmapCol_Make(195,126,59,255):BitmapCol_Make(80,62,49,255));HudBox(ctx,x+1,y+6,3,2,s,BitmapCol_Make(212,207,182,255));}
static void RenderSidebar(void){struct Context2D ctx;struct FontDesc f;struct DrawTextArgs a;cc_string t;int i,w=0,h,lineH=18;if(!sidebarCount)return;if(sidebarDirty){Gfx_DeleteTexture(&sidebar.ID);Font_Make(&f,12,FONT_FLAGS_NONE);for(i=0;i<sidebarCount;i++){t=String_FromReadonly(sidebarLines[i]);DrawTextArgs_Make(&a,&t,&f,true);w=max(w,Drawer2D_TextWidth(&a));}w=min(330,w+12);h=sidebarCount*lineH+6;Context2D_Alloc(&ctx,w,h);Context2D_Clear(&ctx,BitmapCol_Make(0,0,0,150),0,0,w,h);for(i=0;i<sidebarCount;i++){t=String_FromReadonly(sidebarLines[i]);DrawTextArgs_Make(&a,&t,&f,true);Drawer2D_DrawClippedText(&ctx,&a,5,3+i*lineH,w-10);}Context2D_MakeTexture(&sidebar,&ctx);Context2D_Free(&ctx);Font_Free(&f);sidebarDirty=false;}sidebar.x=max(0,Window_Main.Width-sidebar.width-6);sidebar.y=max(0,(Window_Main.Height-sidebar.height)/2);if(sidebar.ID)Texture_Render(&sidebar);}
static int hudScale;
void Fusion_RenderHUD(int hotbarY){struct Context2D ctx;struct FontDesc f;struct DrawTextArgs a;cc_string t;char buf[16];int i,x,hp,food,scale=Window_Main.Width>=368?2:1,fill,barY=30;if(!Fusion_Ready)return;
 if(Game.Time-hurtTime<0.25&&Game.Time>=hurtTime){int alpha=(int)(65*(1-(Game.Time-hurtTime)/0.25));Gfx_Draw2DFlat(0,0,Window_Main.Width,Window_Main.Height,PackedCol_Make(150,0,0,alpha));}
 if(hudScale!=scale){hudScale=scale;hudDirty=true;}
 if(hudDirty){Gfx_DeleteTexture(&hud.ID);Font_Make(&f,scale==2?14:9,FONT_FLAGS_NONE);Context2D_Alloc(&ctx,182*scale,52*scale);
 if(javaWidgets.scan0){Blit(&ctx,&javaWidgets,0,0,182,22,0,barY*scale,scale);Blit(&ctx,&javaWidgets,0,22,24,22,(state.held*20-1)*scale,barY*scale,scale);}else{HudBox(&ctx,0,barY,182,22,scale,BitmapCol_Make(20,20,20,220));for(i=0;i<9;i++){x=i*20+1;HudBox(&ctx,x,barY+1,20,20,scale,BitmapCol_Make(120,120,120,230));HudBox(&ctx,x+1,barY+2,18,18,scale,BitmapCol_Make(47,47,47,225));if(i==state.held){HudBox(&ctx,x,barY,20,2,scale,BitmapCol_Make(235,235,235,255));HudBox(&ctx,x,barY+20,20,2,scale,BitmapCol_Make(235,235,235,255));HudBox(&ctx,x,barY,2,22,scale,BitmapCol_Make(235,235,235,255));HudBox(&ctx,x+18,barY,2,22,scale,BitmapCol_Make(235,235,235,255));}}}
 if(state.mode!=1&&state.mode!=3){if(armorPoints)for(i=0;i<10;i++){fill=max(0,min(2,armorPoints-i*2));if(javaIcons.scan0)Blit(&ctx,&javaIcons,fill==2?34:fill==1?25:16,9,9,9,i*8*scale,1*scale,scale);else HudBox(&ctx,i*8+1,2,6,5,scale,fill?BitmapCol_Make(170,190,200,255):BitmapCol_Make(55,55,55,255));}hp=state.hp==255?0:state.hp;food=state.food==255?0:state.food;for(i=0;i<10;i++){x=i*8;fill=max(0,min(2,(hp-i*4+1)/2));if(javaIcons.scan0){Blit(&ctx,&javaIcons,16,0,9,9,x*scale,11*scale,scale);if(fill)Blit(&ctx,&javaIcons,fill==2?52:61,0,9,9,x*scale,11*scale,scale);}else HudHeart(&ctx,x,11,fill,scale);x=173-i*8;fill=max(0,min(2,food-i*2));if(javaIcons.scan0){Blit(&ctx,&javaIcons,16,27,9,9,x*scale,11*scale,scale);if(fill)Blit(&ctx,&javaIcons,fill==2?52:61,27,9,9,x*scale,11*scale,scale);}else HudFood(&ctx,x,11,fill,scale);}
 if(airTicks<300)for(i=0;i<10;i++){if(javaIcons.scan0)Blit(&ctx,&javaIcons,airTicks>i*30?16:25,18,9,9,(173-i*8)*scale,1*scale,scale);else HudBox(&ctx,174-i*8,2,6,6,scale,airTicks>i*30?BitmapCol_Make(120,200,255,255):BitmapCol_Make(55,65,75,255));}
 if(javaIcons.scan0){Blit(&ctx,&javaIcons,0,64,182,5,0,24*scale,scale);if(xpBar)Blit(&ctx,&javaIcons,0,69,182*xpBar/255,5,0,24*scale,scale);}else{HudBox(&ctx,0,24,182,5,scale,BitmapCol_Make(35,45,31,230));HudBox(&ctx,1,25,180*xpBar/255,3,scale,BitmapCol_Make(105,196,52,255));}
 if(xpLevel){String_InitArray_NT(t,buf);String_AppendConst(&t,"&a");String_AppendInt(&t,xpLevel);DrawTextArgs_Make(&a,&t,&f,true);Drawer2D_DrawClippedText(&ctx,&a,82*scale,11*scale,18*scale);}}
 for(i=0;i<9;i++){struct FItem* it=&state.hotbar[i];if(!it->count)continue;x=(3+20*i)*scale;if(!DrawIcon(&ctx,it,x,(barY+3)*scale,16*scale)){String_InitArray_NT(t,buf);String_AppendInt(&t,it->id);DrawTextArgs_Make(&a,&t,&f,true);Drawer2D_DrawClippedText(&ctx,&a,x,(barY+4)*scale,16*scale);}if(it->count>1){String_InitArray_NT(t,buf);String_AppendInt(&t,it->count);DrawTextArgs_Make(&a,&t,&f,true);Drawer2D_DrawClippedText(&ctx,&a,x+6*scale,(barY+11)*scale,12*scale);}}
 Context2D_MakeTexture(&hud,&ctx);Context2D_Free(&ctx);Font_Free(&f);hudDirty=false;}
 hud.x=(Window_Main.Width-182*scale)/2;hud.y=max(0,Window_Main.Height-52*scale);if(hud.ID)Texture_Render(&hud);if(digProgress>0&&digProgress<100){int x=Window_Main.Width/2-20,y=Window_Main.Height/2+13;Gfx_Draw2DFlat(x,y,40,4,PackedCol_Make(0,0,0,170));Gfx_Draw2DFlat(x+1,y+1,38*digProgress/100,2,PackedCol_Make(225,225,225,235));}RenderSidebar();
}
