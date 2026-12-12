/* Included inside Builder.c after AddVertices. Uses the same two-pass mesh allocator. */
#include "Fusion.h"
#include "FusionModels.h"
#include "FusionBaked.h"
struct FusionBox { float x1,y1,z1,x2,y2,z2; int texFace; };
static cc_bool Fusion_IsModel(BlockID b) {
 return Fusion_Models && (Fusion_Baked[b].count||Fusion_ModelKind[b]||b==FUSION_BED_FOOT||b==FUSION_BED_HEAD||b==FUSION_FENCE||b==FUSION_BARS||b==FUSION_PANE||b==FUSION_OAK_UPPER||b==FUSION_IRON_UPPER);
}
static void Fusion_Box(struct FusionBox* a,int* count,int x1,int y1,int z1,int x2,int y2,int z2,int texFace) {
 struct FusionBox* b=&a[(*count)++];b->x1=x1/16.0f;b->y1=y1/16.0f;b->z1=z1/16.0f;b->x2=x2/16.0f;b->y2=y2/16.0f;b->z2=z2/16.0f;b->texFace=texFace;
}
static cc_bool Fusion_Connect(BlockID b,BlockID n) {
 if(n==b||Blocks.FullOpaque[n])return true;
 if(Fusion_ModelKind[b]&&Fusion_ModelKind[b]==Fusion_ModelKind[n])return true;
 return (b==FUSION_PANE||b==FUSION_BARS)&&(n==FUSION_PANE||n==FUSION_BARS);
}
static int Fusion_Boxes(BlockID b,int c,struct FusionBox* a) {
 int n=0,i,j,k,off,lower,other;cc_bool sides[4];
 if(Fusion_ModelKind[b]==1){
  int m=Fusion_ModelMeta[b],y=(m&4)?8:0,step=(m&4)?0:8;
  Fusion_Box(a,&n,0,y,0,16,y+8,16,-1);
  switch(m&3){case 0:Fusion_Box(a,&n,8,step,0,16,step+8,16,-1);break;case 1:Fusion_Box(a,&n,0,step,0,8,step+8,16,-1);break;case 2:Fusion_Box(a,&n,0,step,8,16,step+8,16,-1);break;default:Fusion_Box(a,&n,0,step,0,16,step+8,8,-1);break;}
 }else if(Fusion_ModelKind[b]==2||Fusion_ModelKind[b]==3||b==FUSION_FENCE||b==FUSION_BARS||b==FUSION_PANE){
  for(i=0;i<4;i++)sides[i]=Fusion_Connect(b,Builder_Chunk[c+Builder_Offsets[i]]);
  if(Fusion_ModelKind[b]==2||b==FUSION_FENCE){Fusion_Box(a,&n,6,0,6,10,16,10,-1);for(i=0;i<4;i++)if(sides[i])for(j=0;j<2;j++){k=5+j*6;switch(i){case 0:Fusion_Box(a,&n,0,k,7,6,k+3,9,-1);break;case 1:Fusion_Box(a,&n,10,k,7,16,k+3,9,-1);break;case 2:Fusion_Box(a,&n,7,k,0,9,k+3,6,-1);break;case 3:Fusion_Box(a,&n,7,k,10,9,k+3,16,-1);break;}}}
  else {if(!sides[0]&&!sides[1]&&!sides[2]&&!sides[3])for(i=0;i<4;i++)sides[i]=true;Fusion_Box(a,&n,7,0,7,9,16,9,-1);if(sides[0])Fusion_Box(a,&n,0,0,7,7,16,9,-1);if(sides[1])Fusion_Box(a,&n,9,0,7,16,16,9,-1);if(sides[2])Fusion_Box(a,&n,7,0,0,9,16,7,-1);if(sides[3])Fusion_Box(a,&n,7,0,9,9,16,16,-1);}
 }else if(b==FUSION_BED_FOOT||b==FUSION_BED_HEAD){
  Fusion_Box(a,&n,0,3,0,16,9,16,-1);other=b==FUSION_BED_FOOT?FUSION_BED_HEAD:FUSION_BED_FOOT;for(i=0;i<4;i++)sides[i]=Builder_Chunk[c+Builder_Offsets[i]]==other;
  for(i=0;i<2;i++)for(j=0;j<2;j++)if(!sides[i]&&!sides[2+j])Fusion_Box(a,&n,i*13,0,j*13,i*13+3,3,j*13+3,FACE_YMIN);
 }else{
  lower=Builder_Chunk[c-EXTCHUNK_SIZE_2];off=b==FUSION_OAK_UPPER?FUSION_OAK_LOW_MIN:FUSION_IRON_LOW_MIN;
  if(lower>=off&&lower<=(b==FUSION_OAK_UPPER?FUSION_OAK_LOW_MAX:FUSION_IRON_LOW_MAX)&&lower!=b){Vec3 lo=Blocks.MinBB[lower],hi=Blocks.MaxBB[lower];Fusion_Box(a,&n,(int)(lo.x*16),0,(int)(lo.z*16),(int)(hi.x*16),16,(int)(hi.z*16),-1);}else Fusion_Box(a,&n,0,0,0,3,16,16,-1);
 }
 return n;
}
static void Fusion_CountModel(BlockID b,int c){
 if(Fusion_Baked[b].count){int i,base=(Blocks.Draw[b]==DRAW_TRANSLUCENT)*ATLAS1D_MAX_ATLASES;for(i=0;i<Fusion_Baked[b].count;i++){struct FusionQuad* q=&Fusion_Baked[b].quads[i];Builder_Parts[base+Atlas1D_Index(q->tex)].faces.count[q->face]+=4;}return;}struct FusionBox a[9];int n=Fusion_Boxes(b,c,a),i,f;for(i=0;i<n;i++)for(f=0;f<FACE_COUNT;f++){int base=(Blocks.Draw[b]==DRAW_TRANSLUCENT)*ATLAS1D_MAX_ATLASES;TextureLoc loc=Block_Tex(b,a[i].texFace<0?f:a[i].texFace);Builder_Parts[base+Atlas1D_Index(loc)].faces.count[f]+=4;}}
static void Fusion_RenderModel(BlockID b,int c,int x,int y,int z){
 if(Fusion_Baked[b].count){int i,j,f,base=(Blocks.Draw[b]==DRAW_TRANSLUCENT)*ATLAS1D_MAX_ATLASES;for(i=0;i<Fusion_Baked[b].count;i++){struct FusionQuad* q=&Fusion_Baked[b].quads[i];struct VertexTextured* v;PackedCol col;float origin=Atlas1D_RowId(q->tex)*Atlas1D.InvTileSize;f=q->face;col=Blocks.Brightness[b]?PACKEDCOL_WHITE:f<2?Lighting.Color_XSide_Fast(x,y,z):f<4?Lighting.Color_ZSide_Fast(x,y,z):f==4?Lighting.Color_YMin_Fast(x,y,z):Lighting.Color_YMax_Fast(x,y,z);if(Blocks.Tinted[b])col=PackedCol_Tint(col,Blocks.FogCol[b]);v=Builder_Parts[base+Atlas1D_Index(q->tex)].faces.vertices[f];for(j=0;j<4;j++,v++){cc_int16* p=q->p+j*5;v->x=x+p[0]/256.0f;v->y=y+p[1]/256.0f;v->z=z+p[2]/256.0f;v->U=p[3]/256.0f*UV2_Scale;v->V=origin+p[4]/256.0f*Atlas1D.InvTileSize*UV2_Scale;v->Col=col;}Builder_Parts[base+Atlas1D_Index(q->tex)].faces.vertices[f]=v;}return;}

 struct FusionBox a[9],*q;int n=Fusion_Boxes(b,c,a),i,f,base=(Blocks.Draw[b]==DRAW_TRANSLUCENT)*ATLAS1D_MAX_ATLASES;TextureLoc loc;PackedCol col;struct Builder1DPart* part;
 static void (*draw[6])(int,PackedCol,TextureLoc,struct VertexTextured**)={Drawer_XMin,Drawer_XMax,Drawer_ZMin,Drawer_ZMax,Drawer_YMin,Drawer_YMax};
 Drawer.Tinted=Blocks.Tinted[b];Drawer.TintCol=Blocks.FogCol[b];
 for(i=0;i<n;i++){q=&a[i];Drawer.MinBB.x=q->x1;Drawer.MinBB.y=1-q->y1;Drawer.MinBB.z=q->z1;Drawer.MaxBB.x=q->x2;Drawer.MaxBB.y=1-q->y2;Drawer.MaxBB.z=q->z2;Drawer.X1=x+q->x1;Drawer.Y1=y+q->y1;Drawer.Z1=z+q->z1;Drawer.X2=x+q->x2;Drawer.Y2=y+q->y2;Drawer.Z2=z+q->z2;
 for(f=0;f<FACE_COUNT;f++){loc=Block_Tex(b,q->texFace<0?f:q->texFace);part=&Builder_Parts[base+Atlas1D_Index(loc)];col=Blocks.Brightness[b]?PACKEDCOL_WHITE:f<2?Lighting.Color_XSide_Fast(x,y,z):f<4?Lighting.Color_ZSide_Fast(x,y,z):f==4?Lighting.Color_YMin_Fast(x,y,z):Lighting.Color_YMax_Fast(x,y,z);draw[f](1,col,loc,&part->faces.vertices[f]);}}
}
