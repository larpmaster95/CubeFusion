"""Preserve user-provided Java resources, never bytecode or executable files.
The inner archive is opaque to ClassiCube's basename-based texture loader.
"""
import collections,hashlib,io,json,pathlib,zipfile
MAX_FILE=16*1024*1024
MAX_TOTAL=64*1024*1024
MAX_FILES=12000
EXTENSIONS={'.png','.json','.mcmeta','.lang','.bin','.txt','.vsh','.fsh','.ogg','.wav'}
def archive_resources(z):
    if not z:return None,None
    counts=collections.Counter();records=[];seen=set();total=0;buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as out:
        for info in z.infolist():
            name=info.filename;parts=name.split('/')
            if info.is_dir() or '\\' in name or any(p in ('','.','..') for p in parts):continue
            if name in ('pack.png','pack.mcmeta'):cat='pack'
            elif len(parts)>=4 and parts[:2]==['assets','minecraft'] and pathlib.PurePosixPath(name).suffix.lower() in EXTENSIONS:
                cat='/'.join(parts[2:4]) if parts[2] in ('textures','models','shaders') else parts[2]
            else:continue
            if name in seen:raise ValueError('Duplicate resource: '+name)
            if info.file_size>MAX_FILE or total+info.file_size>MAX_TOTAL or len(records)>=MAX_FILES:raise ValueError('Java resource archive exceeds safety limits')
            data=z.read(info);total+=len(data);seen.add(name);counts[cat]+=1
            out.writestr(name,data);records.append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    if not records:return None,None
    return buf.getvalue(),{'version':1,'count':len(records),'bytes':total,'categories':dict(sorted(counts.items())),'files':records}
def read_manifest(pack):
    try:
        with zipfile.ZipFile(pack) as z:
            i=z.getinfo('fusion-assets-manifest.json')
            if i.file_size>4*1024*1024:return {}
            return json.loads(z.read(i))
    except (OSError,ValueError,KeyError,zipfile.BadZipFile):return {}
