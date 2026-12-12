#include <assert.h>
#include <stdio.h>
#include "../client/src/FusionContainers.h"
int main(void){
 const int count[]={9,5,4,2,3,3,1,17};struct FusionContainerLayout l;int kind,i,j,x,y,xx,yy;
 for(kind=4;kind<=11;kind++){
  assert(!Fusion_ContainerLayout(kind,0,&l));assert(Fusion_ContainerLayout(kind,count[kind-4]+36,&l));
  for(i=0;i<l.count+36;i++){
   Fusion_ContainerSlot(kind,&l,i,&x,&y);assert(x>=0&&y>=0&&x+16<=l.w&&y+16<=l.h);
   for(j=0;j<i;j++){Fusion_ContainerSlot(kind,&l,j,&xx,&yy);assert(x+16<=xx||xx+16<=x||y+16<=yy||yy+16<=y);}
  }
 }
 assert(Fusion_ContainerLayout(11,38,&l));assert(!Fusion_ContainerLayout(11,50,&l));puts("Native container layouts passed");return 0;
}
