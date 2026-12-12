#include <assert.h>
#include <stdio.h>
#include "../client/src/EntityComponents.c"
static int closef(float a,float b){return a-b<.0001f&&b-a<.0001f;}
int main(void){
 struct AABB b={{0,0,0},{1,1,1}},wall={{1.5f,0,0},{2.5f,1,1}};
 assert(closef(Fusion_Friction(1,1),.546f));assert(closef(Fusion_Friction(79,1),.8918f));assert(closef(Fusion_Friction(165,1),.728f));assert(closef(Fusion_Friction(1,0),.91f));
 assert(closef(Fusion_Acceleration(.546f,1,0,1),.1f));assert(closef(Fusion_Acceleration(.546f,0,1,1.3f),.026f));assert(closef(Fusion_Gravity(.42f),.3332f));assert(closef(Fusion_LiquidGravity(.04f,.8f),.012f));
 assert(closef(CF_ClipBox(&b,&wall,0,.8f),.5f));assert(closef(CF_ClipBox(&b,&wall,0,-.8f),-.8f));wall.Min.y=1;wall.Max.y=2;assert(closef(CF_ClipBox(&b,&wall,0,.8f),.8f));
 wall.Min.x=0;wall.Max.x=1;assert(closef(CF_ClipBox(&b,&wall,1,.7f),0));puts("PASS: native movement coefficients and swept AABB axis clipping");return 0;
}
