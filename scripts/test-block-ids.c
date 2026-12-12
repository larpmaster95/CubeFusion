/* Regression test for the exact CPE air alias bug in 0.8. */
#include <assert.h>
#include <stdio.h>
#include "../client/src/Protocol.c"
cc_uint16 Mem_ReadU16_BE(const void* ptr) { const cc_uint8* p=ptr; return (p[0]<<8)|p[1]; }
int main(void) {
 cc_uint8 zero[2]={0,0}, maxId[2]={2,255}, invalid[2]={3,0}, invalid2[2]={3,15}, maxWide[2]={15,255}, tooWide[2]={16,0};
 assert(BLOCK_COUNT==4096);
 extBlocks_Ext.serverVersion=1;
 fusionInventory_Ext.serverVersion=1;
 assert(!BlockDefs_ValidWireID(zero));
 assert(BlockDefs_ValidWireID(maxId));
 assert(!BlockDefs_ValidWireID(invalid));
 assert(!BlockDefs_ValidWireID(invalid2));
 fusionWide_Ext.serverVersion=1;
 assert(BlockDefs_ValidWireID(invalid));
 assert(BlockDefs_ValidWireID(maxWide));
 assert(!BlockDefs_ValidWireID(tooWide));
 assert(!BlockDefs_ValidWireID(zero));
 fusionWide_Ext.serverVersion=0;
 fusionInventory_Ext.serverVersion=0;
 assert(BlockDefs_ValidWireID(zero)); /* unchanged legacy air policy */
 assert(!BlockDefs_ValidWireID(invalid));
 puts("PASS: native CPE definition guard rejects overflow and protects Java-mode air");
 return 0;
}
