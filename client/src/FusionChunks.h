/* Continuous Java column cache, only used by the CubeFusion bridge. */
#ifndef CC_FUSION_CHUNKS_H
#define CC_FUSION_CHUNKS_H
#include "Core.h"
extern cc_uint32 Fusion_ChunkEpoch;
extern int Fusion_OriginX,Fusion_OriginZ;
void Fusion_ChunkReset(void);
void Fusion_ChunkPacket(cc_uint8* p);
#endif
