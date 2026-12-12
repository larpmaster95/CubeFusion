/* Shared layout tables for native Java container screens. Slots are protocol order. */
#ifndef FUSION_CONTAINERS_H
#define FUSION_CONTAINERS_H
struct FusionContainerLayout { int w,h,count,invY,hotY,invX; };
static int Fusion_ContainerLayout(int kind,int n,struct FusionContainerLayout* l){
 /* kind = wire kind; n includes player inventory (36). */
 int count=n-36; l->w=176;l->h=166;l->invY=84;l->hotY=142;l->invX=8;l->count=count;
 switch(kind){
 case 4:return count==9; /* dispenser/dropper */
 case 5:l->h=133;l->invY=51;l->hotY=109;return count==5;
 case 6:return count==4; /* brewing */
 case 7:return count==2; /* enchant */
 case 8:case 9:return count==3; /* anvil/trading */
 case 10:l->w=230;l->h=219;l->invX=36;l->invY=137;l->hotY=195;return count==1;
 case 11:return count==2||count==17; /* horse +/- chest */
 default:return 0;
 }
}
static void Fusion_ContainerSlot(int kind,const struct FusionContainerLayout* l,int i,int* x,int* y){
 static const int brewing[4][2]={{56,46},{79,53},{102,46},{79,17}};
 static const int anvil[3][2]={{27,47},{76,47},{134,47}};
 static const int trade[3][2]={{35,53},{61,53},{120,53}};
 if(i>=l->count){int j=i-l->count;*x=l->invX+(j%9)*18;*y=j<27?l->invY+(j/9)*18:l->hotY;return;}
 switch(kind){
 case 4:*x=62+(i%3)*18;*y=17+(i/3)*18;break;
 case 5:*x=44+i*18;*y=20;break;
 case 6:*x=brewing[i][0];*y=brewing[i][1];break;
 case 7:*x=15+i*20;*y=47;break;
 case 8:*x=anvil[i][0];*y=anvil[i][1];break;
 case 9:*x=trade[i][0];*y=trade[i][1];break;
 case 10:*x=136;*y=110;break;
 case 11:if(i<2){*x=8;*y=18+i*18;}else{*x=80+((i-2)%5)*18;*y=18+((i-2)/5)*18;}break;
 default:*x=*y=-1;break;
 }
}
#endif
