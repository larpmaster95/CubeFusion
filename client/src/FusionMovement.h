/* Included by EntityComponents.c after its movement helpers. */
#include "FusionPhysicsMath.h"
#include "FusionModels.h"
static float CF_Axis(Vec3* v,int a){return a==0?v->x:a==1?v->y:v->z;}
static void CF_Shift(struct AABB* b,int a,float d){if(a==0){b->Min.x+=d;b->Max.x+=d;}else if(a==1){b->Min.y+=d;b->Max.y+=d;}else{b->Min.z+=d;b->Max.z+=d;}}
static float CF_ClipBox(struct AABB* b,struct AABB* c,int a,float d){int i;float lo,hi,cl,ch;for(i=0;i<3;i++)if(i!=a&&(CF_Axis(&b->Max,i)<=CF_Axis(&c->Min,i)||CF_Axis(&b->Min,i)>=CF_Axis(&c->Max,i)))return d;lo=CF_Axis(&b->Min,a);hi=CF_Axis(&b->Max,a);cl=CF_Axis(&c->Min,a);ch=CF_Axis(&c->Max,a);if(d>0&&hi<=cl)d=min(d,cl-hi);if(d<0&&lo>=ch)d=max(d,ch-lo);return d;}
static float CF_ClipAxis(struct AABB* b,int a,float d){int x,y,z;struct AABB area=*b,c;BlockID id;Vec3 o;int x0,x1,y0,y1,z0,z1;float result=d;if(!d)return 0;CF_Shift(&area,a,d);x0=Math_Floor(min(b->Min.x,area.Min.x));x1=Math_Floor(max(b->Max.x,area.Max.x));y0=Math_Floor(min(b->Min.y,area.Min.y))-1;y1=Math_Floor(max(b->Max.y,area.Max.y));z0=Math_Floor(min(b->Min.z,area.Min.z));z1=Math_Floor(max(b->Max.z,area.Max.z));
 for(y=y0;y<=y1;y++)for(z=z0;z<=z1;z++)for(x=x0;x<=x1;x++){id=World_GetPhysicsBlock(x,y,z);if(Blocks.Collide[id]!=COLLIDE_SOLID)continue;Vec3_Set(o,(float)x,(float)y,(float)z);if(Fusion_ModelKind[id]==1){int m=Fusion_ModelMeta[id];float low=(m&4)?.5f:0,high=(m&4)?0:.5f;Vec3_Set(c.Min,x,y+low,z);Vec3_Set(c.Max,x+1,y+low+.5f,z+1);result=CF_ClipBox(b,&c,a,result);Vec3_Set(c.Min,x,y+high,z);Vec3_Set(c.Max,x+1,y+high+.5f,z+1);switch(m&3){case 0:c.Min.x+=.5f;break;case 1:c.Max.x-=.5f;break;case 2:c.Min.z+=.5f;break;default:c.Max.z-=.5f;break;}result=CF_ClipBox(b,&c,a,result);}else{Vec3_Add(&c.Min,&o,&Blocks.MinBB[id]);Vec3_Add(&c.Max,&o,&Blocks.MaxBB[id]);result=CF_ClipBox(b,&c,a,result);}}
 CF_Shift(b,a,result);return result;}
static Vec3 CF_Resolve(struct AABB* b,Vec3 v){Vec3 out;out.y=CF_ClipAxis(b,1,v.y);out.x=CF_ClipAxis(b,0,v.x);out.z=CF_ClipAxis(b,2,v.z);return out;}
static void CF_MovePlayer(struct PhysicsComp* comp,Vec3 input,float baseSpeed){struct Entity* e=comp->Entity;struct CollisionsComp* c=comp->Collisions;struct AABB start,normal,step;Vec3 want,moved,trial;BlockID foot;int source;float friction,accel,drag=0,down;cc_bool grounded=e->OnGround,water=Entity_TouchesAnyWater(e),lava=Entity_TouchesAnyLava(e),ladder=Entity_TouchesAnyRope(e);
 foot=World_GetPhysicsBlock(Math_Floor(e->Position.x),Math_Floor(e->Position.y-.05f),Math_Floor(e->Position.z));source=Fusion_JavaBlock[foot];friction=Fusion_Friction(source,grounded);accel=Fusion_Acceleration(friction,grounded,Fusion_Sprinting(),Fusion_MoveScale());if(water||lava)accel=.02f;if(Fusion_Sneaking&&!grounded)accel*=.3f;
 if(Math_AbsF(e->Velocity.x)<.005f)e->Velocity.x=0;if(Math_AbsF(e->Velocity.y)<.005f)e->Velocity.y=0;if(Math_AbsF(e->Velocity.z)<.005f)e->Velocity.z=0;
 PhysicsComp_MoveHor(comp,input,accel);if(source==88){e->Velocity.x*=.4f;e->Velocity.z*=.4f;}if(baseSpeed<1&&source!=88&&!water&&!lava){e->Velocity.x*=baseSpeed;e->Velocity.z*=baseSpeed;}
 if(ladder){Math_Clamp(e->Velocity.x,-.15f,.15f);Math_Clamp(e->Velocity.z,-.15f,.15f);e->Velocity.y=max(-.15f,e->Velocity.y);if(Fusion_Sneaking&&e->Velocity.y<0)e->Velocity.y=0;}
 want=e->Velocity;Math_Clamp(want.x,-8.0f,8.0f);Math_Clamp(want.y,-8.0f,8.0f);Math_Clamp(want.z,-8.0f,8.0f);
 if(Fusion_Sneaking&&grounded){while(want.x&&!Fusion_HasFloor(e,want.x,0))want.x=Math_AbsF(want.x)<=.05f?0:want.x+(want.x>0?-.05f:.05f);while(want.z&&!Fusion_HasFloor(e,0,want.z))want.z=Math_AbsF(want.z)<=.05f?0:want.z+(want.z>0?-.05f:.05f);while(want.x&&want.z&&!Fusion_HasFloor(e,want.x,want.z)){want.x=Math_AbsF(want.x)<=.05f?0:want.x+(want.x>0?-.05f:.05f);want.z=Math_AbsF(want.z)<=.05f?0:want.z+(want.z>0?-.05f:.05f);}}
 Entity_GetBounds(e,&start);normal=start;moved=CF_Resolve(&normal,want);
 if((grounded||(want.y<0&&moved.y!=want.y))&&(moved.x!=want.x||moved.z!=want.z)&&want.y<=0&&!water&&!lava){step=start;trial.y=CF_ClipAxis(&step,1,.6f);trial.x=CF_ClipAxis(&step,0,want.x);trial.z=CF_ClipAxis(&step,2,want.z);down=CF_ClipAxis(&step,1,-trial.y);trial.y+=down;if(trial.x*trial.x+trial.z*trial.z>moved.x*moved.x+moved.z*moved.z){moved=trial;normal=step;}}
 e->Position.x=(normal.Min.x+normal.Max.x)*.5f;e->Position.y=normal.Min.y;e->Position.z=(normal.Min.z+normal.Max.z)*.5f;
 c->HitXMin=want.x>0&&moved.x!=want.x;c->HitXMax=want.x<0&&moved.x!=want.x;c->HitZMin=want.z>0&&moved.z!=want.z;c->HitZMax=want.z<0&&moved.z!=want.z;c->HitYMin=want.y>0&&moved.y!=want.y;c->HitYMax=want.y<0&&moved.y!=want.y;{struct AABB probe=normal;e->OnGround=c->HitYMax||(want.y<=0&&CF_ClipAxis(&probe,1,-.001f)>-.001f);}
 e->Velocity.x=moved.x==want.x?want.x:0;e->Velocity.y=moved.y==want.y?want.y:0;e->Velocity.z=moved.z==want.z?want.z:0;
 foot=World_GetPhysicsBlock(Math_Floor(e->Position.x),Math_Floor(e->Position.y-.05f),Math_Floor(e->Position.z));
 if(Fusion_JavaBlock[foot]==165&&want.y<0&&e->OnGround&&!Fusion_Sneaking){e->Velocity.y=-want.y;e->OnGround=false;}
 if(water||lava){drag=water?.8f:.5f;e->Velocity.x*=drag;e->Velocity.z*=drag;e->Velocity.y=Fusion_LiquidGravity(e->Velocity.y,drag);}else{if(ladder&&Collisions_HitHorizontal(c))e->Velocity.y=.2f;e->Velocity.x*=friction;e->Velocity.z*=friction;e->Velocity.y=Fusion_Gravity(e->Velocity.y);}
 if(e->OnGround)comp->MultiJumps=0;
}
