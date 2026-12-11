/* CubeFusion native Java inventory and HUD. Original code, BSD-3-Clause. */
#include "Fusion.h"
#include "Gui.h"
#include "Screens.h"
#include "Graphics.h"
#include "Drawer2D.h"
#include "String_.h"
#include "Inventory.h"
#include "Protocol.h"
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
struct FState { cc_bool ready, models; cc_uint8 mode, held, hp, food, window, count, pending; char title[56]; struct FItem slots[MAX_SLOTS], hotbar[9], cursor; };
static struct FState state, incoming;
static struct FItem creative[PAGE_SIZE];
static int page, pages, creativeCount, scrollRow, hoverSlot=-1;
static cc_bool receiving,creativeReceiving;
static cc_bool creativeView, shown, suppressClose, released, panelDirty, hudDirty=true;
cc_bool Fusion_Ready, Fusion_Models, Fusion_Sneaking;
static cc_bool freshLeft,freshRight,usedEntityLeft,usedEntityRight;
static int moveFlags,xpLevel,xpBar;
static Vec3 knockback;static cc_bool knockbackPending;
static struct Screen screen;
static struct Texture panel, hud;
static struct Bitmap itemAtlas;
static struct FontDesc font;
static cc_bool fontReady;
static int panelX,panelY,panelW,panelH,cellW,cellH,visibleRows;
static void Send(int type,int a,int b,int c,int d,int e,int f) {
 cc_uint8 p[64]={0};p[0]=type;p[1]=a;p[2]=b;p[3]=c;p[4]=d;p[5]=e;p[6]=f;CPE_SendPluginMessage(FUSION_CHANNEL,p);
}
static void CopyName(char* dst,const cc_uint8* src,int n) {int i;for(i=0;i<n-1&&src[i];i++){char c=src[i];dst[i]=(c>=32&&c<127&&c!='&')?c:'?';}dst[i]=0;}
static void ReadItem(struct FItem* i,cc_uint8* p) {i->id=(p[2]<<8)|p[3];i->damage=(p[4]<<8)|p[5];i->count=p[6];i->block=p[7]|(p[63]<<8);CopyName(i->name,p+8,56);}
static int Cursor(float n){return n<=0?0:n>=1?15:(int)(n*16);}
void Fusion_Interact(cc_bool dig){struct RayTracer* r=&Game_SelectedPos;cc_uint8 p[64]={0};static const cc_uint8 faces[]={4,5,2,3,0,1};if(!Fusion_Ready)return;if((dig?usedEntityLeft:usedEntityRight))return;
 if(dig?freshLeft:freshRight){struct Entity* self=&Entities.CurPlayer->Base;Vec3 eye=Entity_GetEyePosition(self),dir=Vec3_GetDirVector(self->Yaw*MATH_DEG2RAD,self->Pitch*MATH_DEG2RAD),diff;int i,target=-1;float near=state.mode==1?4.5f:3.0f,t0,t1;if(r->valid){Vec3_Sub(&diff,&r->intersect,&eye);near=min(near,Math_SqrtF(Vec3_LengthSquared(&diff)));}for(i=0;i<127;i++){struct Entity* e=Entities.List[i];if(!e||!Intersection_RayIntersectsRotatedBox(eye,dir,e,&t0,&t1)||t0<0||t0>near)continue;near=t0;target=i;}if(dig)freshLeft=false;else freshRight=false;if(target>=0){Send(27,target,dig?1:0,0,0,0,0);if(dig)usedEntityLeft=true;else usedEntityRight=true;return;}}p[0]=dig?25:24;if(r->valid&&r->pos.x>=0&&r->pos.x<256&&r->pos.y>=0&&r->pos.y<256&&r->pos.z>=0&&r->pos.z<256&&r->closest<6){p[1]=1;p[2]=r->pos.x;p[3]=r->pos.y;p[4]=r->pos.z;p[5]=faces[r->closest];p[6]=Cursor(r->intersect.x-r->pos.x);p[7]=Cursor(r->intersect.y-r->pos.y);p[8]=Cursor(r->intersect.z-r->pos.z);}CPE_SendPluginMessage(FUSION_CHANNEL,p);}
void Fusion_CancelDig(void){freshLeft=usedEntityLeft=false;if(Fusion_Ready)Send(26,0,0,0,0,0,0);}
void Fusion_BeginClick(cc_bool dig){if(dig){freshLeft=true;usedEntityLeft=false;}else{freshRight=true;usedEntityRight=false;}}
void Fusion_EndUse(void){freshRight=usedEntityRight=false;if(Fusion_Ready)Send(29,0,0,0,0,0,0);}
void Fusion_Drop(cc_bool stack){if(Fusion_Ready)Send(30,stack,0,0,0,0,0);}
void Fusion_Movement(void){int flags;if(!Fusion_Ready)return;Fusion_Sneaking=!Gui.InputGrab&&Input_IsShiftPressed();flags=(Fusion_Sneaking?1:0)|(!Gui.InputGrab&&!Fusion_Sneaking&&Input_IsCtrlPressed()&&(state.food>6||state.mode==1)?2:0)|(Entities.CurPlayer->Hacks.Flying?4:0);if(flags!=moveFlags){moveFlags=flags;Send(28,flags,0,0,0,0,0);}if(knockbackPending){Entities.CurPlayer->Base.Velocity=knockback;knockbackPending=false;}}
void Fusion_SendPosition(void){struct Entity* e=&Entities.CurPlayer->Base;cc_uint8 p[64]={0};float yaw=e->Yaw-180.0f,pitch=e->Pitch;if(!Fusion_Ready)return;if(pitch>180)pitch-=360;p[0]=32;Mem_WriteU32_BE(p+1,(cc_int32)(e->Position.x*4096));Mem_WriteU32_BE(p+5,(cc_int32)(e->Position.y*4096));Mem_WriteU32_BE(p+9,(cc_int32)(e->Position.z*4096));Mem_WriteU32_BE(p+13,(cc_int32)(yaw*4096));Mem_WriteU32_BE(p+17,(cc_int32)(pitch*4096));p[21]=e->OnGround;CPE_SendPluginMessage(FUSION_CHANNEL,p);}
float Fusion_MoveScale(void){return !Fusion_Ready?1.0f:moveFlags&1?0.3f:moveFlags&2?1.3f:1.0f;}
void Fusion_AtlasChanged(void){hudDirty=panelDirty=true;}
void Fusion_HUDLost(void) {Gfx_DeleteTexture(&hud.ID);hudDirty=true;}
void Fusion_Reset(void) {receiving=creativeReceiving=false;Fusion_Ready=Fusion_Models=Fusion_Sneaking=false;moveFlags=xpLevel=xpBar=0;knockbackPending=false;freshLeft=freshRight=usedEntityLeft=usedEntityRight=false;suppressClose=true;if(shown)Gui_Remove(&screen);suppressClose=false;Mem_Set(&state,0,sizeof(state));Mem_Set(&incoming,0,sizeof(incoming));Fusion_HUDLost();}
void Fusion_SelectSlot(int slot) {if(!Fusion_Ready||slot<0||slot>8)return;state.held=slot;hudDirty=true;Send(16,slot,0,0,0,0,0);}
void Fusion_Packet(cc_uint8* p) {
 int idx=p[1],oldWindow,i;switch(p[0]){
 case 1:receiving=true;Mem_Set(&incoming,0,sizeof(incoming));incoming.ready=p[1]!=0;incoming.mode=p[2];incoming.held=p[3]<9?p[3]:0;incoming.hp=p[4];incoming.food=p[5];incoming.window=p[6];incoming.count=p[7]<=MAX_SLOTS?p[7]:MAX_SLOTS;incoming.pending=p[8];incoming.models=p[63]!=0;CopyName(incoming.title,p+9,56);break;
 case 2:if(receiving&&idx<MAX_SLOTS)ReadItem(&incoming.slots[idx],p);break;
 case 3:if(receiving&&idx<9)ReadItem(&incoming.hotbar[idx],p);break;
 case 4:if(receiving)ReadItem(&incoming.cursor,p);break;
 case 5:if(!receiving)break;receiving=false;oldWindow=state.window;state=incoming;Fusion_Ready=state.ready;Fusion_Models=state.ready&&state.models;panelDirty=hudDirty=true;if(!Fusion_Ready){Fusion_Reset();return;}Inventory.Offset=0;for(i=0;i<9;i++)Inventory.Table[i]=state.hotbar[i].block<BLOCK_COUNT?state.hotbar[i].block:0;Inventory.SelectedIndex=state.held;Event_RaiseVoid(&UserEvents.HeldBlockChanged);if(state.mode!=1)creativeView=false;if(oldWindow!=state.window){creativeView=false;scrollRow=0;if(state.window){if(shown){suppressClose=true;Gui_Remove(&screen);suppressClose=false;}Fusion_ShowInventory();}else if(shown){suppressClose=true;Gui_Remove(&screen);suppressClose=false;}}break;
 case 6:if(!Fusion_Ready||state.mode!=1)break;creativeReceiving=true;page=p[1];pages=p[2];creativeCount=p[3]<=PAGE_SIZE?p[3]:PAGE_SIZE;Mem_Set(creative,0,sizeof(creative));break;
 case 7:if(creativeReceiving&&idx<PAGE_SIZE)ReadItem(&creative[idx],p);break;
 case 8:if(creativeReceiving){creativeReceiving=false;panelDirty=true;}break;
 case 9:if(Fusion_Ready){knockback.x=(cc_int16)((p[1]<<8)|p[2])/8000.0f;knockback.y=(cc_int16)((p[3]<<8)|p[4])/8000.0f;knockback.z=(cc_int16)((p[5]<<8)|p[6])/8000.0f;knockbackPending=true;}break;
 case 10:xpBar=p[1];xpLevel=(p[2]<<8)|p[3];hudDirty=true;break;
 case 11:if(Fusion_Ready){char raw[64];cc_string skin;CopyName(raw,p+1,63);skin=String_FromReadonly(raw);Entity_SetSkin(&Entities.CurPlayer->Base,&skin);}break;
 }
}
static void DrawLabel(struct Context2D* ctx,const char* str,int x,int y,int width) {struct DrawTextArgs a;cc_string s=String_FromReadonly(str);if(width<1)return;DrawTextArgs_Make(&a,&s,&font,false);Drawer2D_DrawClippedText(ctx,&a,x,y,width);}
void Fusion_FreeTextures(void){Mem_Free(itemAtlas.scan0);itemAtlas.scan0=NULL;Fusion_AtlasChanged();}
static void ItemsPng(struct Stream* stream,const cc_string* name){struct Bitmap bmp;if(Png_Decode(&bmp,stream))return;if(bmp.width!=512||bmp.height!=256){Mem_Free(bmp.scan0);return;}Fusion_FreeTextures();itemAtlas=bmp;Fusion_AtlasChanged();}
static struct TextureEntry itemsEntry={"fusion-items.png",ItemsPng};
void Fusion_RegisterTextures(void){TextureEntry_Register(&itemsEntry);}
static cc_bool DrawIcon(struct Context2D* ctx,struct FItem* it,int x,int y,int size) {
 int u,v,tx,ty,ts;TextureLoc loc;BitmapCol color;struct Bitmap* bmp;cc_bool drew=false;
 if(size<1||x<0||y<0||x+size>ctx->width||y+size>ctx->height)return false;
 if(it->block&&it->block<BLOCK_COUNT&&Atlas2D.Bmp.scan0&&Atlas2D.TileSize>0){bmp=&Atlas2D.Bmp;ts=Atlas2D.TileSize;loc=Block_Tex(it->block,FACE_YMAX);tx=Atlas2D_TileX(loc)*ts;ty=Atlas2D_TileY(loc)*ts;}
 else if(it->id<512&&itemAtlas.scan0){bmp=&itemAtlas;ts=16;tx=(it->id%32)*16;ty=(it->id/32)*16;}
 else return false;
 if(tx+ts>bmp->width||ty+ts>bmp->height)return false;
 for(v=0;v<size;v++)for(u=0;u<size;u++){color=Bitmap_GetPixel(bmp,tx+u*ts/size,ty+v*ts/size);if(BitmapCol_A(color)>0){Bitmap_GetPixel(&ctx->bmp,x+u,y+v)=color;drew=true;}}
 return drew;
}
static void DrawNumber(struct Context2D* ctx,const char* prefix,int val,int x,int y,int width) {char buf[64];cc_string s;String_InitArray_NT(s,buf);String_AppendConst(&s,prefix);String_AppendInt(&s,val);s.buffer[s.length]=0;DrawLabel(ctx,buf,x,y,width);}
static void Layout(void* obj) {int maxW=Window_Main.Width-16,maxH=Window_Main.Height-16;cellW=min(CELL_W,max(20,(maxW-20)/COLS));cellH=min(CELL_H,max(20,(maxH-100)/5));visibleRows=max(1,min(9,(maxH-100)/cellH));panelW=COLS*cellW+20;panelH=visibleRows*cellH+100;panelX=(Window_Main.Width-panelW)/2;panelY=(Window_Main.Height-panelH)/2;panelDirty=true;}
static int ItemCount(void){return creativeView?creativeCount:state.count;}
static void BuildPanel(void) {
 struct Context2D ctx;int i,x,y,j,rows=(ItemCount()+8)/9;struct FItem* it;char buf[128];cc_string s;
 if(!fontReady)return;Gfx_DeleteTexture(&panel.ID);Context2D_Alloc(&ctx,panelW,panelH);
 Context2D_Clear(&ctx,BitmapCol_Make(18,28,41,255),0,0,panelW,panelH);Context2D_Clear(&ctx,BitmapCol_Make(46,74,88,255),0,0,panelW,28);
 DrawLabel(&ctx,creativeView?"Creative catalogue":!state.window?"Player inventory / 2x2 crafting":(state.title[0]?state.title:"Java inventory"),10,6,panelW-20);
 DrawLabel(&ctx, state.mode==1&&!state.window?"Tab: inventory / creative   |   E/Esc: close":"E/Esc: close   |   Left/right click: take/split",10,32,panelW-20);
 if(scrollRow>max(0,rows-visibleRows))scrollRow=max(0,rows-visibleRows);
 for(i=0;i<visibleRows*COLS;i++){j=i+scrollRow*COLS;if(j>=ItemCount())break;x=10+(i%COLS)*cellW;y=55+(i/COLS)*cellH;it=creativeView?&creative[j]:&state.slots[j];Context2D_Clear(&ctx,j==hoverSlot?BitmapCol_Make(70,111,119,255):BitmapCol_Make(42,57,73,255),x,y,cellW-2,cellH-2);if(it->count){DrawLabel(&ctx,it->name,x+3,y+2,cellW-6);if(cellH>=28){DrawNumber(&ctx,"x",it->count,x+3,y+16,cellW-22);DrawIcon(&ctx,it,x+cellW-18,y+16,min(14,cellH-18));}}else if(!creativeView&&state.window==0){if(j==0)DrawLabel(&ctx,"Result",x+3,y+3,cellW-6);else if(j<5)DrawNumber(&ctx,"Craft ",j,x+3,y+3,cellW-6);else if(j<9)DrawNumber(&ctx,"Armor ",j-4,x+3,y+3,cellW-6);else DrawNumber(&ctx,"#",j,x+3,y+3,cellW-6);}}
 y=55+visibleRows*cellH;String_InitArray_NT(s,buf);if(creativeView){String_AppendConst(&s,"Page ");String_AppendInt(&s,page+1);String_AppendConst(&s,"/");String_AppendInt(&s,pages);String_AppendConst(&s,"   PgUp/PgDn | click: give to selected hotbar");}else{String_AppendConst(&s,"Cursor: ");String_AppendConst(&s,state.cursor.count?state.cursor.name:"empty");if(state.pending)String_AppendConst(&s,"   Waiting for server...");}s.buffer[s.length]=0;DrawLabel(&ctx,buf,10,y+3,panelW-20);
 if(hoverSlot>=0&&hoverSlot<ItemCount()){it=creativeView?&creative[hoverSlot]:&state.slots[hoverSlot];DrawLabel(&ctx,it->name,10,y+21,panelW-20);}
 Context2D_MakeTexture(&panel,&ctx);Context2D_Free(&ctx);panel.x=panelX;panel.y=panelY;panelDirty=false;
}
static void Init(void* obj){shown=true;released=false;panelDirty=true;hoverSlot=-1;}
static void Lost(void* obj){Gfx_DeleteTexture(&panel.ID);if(fontReady)Font_Free(&font);fontReady=false;}
static void Recreated(void* obj){Font_Make(&font,12,FONT_FLAGS_NONE);fontReady=true;panelDirty=true;}
static void Free(void* obj){shown=false;creativeView=false;if(Fusion_Ready&&!suppressClose)Send(18,state.window,0,0,0,0,0);}
static void Render(void* obj,float delta){if(panelDirty)BuildPanel();Gfx_Draw2DFlat(0,0,Window_Main.Width,Window_Main.Height,PackedCol_Make(0,0,0,120));if(panel.ID)Texture_Render(&panel);}
static void Page(int n){if(n<0)n=0;if(pages&&n>=pages)n=pages-1;scrollRow=0;hoverSlot=-1;Send(20,n,0,0,0,0,0);}
static int Click(void* obj,int id,int x,int y);
static int Key(void* obj,int key,struct InputDevice* dev){if(key==CCMOUSE_R){Click(obj,0,Pointers[0].x,Pointers[0].y);return true;}if((key==CCKEY_E||InputBind_Claims(BIND_INVENTORY,key,dev))&&released){Gui_Remove(&screen);return true;}if(key==CCKEY_ESCAPE){Gui_Remove(&screen);return true;}if(key==CCKEY_TAB&&state.mode==1&&!state.window){creativeView=!creativeView;scrollRow=0;hoverSlot=-1;panelDirty=true;if(creativeView)Page(0);return true;}if(creativeView&&key==CCKEY_PAGEUP)Page(page-1);if(creativeView&&key==CCKEY_PAGEDOWN)Page(page+1);if(key>=CCKEY_1&&key<=CCKEY_9)Inventory_SetSelectedIndex(key-CCKEY_1);return true;}
static void KeyUp(void* obj,int key,struct InputDevice* dev){if(key==CCKEY_E||InputBind_Claims(BIND_INVENTORY,key,dev))released=true;}
static int At(int x,int y){x-=panelX+10;y-=panelY+55;if(x<0||y<0||x>=COLS*cellW||y>=visibleRows*cellH)return -1;return (y/cellH+scrollRow)*COLS+x/cellW;}
static int Move(void* obj,int id,int x,int y){int i=At(x,y);if(i>=ItemCount())i=-1;if(i!=hoverSlot){hoverSlot=i;panelDirty=true;}return true;}
static int Click(void* obj,int id,int x,int y){int i=At(x,y);struct FItem* it;if(i<0||i>=ItemCount())return TOUCH_TYPE_GUI;if(creativeView){it=&creative[i];if(it->count)Send(19,0,it->id>>8,it->id,it->damage>>8,it->damage,Input_IsShiftPressed()?1:64);}else if(!state.pending){state.pending=true;panelDirty=true;Send(17,state.window,i,Input.Pressed[CCMOUSE_R]?1:0,0,0,0);}return TOUCH_TYPE_GUI;}
static int Scroll(void* obj,float delta){scrollRow=max(0,min(max(0,(ItemCount()+8)/9-visibleRows),scrollRow+(delta>0?-1:1)));panelDirty=true;return true;}
static int Pad(void* obj,struct PadAxisUpdate* upd){return false;}
static const struct ScreenVTABLE vtable={Init,Screen_NullUpdate,Free,Render,Screen_NullFunc,Key,KeyUp,Screen_TKeyPress,Screen_TText,Click,Screen_PointerUp,Move,Scroll,Layout,Lost,Recreated,Pad};
void Fusion_ShowInventory(void){if(!Fusion_Ready||shown)return;Fusion_CancelDig();Fusion_EndUse();if(!state.window)Send(31,0,0,0,0,0,0);screen.VTABLE=&vtable;screen.grabsInput=true;screen.closable=true;screen.blocksWorld=false;creativeView=false;scrollRow=0;Gui_Add(&screen,GUI_PRIORITY_INVENTORY);}
void Fusion_HideInventory(void){if(shown)Gui_Remove(&screen);}
void Fusion_RenderHUD(int hotbarY){struct Context2D ctx;struct FontDesc f;struct DrawTextArgs a;cc_string text;char buf[160];int i,x,y,hp,food;const struct FItem* it;if(!Fusion_Ready)return;
 if(hudDirty){Gfx_DeleteTexture(&hud.ID);Font_Make(&f,13,FONT_FLAGS_NONE);Context2D_Alloc(&ctx,360,62);Context2D_Clear(&ctx,BitmapCol_Make(14,22,31,210),0,0,360,62);hp=state.hp==255?0:state.hp;food=state.food==255?0:state.food;for(i=0;i<10;i++){x=8+i*13;Context2D_Clear(&ctx,BitmapCol_Make(75,37,43,255),x,4,11,9);Context2D_Clear(&ctx,BitmapCol_Make(222,76,84,255),x,4,max(0,min(11,(hp-i*4)*11/4)),9);x=222+i*13;Context2D_Clear(&ctx,BitmapCol_Make(81,57,36,255),x,4,11,9);Context2D_Clear(&ctx,BitmapCol_Make(229,174,79,255),x,4,max(0,min(11,(food-i*2)*11/2)),9);}Context2D_Clear(&ctx,BitmapCol_Make(50,64,45,255),8,15,344,2);Context2D_Clear(&ctx,BitmapCol_Make(117,205,80,255),8,15,344*xpBar/255,2);it=&state.hotbar[state.held];String_InitArray_NT(text,buf);String_AppendConst(&text,state.mode==1?"Creative  |  ":state.mode==0?"Survival  |  ":"Adventure  |  ");String_AppendInt(&text,state.held+1);String_AppendConst(&text,": ");String_AppendConst(&text,it->count?it->name:"Empty");if(it->count){String_AppendConst(&text," x");String_AppendInt(&text,it->count);}DrawTextArgs_Make(&a,&text,&f,false);Drawer2D_DrawClippedText(&ctx,&a,8,18,344);for(i=0;i<9;i++){char countBuf[24];cc_string ct;int px=i*40;cc_bool icon;const struct FItem* hi=&state.hotbar[i];Context2D_Clear(&ctx,i==state.held?BitmapCol_Make(52,105,99,255):BitmapCol_Make(32,47,62,255),px+1,38,38,22);icon=hi->count&&DrawIcon(&ctx,&state.hotbar[i],px+3,40,16);String_InitArray_NT(ct,countBuf);if(hi->count){if(!icon){String_AppendConst(&ct,hi->name);}else String_AppendInt(&ct,hi->count);}else String_AppendConst(&ct,"-");DrawTextArgs_Make(&a,&ct,&f,false);Drawer2D_DrawClippedText(&ctx,&a,px+(icon?18:3),42,icon?20:34);}Context2D_MakeTexture(&hud,&ctx);Context2D_Free(&ctx);Font_Free(&f);hudDirty=false;}
 y=Window_Main.Height-65;hud.x=(Window_Main.Width-360)/2;hud.y=max(0,y);if(hud.ID)Texture_Render(&hud);
}
