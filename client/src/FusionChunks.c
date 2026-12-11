#include "FusionChunks.h"
#include "World.h"
#include "MapRenderer.h"
#include "Lighting.h"
#include "Entity.h"
#include "Platform.h"
#include "Funcs.h"
#include "Constants.h"
#include "BlockID.h"
#include "Utils.h"
#include "Game.h"
#include "Picking.h"
#define FUSION_SIZE 192
#define COL_BLOCKS 65536
cc_uint32 Fusion_ChunkEpoch;
int Fusion_OriginX,Fusion_OriginZ;
static BlockID column[COL_BLOCKS];
static int received, cx, cz;
static cc_bool receiving, lightingDirty;
void Fusion_ChunkReset(void) { Fusion_ChunkEpoch=0; Fusion_OriginX=Fusion_OriginZ=0; receiving=lightingDirty=false; received=0; }
static cc_bool Valid(void) { return World.Loaded && World.Blocks && World.Width==FUSION_SIZE && World.Length==FUSION_SIZE && World.Height==256; }
static void Commit(void) {
 int x,y,z,i,idx,cy;cc_bool changed=false;
 if(!receiving||received!=COL_BLOCKS||!Valid())return;
 for(y=0;y<256;y++)for(z=0;z<16;z++)for(x=0;x<16;x++){
  i=(y*16+z)*16+x;idx=World_Pack(cx*16+x,y,cz*16+z);
  if(World_GetRawBlock(idx)==column[i])continue;
  World_SetBlock(cx*16+x,y,cz*16+z,column[i]);changed=true;
 }
 /* Include adjacent mesh sections for face culling and multipart connections. */
 if(changed)for(cy=0;cy<16;cy++){
  lightingDirty=true;
  for(z=-1;z<=1;z++)for(x=-1;x<=1;x++)MapRenderer_RefreshChunk(cx+x,cy,cz+z);

 }
}
/* Shift one horizontal plane at a time: no map allocation or NewMap event. */
static void ShiftPlane(BlockRaw* data,int dx,int dz) {
 static BlockRaw tmp[FUSION_SIZE*FUSION_SIZE];int y,z,x0,x1,srcz;
 if(!data)return;
 if(dx<=-FUSION_SIZE||dx>=FUSION_SIZE||dz<=-FUSION_SIZE||dz>=FUSION_SIZE){Mem_Set(data,0,World.Volume);return;}
 x0=max(0,-dx);x1=min(FUSION_SIZE,FUSION_SIZE-dx);
 for(y=0;y<World.Height;y++){
  BlockRaw* plane=data+y*World.OneY;Mem_Set(tmp,0,sizeof(tmp));
  for(z=0;z<FUSION_SIZE;z++){srcz=z+dz;if(srcz<0||srcz>=FUSION_SIZE||x1<=x0)continue;Mem_Copy(tmp+z*FUSION_SIZE+x0,plane+srcz*FUSION_SIZE+x0+dx,x1-x0);}
  Mem_Copy(plane,tmp,sizeof(tmp));
 }
}
static void ShiftVec(Vec3* p,int dx,int dz){p->x-=dx;p->z-=dz;}
static void Shift(int dx,int dz) {
 int i,j;struct Entity* e;struct NetInterpComp* interp;
 ShiftPlane(World.Blocks,dx,dz);
#ifdef EXTENDED_BLOCKS
 if(World.Blocks2!=World.Blocks)ShiftPlane(World.Blocks2,dx,dz);
#endif
 for(i=0;i<ENTITIES_MAX_COUNT;i++){
  e=Entities.List[i];if(!e)continue;ShiftVec(&e->Position,dx,dz);ShiftVec(&e->prev.pos,dx,dz);ShiftVec(&e->next.pos,dx,dz);
  if(i<MAX_NET_PLAYERS){interp=&NetPlayers_List[i].Interp;ShiftVec(&interp->CurPos,dx,dz);for(j=0;j<interp->PositionsCount&&j<10;j++)ShiftVec(&interp->Positions[j],dx,dz);}
 }
 ShiftVec(&Entities.CurPlayer->Spawn,dx,dz);Game_SelectedPos.valid=false;
 Lighting.Refresh();lightingDirty=false;MapRenderer_Refresh();
}
void Fusion_ChunkPacket(cc_uint8* p){
 int i,n,k,v,len,dx,dz;cc_uint32 epoch;
 if(p[0]==39){Fusion_ChunkReset();if(Valid()){Fusion_ChunkEpoch=Mem_ReadU32_BE(p+1);Fusion_OriginX=(cc_int32)Mem_ReadU32_BE(p+5);Fusion_OriginZ=(cc_int32)Mem_ReadU32_BE(p+9);Env_SetEdgeBlock(0);Env_SetSidesBlock(0);}return;}
 if(!Fusion_ChunkEpoch||!Valid())return;
 switch(p[0]){
 case 40:received=0;cx=p[1];cz=p[2];receiving=cx<12&&cz<12&&Mem_ReadU32_BE(p+3)==Fusion_ChunkEpoch;break;
 case 41:if(!receiving)break;n=p[1];if(n<1||n>15){receiving=false;break;}for(i=0;i<n;i++){
  v=Mem_ReadU16_BE(p+2+i*4);len=Mem_ReadU16_BE(p+4+i*4);if(v>=BLOCK_COUNT||!len||len>COL_BLOCKS-received){receiving=false;break;}
  for(k=0;k<len;k++)column[received++]=(BlockID)v;
 }break;
 case 42:Commit();receiving=false;break;
 case 43:dx=(cc_int32)Mem_ReadU32_BE(p+1);dz=(cc_int32)Mem_ReadU32_BE(p+5);epoch=Mem_ReadU32_BE(p+9);if(!epoch||(dx%16)||(dz%16))break;receiving=false;Shift(dx,dz);Fusion_OriginX+=dx;Fusion_OriginZ+=dz;Fusion_ChunkEpoch=epoch;break;
 case 44:if(lightingDirty){Lighting.Refresh();lightingDirty=false;}break;
 }
}
