#!/usr/bin/env python3
"""Print the hidden key-value tags (PACK_NAME, game_version) of TW3K Workshop items. usage: ugc_kvtags.py <id>..."""
import ctypes as C, os, sys, time
LIB = '/mnt/data/SteamLibrary/steamapps/common/Sol Cesto/libsteam_api.so'
os.environ['SteamAppId'] = os.environ['SteamGameId'] = '779340'
L = C.CDLL(LIB); u64, p = C.c_uint64, C.c_void_p
L.SteamAPI_InitFlat.argtypes = [C.c_char_p]; L.SteamAPI_InitFlat.restype = C.c_int
L.SteamAPI_SteamUGC_v021.restype = p; L.SteamAPI_SteamUtils_v010.restype = p
L.SteamAPI_ISteamUGC_CreateQueryUGCDetailsRequest.argtypes = [p, C.POINTER(u64), C.c_uint32]; L.SteamAPI_ISteamUGC_CreateQueryUGCDetailsRequest.restype = u64
L.SteamAPI_ISteamUGC_SetReturnKeyValueTags.argtypes = [p, u64, C.c_bool]
L.SteamAPI_ISteamUGC_SetAllowCachedResponse.argtypes = [p, u64, C.c_uint32]
L.SteamAPI_ISteamUGC_SendQueryUGCRequest.argtypes = [p, u64]; L.SteamAPI_ISteamUGC_SendQueryUGCRequest.restype = u64
L.SteamAPI_ISteamUGC_GetQueryUGCNumKeyValueTags.argtypes = [p, u64, C.c_uint32]; L.SteamAPI_ISteamUGC_GetQueryUGCNumKeyValueTags.restype = C.c_uint32
L.SteamAPI_ISteamUGC_GetQueryUGCKeyValueTag.argtypes = [p, u64, C.c_uint32, C.c_uint32, C.c_char_p, C.c_uint32, C.c_char_p, C.c_uint32]
L.SteamAPI_ISteamUGC_ReleaseQueryUGCRequest.argtypes = [p, u64]
L.SteamAPI_ISteamUtils_IsAPICallCompleted.argtypes = [p, u64, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_IsAPICallCompleted.restype = C.c_bool
L.SteamAPI_ISteamUtils_GetAPICallResult.argtypes = [p, u64, p, C.c_int, C.c_int, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_GetAPICallResult.restype = C.c_bool
class Done(C.Structure):  # SteamUGCQueryCompleted_t, 3401
    _pack_ = 4; _layout_ = 'ms'
    _fields_ = [('handle', u64), ('result', C.c_int), ('n', C.c_uint32), ('total', C.c_uint32), ('cached', C.c_bool), ('cursor', C.c_char * 256)]
err = C.create_string_buffer(1024)
if L.SteamAPI_InitFlat(err): sys.exit(err.value)
ugc, utils = L.SteamAPI_SteamUGC_v021(), L.SteamAPI_SteamUtils_v010()
ids = [int(x) for x in sys.argv[1:]]
q = L.SteamAPI_ISteamUGC_CreateQueryUGCDetailsRequest(ugc, (u64 * len(ids))(*ids), len(ids))
L.SteamAPI_ISteamUGC_SetReturnKeyValueTags(ugc, q, True); L.SteamAPI_ISteamUGC_SetAllowCachedResponse(ugc, q, 0)
call = L.SteamAPI_ISteamUGC_SendQueryUGCRequest(ugc, q); f = C.c_bool()
while not L.SteamAPI_ISteamUtils_IsAPICallCompleted(utils, call, C.byref(f)): L.SteamAPI_RunCallbacks(); time.sleep(0.3)
d = Done(); L.SteamAPI_ISteamUtils_GetAPICallResult(utils, call, C.byref(d), C.sizeof(d), 3401, C.byref(f))
for i, fid in enumerate(ids[:d.n]):
    kv = []
    for j in range(L.SteamAPI_ISteamUGC_GetQueryUGCNumKeyValueTags(ugc, q, i)):
        k, v = C.create_string_buffer(256), C.create_string_buffer(256)
        L.SteamAPI_ISteamUGC_GetQueryUGCKeyValueTag(ugc, q, i, j, k, 256, v, 256); kv.append((k.value.decode(), v.value.decode()))
    print(fid, kv)
L.SteamAPI_ISteamUGC_ReleaseQueryUGCRequest(ugc, q); L.SteamAPI_Shutdown()
