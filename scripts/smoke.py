"""Test the assembled package with the exact bundled runtime, no credentials."""
import argparse, os, pathlib, subprocess
p=argparse.ArgumentParser();p.add_argument('--target',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]/'packages/staging'/('CubeFusion-'+a.target)
win=a.target.startswith('Windows');node=root/'runtime'/('node.exe' if win else 'node')
subprocess.run([str(node),'-e',"if (!require('./src/blocks').native) throw Error('missing native decoder'); require('minecraft-protocol'); console.log('bundled protocol loaded')"],cwd=root,check=True,timeout=90)
subprocess.run([str(node),'--test',*[str(p.relative_to(root)) for p in sorted((root/'test').glob('*.test.js'))]],cwd=root,check=True,timeout=90)
subprocess.run([str(root/('CubeFusion.exe' if win else 'CubeFusion')),'--self-test'],cwd=root,check=True,timeout=90)
print('Packaged smoke tests passed')
