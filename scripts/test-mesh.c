/* Geometry regression harness. Unused renderer functions are discarded by the linker. */
#include <assert.h>
#include <stdio.h>
#include "../client/src/Builder.c"
struct _BlockLists Blocks;
cc_bool Fusion_Models = true;
struct FusionBakedModel Fusion_Baked[BLOCK_COUNT];
struct _Atlas1DData Atlas1D;
int main(void) {
 static BlockID cells[EXTCHUNK_SIZE * EXTCHUNK_SIZE * EXTCHUNK_SIZE];
 struct FusionBox boxes[9]; int c=EXTCHUNK_SIZE_2+EXTCHUNK_SIZE+1;
 Builder_Chunk=cells;
 assert(Fusion_IsModel(FUSION_FENCE));
 assert(Fusion_Boxes(FUSION_FENCE,c,boxes)==1);
 cells[c+1]=FUSION_FENCE;
 assert(Fusion_Boxes(FUSION_FENCE,c,boxes)==3);
 cells[c+1]=FUSION_BED_HEAD;
 assert(Fusion_Boxes(FUSION_BED_FOOT,c,boxes)==3);
 cells[c+1]=0;
 assert(Fusion_Boxes(FUSION_PANE,c,boxes)==5);
 cells[c-EXTCHUNK_SIZE_2]=FUSION_OAK_LOW_MIN;
 Blocks.MinBB[FUSION_OAK_LOW_MIN].z=0.8125f;
 Blocks.MaxBB[FUSION_OAK_LOW_MIN].x=1;
 Blocks.MaxBB[FUSION_OAK_LOW_MIN].z=1;
 assert(Fusion_Boxes(FUSION_OAK_UPPER,c,boxes)==1);
 assert(boxes[0].z1==0.8125f&&boxes[0].x2==1);
 {static struct FusionQuad quad={.tex=300,.face=FACE_YMAX};Fusion_Baked[1500].count=1;Fusion_Baked[1500].quads=&quad;Atlas1D.Shift=8;assert(Fusion_IsModel(1500));Fusion_CountModel(1500,c);assert(Builder_Parts[1].faces.count[FACE_YMAX]==4);}
 Fusion_Models=false;assert(!Fusion_IsModel(FUSION_FENCE));assert(!Fusion_IsModel(1500));
 puts("PASS: fence connectivity, bed legs, pane geometry, door orientation, mode gate");return 0;
}
