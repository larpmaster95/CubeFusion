#ifndef CC_FUSION_DECOR_H
#define CC_FUSION_DECOR_H
#include "Core.h"
struct Entity;
void FusionDecor_Packet(cc_uint8* p);
void FusionDecor_Reset(void);
void FusionDecor_Lost(void);
void FusionDecor_Render(void);
void FusionDecor_Cape(struct Entity* e);
#endif
