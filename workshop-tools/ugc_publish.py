#!/usr/bin/env python3
"""Create/update a TW3K Workshop item through the running Steam client (Steamworks flat API via ctypes).

Replaces steamcmd + the separate tag fix: one SubmitItemUpdate sets content, preview, title,
description, visibility, Workshop tags (mod, ui) and the hidden key-value tags the TW3K launcher
needs (PACK_NAME = lowercase pack file name, game_version = 65543).

usage: ugc_publish.py <item.vdf> [--private] [--desc-only]
Reads appid/contentfolder/previewfile/visibility/title/description/changenote/publishedfileid from the
steamcmd-style vdf; publishedfileid 0 creates a new item and the new id is written back into the vdf.
--desc-only updates an existing item's title/description only (no content, preview, tags or visibility).
"""
import ctypes as C, os, re, sys, time, glob

LIB = '/mnt/data/SteamLibrary/steamapps/common/Sol Cesto/libsteam_api.so'  # SDK with SteamUGC_v021
TAGS = [b'mod', b'ui']
GAME_VERSION = b'65543'

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) != 1:
    known = sorted(glob.glob(os.path.expanduser('~/src/playground/*-release/upload/*.vdf')))
    sys.exit(__doc__ + '\nitem files found:\n' + '\n'.join('  ' + k for k in known))
vdf_path = args[0]
src = open(vdf_path, encoding='utf-8').read()
def field(k):
    m = re.search(r'"%s"\s*"((?:[^"\\]|\\.)*)"' % k, src, re.S)
    return m.group(1) if m else None
appid = int(field('appid')); folder = field('contentfolder'); preview = field('previewfile')
vis = 2 if '--private' in sys.argv else int(field('visibility') or 0)
fid = int(field('publishedfileid') or 0)
packs = [os.path.basename(p) for p in glob.glob(os.path.join(folder, '*.pack'))]
assert len(packs) == 1, packs
pack_name = packs[0].lower().encode()

os.environ['SteamAppId'] = os.environ['SteamGameId'] = str(appid)
L = C.CDLL(LIB)
u64, p = C.c_uint64, C.c_void_p
L.SteamAPI_InitFlat.argtypes = [C.c_char_p]; L.SteamAPI_InitFlat.restype = C.c_int
L.SteamAPI_SteamUGC_v021.restype = p; L.SteamAPI_SteamUtils_v010.restype = p
L.SteamAPI_RunCallbacks.restype = None; L.SteamAPI_Shutdown.restype = None
L.SteamAPI_ISteamUGC_CreateItem.argtypes = [p, C.c_uint32, C.c_int]; L.SteamAPI_ISteamUGC_CreateItem.restype = u64
L.SteamAPI_ISteamUGC_StartItemUpdate.argtypes = [p, C.c_uint32, u64]; L.SteamAPI_ISteamUGC_StartItemUpdate.restype = u64
for n in ('SetItemTitle', 'SetItemDescription', 'SetItemContent', 'SetItemPreview', 'SetItemMetadata'):
    f = getattr(L, 'SteamAPI_ISteamUGC_' + n); f.argtypes = [p, u64, C.c_char_p]; f.restype = C.c_bool
L.SteamAPI_ISteamUGC_SetItemVisibility.argtypes = [p, u64, C.c_int]; L.SteamAPI_ISteamUGC_SetItemVisibility.restype = C.c_bool
L.SteamAPI_ISteamUGC_SetItemTags.argtypes = [p, u64, p, C.c_bool]; L.SteamAPI_ISteamUGC_SetItemTags.restype = C.c_bool
L.SteamAPI_ISteamUGC_RemoveItemKeyValueTags.argtypes = [p, u64, C.c_char_p]; L.SteamAPI_ISteamUGC_RemoveItemKeyValueTags.restype = C.c_bool
L.SteamAPI_ISteamUGC_AddItemKeyValueTag.argtypes = [p, u64, C.c_char_p, C.c_char_p]; L.SteamAPI_ISteamUGC_AddItemKeyValueTag.restype = C.c_bool
L.SteamAPI_ISteamUGC_SubmitItemUpdate.argtypes = [p, u64, C.c_char_p]; L.SteamAPI_ISteamUGC_SubmitItemUpdate.restype = u64
L.SteamAPI_ISteamUGC_GetItemUpdateProgress.argtypes = [p, u64, C.POINTER(u64), C.POINTER(u64)]; L.SteamAPI_ISteamUGC_GetItemUpdateProgress.restype = C.c_int
L.SteamAPI_ISteamUtils_IsAPICallCompleted.argtypes = [p, u64, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_IsAPICallCompleted.restype = C.c_bool
L.SteamAPI_ISteamUtils_GetAPICallResult.argtypes = [p, u64, p, C.c_int, C.c_int, C.POINTER(C.c_bool)]; L.SteamAPI_ISteamUtils_GetAPICallResult.restype = C.c_bool

class CreateItemResult(C.Structure):      # k_iCallback 3403, Linux pack 4
    _pack_ = 4; _layout_ = 'ms'; _fields_ = [('result', C.c_int), ('fid', u64), ('legal', C.c_bool)]
class SubmitItemUpdateResult(C.Structure):  # k_iCallback 3404
    _pack_ = 4; _layout_ = 'ms'; _fields_ = [('result', C.c_int), ('legal', C.c_bool), ('fid', u64)]
class StrArr(C.Structure):
    _fields_ = [('strings', C.POINTER(C.c_char_p)), ('n', C.c_int32)]

err = C.create_string_buffer(1024)
r = L.SteamAPI_InitFlat(err)
if r != 0: sys.exit('SteamAPI_InitFlat failed (%d): %s' % (r, err.value.decode(errors='replace')))
ugc, utils = L.SteamAPI_SteamUGC_v021(), L.SteamAPI_SteamUtils_v010()

def wait(call, struct, cb, show=None):
    failed = C.c_bool()
    while not L.SteamAPI_ISteamUtils_IsAPICallCompleted(utils, call, C.byref(failed)):
        L.SteamAPI_RunCallbacks(); time.sleep(0.5)
        if show: show()
    out = struct()
    ok = L.SteamAPI_ISteamUtils_GetAPICallResult(utils, call, C.byref(out), C.sizeof(out), cb, C.byref(failed))
    if not ok or failed.value: sys.exit('API call failed')
    return out

try:
    if fid == 0:
        res = wait(L.SteamAPI_ISteamUGC_CreateItem(ugc, appid, 0), CreateItemResult, 3403)
        if res.result != 1: sys.exit('CreateItem EResult %d' % res.result)
        fid = res.fid
        open(vdf_path, 'w', encoding='utf-8').write(re.sub(r'("publishedfileid"\s*)"0"', r'\g<1>"%d"' % fid, src))
        print('created item', fid, '(id written to the vdf)')
    h = L.SteamAPI_ISteamUGC_StartItemUpdate(ugc, appid, fid)
    if '--desc-only' in sys.argv:
        assert fid, 'item must exist for --desc-only'
        ok = [L.SteamAPI_ISteamUGC_SetItemTitle(ugc, h, field('title').encode()),
              L.SteamAPI_ISteamUGC_SetItemDescription(ugc, h, field('description').encode())]
        if not all(ok): sys.exit('a Set* call was rejected: %s' % ok)
        res = wait(L.SteamAPI_ISteamUGC_SubmitItemUpdate(ugc, h, (field('changenote') or '').encode()), SubmitItemUpdateResult, 3404)
        print('submit EResult', res.result, '| item', fid); sys.exit(0 if res.result == 1 else 1)
    ok = [L.SteamAPI_ISteamUGC_SetItemTitle(ugc, h, field('title').encode()),
          L.SteamAPI_ISteamUGC_SetItemDescription(ugc, h, field('description').encode()),
          L.SteamAPI_ISteamUGC_SetItemContent(ugc, h, folder.encode()),
          L.SteamAPI_ISteamUGC_SetItemPreview(ugc, h, preview.encode()),
          L.SteamAPI_ISteamUGC_SetItemVisibility(ugc, h, vis)]
    arr = (C.c_char_p * len(TAGS))(*TAGS)
    ok.append(L.SteamAPI_ISteamUGC_SetItemTags(ugc, h, C.byref(StrArr(arr, len(TAGS))), False))
    for k, v in ((b'PACK_NAME', pack_name), (b'game_version', GAME_VERSION)):
        ok.append(L.SteamAPI_ISteamUGC_RemoveItemKeyValueTags(ugc, h, k))
        ok.append(L.SteamAPI_ISteamUGC_AddItemKeyValueTag(ugc, h, k, v))
    if not all(ok): sys.exit('a Set* call was rejected: %s' % ok)
    last = [0]
    def show():
        a, b = u64(), u64()
        st = L.SteamAPI_ISteamUGC_GetItemUpdateProgress(ugc, h, C.byref(a), C.byref(b))
        if time.time() - last[0] > 10 and b.value:
            last[0] = time.time(); print('  status %d: %.1f / %.1f MB' % (st, a.value / 1e6, b.value / 1e6), flush=True)
    res = wait(L.SteamAPI_ISteamUGC_SubmitItemUpdate(ugc, h, (field('changenote') or '').encode()),
               SubmitItemUpdateResult, 3404, show)
    print('submit EResult', res.result, '| needs legal agreement:', res.legal, '| item', fid)
    print('https://steamcommunity.com/sharedfiles/filedetails/?id=%d' % fid)
    sys.exit(0 if res.result == 1 else 1)
finally:
    L.SteamAPI_Shutdown()
