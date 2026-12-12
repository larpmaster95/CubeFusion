#ifndef CF_BAKED_H
#define CF_BAKED_H
#include "Core.h"
#include "Constants.h"
#include "BlockID.h"
struct FusionQuad { cc_uint16 tex; cc_uint8 face, flags; cc_int16 p[20]; };
struct FusionBakedModel { struct FusionQuad* quads; int count; };
extern struct FusionBakedModel Fusion_Baked[BLOCK_COUNT];
extern int Fusion_BakedMaxTexture;
#endif
