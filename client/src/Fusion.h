#ifndef CC_FUSION_H
#define CC_FUSION_H
#include "Core.h"
/* Only active when the bridge negotiates CubeFusionInventory + PluginMessages. */
extern cc_bool Fusion_Ready, Fusion_Models;
void Fusion_Reset(void);
void Fusion_Packet(cc_uint8* data);
void Fusion_ShowInventory(void);
void Fusion_HideInventory(void);
void Fusion_SelectSlot(int slot);
void Fusion_RenderHUD(int hotbarY);
void Fusion_HUDLost(void);
void Fusion_Interact(cc_bool dig);
void Fusion_CancelDig(void);
void Fusion_BeginClick(cc_bool dig);
void Fusion_EndUse(void);
void Fusion_Drop(cc_bool stack);
void Fusion_Movement(void);
void Fusion_SendPosition(void);
float Fusion_MoveScale(void);
float Fusion_JumpSpeed(void);
cc_bool Fusion_Sprinting(void);
extern cc_bool Fusion_Sneaking;
void Fusion_AtlasChanged(void);
void Fusion_RegisterTextures(void);
void Fusion_FreeTextures(void);
#endif
