#include <node_api.h>
#include <stdint.h>
#include <stddef.h>
/* Convert 4096 little-endian Java block states to Classic byte IDs.
 * The mapping table is supplied by JS so there is one source of truth. */
static napi_value decode(napi_env env, napi_callback_info info) {
    size_t argc=2, n=0, m=0; napi_value a[2], out; void *src, *table, *dst;
    if(napi_get_cb_info(env,info,&argc,a,NULL,NULL)!=napi_ok || argc!=2 ||
       napi_get_buffer_info(env,a[0],&src,&n)!=napi_ok || n!=8192 ||
       napi_get_buffer_info(env,a[1],&table,&m)!=napi_ok || m!=65536) {
        napi_throw_type_error(env,NULL,"Expected 8192-byte section and 65536-byte mapping table"); return NULL;
    }
    if(napi_create_buffer(env,4096,&dst,&out)!=napi_ok) return NULL;
    const uint8_t *s=(const uint8_t*)src, *t=(const uint8_t*)table;
    uint8_t *d=(uint8_t*)dst;
    for(size_t i=0;i<4096;i++) d[i]=t[(unsigned)s[i*2] | ((unsigned)s[i*2+1]<<8)];
    return out;
}
static napi_value init(napi_env env,napi_value exports){
    napi_value fn; napi_create_function(env,"decodeSection",NAPI_AUTO_LENGTH,decode,NULL,&fn);
    napi_set_named_property(env,exports,"decodeSection",fn); return exports;
}
NAPI_MODULE(NODE_GYP_MODULE_NAME,init)
