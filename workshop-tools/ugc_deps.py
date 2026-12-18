#!/usr/bin/env python3
"""Add required items to a TW3K Workshop item through the running Steam client (Steamworks flat API via ctypes).

usage: ugc_deps.py <item id> <required item id>...
Adds "required items" (AddDependency) to an existing Workshop item; nothing else changes.
"""
import ctypes as C, json, os, sys, time

LIB = '/mnt/data/SteamLibrary/steamapps/common/Sol Cesto/libsteam_api.so'  # SDK with SteamUGC_v021

if len(sys.argv) < 3: sys.exit(__doc__)
appid = 779340; fid = int(sys.argv[1]); kids = [int(x) for x in sys.argv[2:]]

os.environ['SteamAppId'] = os.environ['SteamGameId'] = str(appid)
L = C.CDLL(LIB)
u64, p = C.c_uint64, C.c_void_p
L.SteamAPI_InitFlat.argtypes = [C.c_char_p]; L.SteamAPI_InitFlat.restype = C.c_int
L.SteamAPI_SteamUGC_v021.restype = p; L.SteamAPI_SteamUtils_v010.restype = p
L.SteamAPI_RunCallbacks.restype = None; L.SteamAPI_Shutdown.restype = None
L.SteamAPI_ISteamUGC_CreateItem.argtypes = [p, C.c_uint32, C.c_int]; L.SteamAPI_ISteamUGC_CreateItem.restype = u64
L.SteamAPI_ISteamUGC_StartItemUpdate.argtypes = [p, C.c_uint32, u64]; L.SteamAPI_ISteamUGC_StartItemUpdate.restype = u64
for n in ('SetItemTitle', 'SetItemDescription', 'SetItemPreview'):
    f = getattr(L, 'SteamAPI_ISteamUGC_' + n); f.argtypes = [p, u64, C.c_char_p]; f.restype = C.c_bool
L.SteamAPI_ISteamUGC_SetItemVisibility.argtypes = [p, u64, C.c_int]; L.SteamAPI_ISteamUGC_SetItemVisibility.restype = C.c_bool
L.SteamAPI_ISteamUGC_SubmitItemUpdate.argtypes = [p, u64, C.c_char_p]; L.SteamAPI_ISteamUGC_SubmitItemUpdate.restype = u64
L.SteamAPI_ISteamUGC_AddDependency.argtypes = [p, u64, u64]; L.SteamAPI_ISteamUGC_AddDependency.restype = u64
L.SteamAPI_ISteamUtils_IsAPICallCompleted.argtypes = [p, u64, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_IsAPICallCompleted.restype = C.c_bool
L.SteamAPI_ISteamUtils_GetAPICallResult.argtypes = [p, u64, p, C.c_int, C.c_int, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_GetAPICallResult.restype = C.c_bool

class CreateItemResult(C.Structure):      # k_iCallback 3403, Linux pack 4
    _pack_ = 4; _layout_ = 'ms'; _fields_ = [('result', C.c_int), ('fid', u64), ('legal', C.c_bool)]
class SubmitItemUpdateResult(C.Structure):  # 3404
    _pack_ = 4; _layout_ = 'ms'; _fields_ = [('result', C.c_int), ('legal', C.c_bool), ('fid', u64)]
class AddUGCDependencyResult(C.Structure):  # 3412
    _pack_ = 4; _layout_ = 'ms'; _fields_ = [('result', C.c_int), ('fid', u64), ('child', u64)]

err = C.create_string_buffer(1024)
r = L.SteamAPI_InitFlat(err)
if r != 0: sys.exit('SteamAPI_InitFlat failed (%d): %s' % (r, err.value.decode(errors='replace')))
ugc, utils = L.SteamAPI_SteamUGC_v021(), L.SteamAPI_SteamUtils_v010()

def wait(call, struct, cb):
    failed = C.c_bool()
    while not L.SteamAPI_ISteamUtils_IsAPICallCompleted(utils, call, C.byref(failed)):
        L.SteamAPI_RunCallbacks(); time.sleep(0.3)
    out = struct()
    ok = L.SteamAPI_ISteamUtils_GetAPICallResult(utils, call, C.byref(out), C.sizeof(out), cb, C.byref(failed))
    if not ok or failed.value: sys.exit('API call failed')
    return out

try:
    for c in kids:
        res = wait(L.SteamAPI_ISteamUGC_AddDependency(ugc, fid, c), AddUGCDependencyResult, 3412)
        print('  add', c, 'EResult', res.result)
        if res.result != 1: sys.exit(1)
finally:
    L.SteamAPI_Shutdown()
