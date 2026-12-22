"""Run from any working directory. All generated data stays under the specified directory."""
from pathlib import Path
import argparse, json, subprocess, sys, tempfile
from build import build

BASE=Path(__file__).resolve().parent

def run(*args):
    subprocess.run(list(map(str,args)),check=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('manifest',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--mode',choices=['web','proof','full'],default='full')
    p.add_argument('--fast',action='store_true',help='Also export a four-second-per-page cut')
    p.add_argument('--encoder',default='cpu',choices=['cpu','nvenc'])
    p.add_argument('--cpm',type=int,default=330)
    p.add_argument('--system-fonts',action='store_true')
    a=p.parse_args()
    out=a.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    if any(out.iterdir()):p.error('Choose an empty output directory')
    doc=json.loads(a.manifest.read_text('utf-8-sig'))
    expected=[''.join(b[k] for b in page for k in ('p','quote','title','accent','pull','signature') if k in b) for page in doc['pages']]
    with tempfile.TemporaryDirectory(dir=out) as folder:
        tmp=Path(folder)
        css=None
        if not a.system_fonts:
            css=tmp/'fonts.css'
            run('node',BASE/'fonts.cjs',a.manifest,css)
        web=out/'letter.html'
        build(a.manifest,web,css)
        if a.mode=='web':return
        proof=a.mode=='proof'
        run('node',BASE/'capture.cjs',web,tmp,'--proof' if proof else '--png')
        data=json.loads((tmp/'pages.json').read_text('utf8'))
        compact=lambda s:''.join(s.split())
        if list(map(compact,expected))!=[compact(r['text']) for r in data]:raise ValueError('Body text has changed')
        (tmp/'cover.jpg').rename(out/'cover.jpg')
        if proof:
            for f in tmp.glob('p*.jpg'):f.rename(out/f.name)
            return
        (tmp/'sheets').rename(out/'pages')
        import shutil
        shutil.copyfile(out/'cover.jpg',tmp/'cover.jpg')
        command=(sys.executable,BASE/'movie.py',tmp)
        run(*command,out/'letter.mp4','--cpm',a.cpm,'--encoder',a.encoder)
        if a.fast:run(*command,out/'preview.mp4','--seconds',4,'--encoder',a.encoder,'--reuse')
if __name__=='__main__':main()
