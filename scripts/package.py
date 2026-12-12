"""Create a portable distribution with a private Node runtime and frozen launcher."""
import argparse, hashlib, json, os, pathlib, shutil, subprocess, tarfile, zipfile
P=pathlib.Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--target',choices=['Windows-x64','Linux-x64'],required=True);args=a.parse_args()
win=args.target.startswith('Windows');name='CubeFusion-'+args.target
out=P/'packages';out.mkdir(exist_ok=True);stage=out/'staging'/name
if stage.exists():shutil.rmtree(stage)
shutil.copytree(P/'dist/CubeFusion',stage)
for d in ('src','node_modules','test','assets','examples'):
    shutil.copytree(P/d,stage/d,ignore=shutil.ignore_patterns('.bin'))
for f in ('package.json','package-lock.json','README.md','LICENSE','RUNNING.md'):
    shutil.copy2(P/f,stage/f)
(stage/'build/Release').mkdir(parents=True)
shutil.copy2(P/'build/Release/fusion.node',stage/'build/Release/fusion.node')
node=pathlib.Path(subprocess.check_output(['node','-p','process.execPath'],text=True).strip())
(stage/'runtime').mkdir();shutil.copy2(node,stage/'runtime'/('node.exe' if win else 'node'))
# Node's official distribution includes its license next to the root or bin directory.
for base in (node.parent,node.parent.parent):
    license=base/'LICENSE'
    if license.is_file():shutil.copy2(license,stage/'runtime/NODE-LICENSE.txt');break
else:raise RuntimeError('Node runtime license not found')
cc='ClassiCube.exe' if win else 'ClassiCube'
shutil.copy2(P/'renderer'/cc,stage/cc)
shutil.copy2(P/'renderer/license.txt',stage/'CLASSICUBE-LICENSE.txt')
(stage/'texpacks').mkdir(exist_ok=True)
shutil.copy2(P/'client/misc/cc_textures.zip',stage/'texpacks/default.zip')
shutil.copy2(P/'client/credits.txt',stage/'CLASSICUBE-CREDITS.txt')
shutil.copy2(P/'renderer/upstream-commit.txt',stage/'CLASSICUBE-COMMIT.txt')
if not win:
    for p in (stage/'CubeFusion',stage/cc,stage/'runtime/node'):p.chmod(0o755)
    script=stage/'Start-CubeFusion.sh';script.write_text('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec ./CubeFusion "$@"\n');script.chmod(0o755)
else:
    (stage/'Start-CubeFusion.cmd').write_text('@echo off\ncd /d "%~dp0"\nstart "" "%~dp0CubeFusion.exe"\n')
if win:
    archive=out/(name+'.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage.parent))
else:
    archive=out/(name+'.tar.gz')
    with tarfile.open(archive,'w:gz') as t:t.add(stage,arcname=name)
with archive.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
(out/(name+'.sha256')).write_text(f'{sha}  {archive.name}\n')
print(archive, archive.stat().st_size,sha)
