#!/usr/bin/env python3
"""Subscribe the running Steam client to TW3K Workshop items. usage: ugc_subscribe.py <id>..."""
import ctypes as C, os, sys, time
LIB = '/mnt/data/SteamLibrary/steamapps/common/Sol Cesto/libsteam_api.so'
os.environ['SteamAppId'] = os.environ['SteamGameId'] = '779340'
L = C.CDLL(LIB); u64, p = C.c_uint64, C.c_void_p
L.SteamAPI_InitFlat.argtypes = [C.c_char_p]; L.SteamAPI_InitFlat.restype = C.c_int
L.SteamAPI_SteamUGC_v021.restype = p; L.SteamAPI_SteamUtils_v010.restype = p
L.SteamAPI_ISteamUGC_SubscribeItem.argtypes = [p, u64]; L.SteamAPI_ISteamUGC_SubscribeItem.restype = u64
L.SteamAPI_ISteamUGC_GetItemState.argtypes = [p, u64]; L.SteamAPI_ISteamUGC_GetItemState.restype = C.c_uint32
L.SteamAPI_ISteamUtils_IsAPICallCompleted.argtypes = [p, u64, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_IsAPICallCompleted.restype = C.c_bool
L.SteamAPI_ISteamUtils_GetAPICallResult.argtypes = [p, u64, p, C.c_int, C.c_int, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_GetAPICallResult.restype = C.c_bool
class Res(C.Structure):  # RemoteStorageSubscribePublishedFileResult_t, 1313
    _pack_ = 4; _layout_ = 'ms'
    _fields_ = [('result', C.c_int), ('id', u64)]
err = C.create_string_buffer(1024)
if L.SteamAPI_InitFlat(err): sys.exit(err.value)
ugc, utils = L.SteamAPI_SteamUGC_v021(), L.SteamAPI_SteamUtils_v010()
for fid in map(int, sys.argv[1:]):
    call = L.SteamAPI_ISteamUGC_SubscribeItem(ugc, fid); f = C.c_bool()
    while not L.SteamAPI_ISteamUtils_IsAPICallCompleted(utils, call, C.byref(f)): L.SteamAPI_RunCallbacks(); time.sleep(0.2)
    r = Res(); L.SteamAPI_ISteamUtils_GetAPICallResult(utils, call, C.byref(r), C.sizeof(r), 1313, C.byref(f))
    print(fid, 'result', r.result, 'state', L.SteamAPI_ISteamUGC_GetItemState(ugc, fid))
L.SteamAPI_Shutdown()
