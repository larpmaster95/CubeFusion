/* Test actual C column decoder and overlap-preserving shift, without GPU/socket. */
#include <assert.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include "../client/src/FusionChunks.c"
struct _WorldData World;
struct _EntitiesData Entities;
struct NetPlayer NetPlayers_List[MAX_NET_PLAYERS];
struct _Lighting Lighting;
struct RayTracer Game_SelectedPos;
static int refreshes, lighting, meshRebases;
static void Light(void){lighting++;}
void MapRenderer_RefreshChunk(int x,int y,int z){refreshes++;}
void MapRenderer_Refresh(void){meshRebases++;}
void Env_SetEdgeBlock(BlockID b){}
void Env_SetSidesBlock(BlockID b){}
void* Mem_Set(void* dst,cc_uint8 v,unsigned n){return memset(dst,v,n);}
void* Mem_Copy(void* dst,const void* src,unsigned n){return memcpy(dst,src,n);}
cc_uint16 Mem_ReadU16_BE(const void* v){const unsigned char* p=v;return ((unsigned)p[0]<<8)|p[1];}
cc_uint32 Mem_ReadU32_BE(const void* v){const unsigned char* p=v;return ((cc_uint32)p[0]<<24)|((cc_uint32)p[1]<<16)|((cc_uint32)p[2]<<8)|p[3];}
void World_SetBlock(int x,int y,int z,BlockID b){int i=World_Pack(x,y,z);World.Blocks[i]=b&255;World.Blocks2[i]=b>>8;}
static void U32(unsigned char* p,cc_uint32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void U16(unsigned char* p,unsigned v){p[0]=v>>8;p[1]=v;}
static void Begin(int x,int z,unsigned epoch){unsigned char p[64]={40,x,z};U32(p+3,epoch);Fusion_ChunkPacket(p);}
static void Runs(int value,int n,int value2,int n2){unsigned char p[64]={41,2};U16(p+2,value);U16(p+4,n);U16(p+6,value2);U16(p+8,n2);Fusion_ChunkPacket(p);}
static void Type(int t){unsigned char p[64]={0};p[0]=t;Fusion_ChunkPacket(p);}
static void Rebase(int dx,int dz,unsigned epoch){unsigned char p[64]={43};U32(p+1,dx);U32(p+5,dz);U32(p+9,epoch);Fusion_ChunkPacket(p);}
int main(void){static struct LocalPlayer self;static struct NetPlayer* other=&NetPlayers_List[0];unsigned char start[64]={39};int i;
 World.Width=World.Length=192;World.Height=256;World.OneY=192*192;World.Volume=World.OneY*256;World.Loaded=true;World.IDMask=4095;
 World.Blocks=calloc(World.Volume,1);World.Blocks2=calloc(World.Volume,1);assert(World.Blocks&&World.Blocks2);
 Entities.CurPlayer=&self;Entities.List[MAX_NET_PLAYERS]=&self.Base;Entities.List[0]=&other->Base;Lighting.Refresh=Light;
 self.Base.Position.x=100;self.Base.Position.z=100;self.Base.prev.pos=self.Base.next.pos=self.Base.Position;self.Spawn=self.Base.Position;
 other->Base.Position.x=80;other->Base.Position.z=80;other->Base.prev.pos=other->Base.next.pos=other->Base.Position;other->Interp.CurPos=other->Base.Position;other->Interp.PositionsCount=1;other->Interp.Positions[0]=other->Base.Position;
 U32(start+1,1);Fusion_ChunkPacket(start);assert(Fusion_ChunkEpoch==1);
 Begin(6,6,1);Runs(4095,4096,0,61440);assert(World_GetBlock(96,0,96)==0);Type(42);Type(44);assert(World_GetBlock(96,0,96)==4095);assert(World_GetBlock(111,15,111)==4095);assert(World_GetBlock(96,16,96)==0);assert(refreshes>0&&lighting==1);
 Begin(6,6,1);Runs(500,100,0,100);Type(42);assert(World_GetBlock(96,0,96)==4095); /* incomplete */
 Rebase(48,-16,2);assert(Fusion_ChunkEpoch==2);assert(World_GetBlock(48,0,112)==4095);assert(World_GetBlock(96,0,96)==0);assert(self.Base.Position.x==52&&self.Base.Position.z==116);assert(self.Base.prev.pos.x==52&&self.Spawn.x==52);assert(other->Interp.Positions[0].x==32&&other->Interp.CurPos.z==96);assert(meshRebases==1);
 Begin(3,7,1);Runs(2,65535,2,1);Type(42);assert(World_GetBlock(48,0,112)==4095); /* stale epoch */
 Begin(3,7,2);Runs(0,65535,0,1);Type(42);Type(44);assert(World_GetBlock(48,0,112)==0);
 Begin(2,2,2);Runs(4096,65535,4096,1);Type(42);assert(World_GetBlock(32,0,32)==0); /* invalid ID */
 Begin(2,2,2);Runs(5,65535,5,1);Type(42);Rebase(-100000,0,3);assert(Fusion_ChunkEpoch==3);for(i=0;i<World.Volume;i++)assert(World.Blocks[i]==0&&World.Blocks2[i]==0);
 free(World.Blocks);free(World.Blocks2);puts("PASS: C column decode, atomic commit, stale epoch, invalid ID, unload, 16-bit overlap, player/entity shifts, distant teleport");return 0;
}
