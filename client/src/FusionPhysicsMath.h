#ifndef CF_PHYSICS_MATH_H
#define CF_PHYSICS_MATH_H
/* Independently implemented Java-mode 20Hz movement coefficients. */
static float Fusion_Friction(int javaId,int grounded){if(!grounded)return .91f;return .91f*(javaId==79||javaId==174?.98f:javaId==165?.8f:.6f);}
static float Fusion_Acceleration(float friction,int grounded,int sprint,float scale){return grounded?.1f*scale*.16277136f/(friction*friction*friction):.02f*(sprint?1.3f:1.0f);}
static float Fusion_Gravity(float vy){return (vy-.08f)*.98f;}
static float Fusion_LiquidGravity(float vy,float drag){return vy*drag-.02f;}
#endif
