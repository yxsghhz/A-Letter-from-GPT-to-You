"""Animate a 1080x1920 page stack and mux a silent, seekable MP4."""
import cv2 as cv, numpy as np, json, argparse, subprocess, math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
cv.setNumThreads(2)
FPS=25
def read(path):
    frame=cv.imdecode(np.fromfile(path,dtype=np.uint8),cv.IMREAD_COLOR)
    if frame is None or frame.shape!=(1920,1080,3):raise ValueError(str(path))
    return frame
def write(path,frame):
    ok,data=cv.imencode('.jpg',frame,[cv.IMWRITE_JPEG_QUALITY,97])
    if not ok:raise IOError(path)
    data.tofile(path)
def curve(t):
    return t*t*(3-2*t)
def flip(a,b,t):
    # Oblique crease, rounded return and a shaded paper reverse.
    t=curve(t)
    out=b.copy()
    h,w=1740,1044
    A=a[90:1830,18:1062]
    B=out[90:1830,18:1062]
    y=np.arange(h,dtype=np.float32)[:,None]
    x=np.arange(w,dtype=np.float32)[None,:]
    angle=math.sin(math.pi*t)
    edge=w*(1-t)+angle*((.48-y/h)*205+27*np.sin(y/h*3.14))
    u=edge-x
    depth=angle*w*.345+1
    # Mirror faint print on the back, with varying light at the fold.
    srcx=np.clip(edge+u,0,w-1)
    srcy=np.clip(y-u*.17*angle,0,h-1)
    back=cv.remap(A,srcx,srcy,cv.INTER_LINEAR)
    back=cv.addWeighted(back,.056,np.full_like(back,[215,231,242]),.944,0)
    s=np.clip(u/depth,0,1)
    shade=.84+.21*np.sin(s*2.95)+.038*np.cos(s*3.14)
    shade-=.105*np.exp(-u.clip(0)/13)
    shade=np.where(u<0,1-.32*angle*np.exp(np.minimum(u,0)/70),shade)
    shade=np.where(u>=depth,1-.2*angle*np.exp(np.minimum(depth-u,0)/24),shade)
    B[u>=depth]=A[u>=depth]
    m=(u>=0)&(u<depth)
    B[m]=back[m]
    B[:]=cv.multiply(B,cv.merge([shade]*3),dtype=cv.CV_8U)
    return out
def assemble(d,dest,rate,seconds,encoder,reuse=False):
    records=json.loads((d/'pages.json').read_text('utf8'))
    lines=['ffconcat version 1.0'];total=0
    def add(name,n=1):
        nonlocal total
        lines.extend(['file '+name,'duration %.4f'%(n/FPS)])
        total+=n
    add('cover.jpg',55)
    for i in range(39):add(f'open{i:02}.jpg')
    a,b=read(d/'open38.jpg'),read(d/'p01.jpg')
    for i in range(14):
        n='rise%02d.jpg'%i;u=curve((i+1)/15)
        slide=cv.warpAffine(b,np.float32([[1,0,0],[0,1,155*(1-u)]]),(1080,1920),borderMode=cv.BORDER_REPLICATE)
        write(d/n,cv.addWeighted(a,1-u,slide,u,0));add(n)
    for idx,row in enumerate(records,1):
        n=f'p{idx:02}.jpg'
        hold=seconds or max(10,60*row['length']/rate+1.2)
        print(idx,round(total/FPS,2),round(hold,2),flush=True)
        add(n,round(hold*FPS))
        if idx==len(records):break
        a,b=read(d/n),read(d/f'p{idx+1:02}.jpg')
        def make(j):
            name=f'turn{idx:02}_{j:02}.jpg'
            if not reuse or not (d/name).exists():write(d/name,flip(a,b,j/25))
            return name
        with ThreadPoolExecutor(max_workers=3) as pool:
            for name in pool.map(make,range(1,25)):add(name)
    add(n,38);lines.append('file '+n)
    manifest=d/('fast.ffconcat' if seconds else 'read.ffconcat')
    manifest.write_text('\n'.join(lines)+'\n','utf8')
    print('duration',total/FPS,flush=True)
    codec=['-c:v','libx264','-preset','veryfast','-crf','17'] if encoder=='cpu' else ['-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','17','-b:v','0']
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',str(manifest),'-an','-vf','fps=25,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*codec,'-frames:v',str(total),'-g','200','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(dest)],check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height:format=duration','-of','json',str(dest)]))
    assert len(info['streams'])==1 and info['streams'][0]['codec_name']=='h264' and abs(float(info['format']['duration'])-total/FPS)<.12,info
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('stage',type=Path)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--cpm',type=float,default=330)
    cli.add_argument('--seconds',type=float,default=0,help='fixed seconds per page instead of reading time')
    cli.add_argument('--encoder',choices=['cpu','nvenc'],default='cpu')
    cli.add_argument('--reuse',action='store_true',help='only for an identical set of page captures')
    a=cli.parse_args()
    if a.cpm<=0 or (a.seconds and a.seconds<1):cli.error('invalid timing')
    assemble(a.stage,a.dest,a.cpm,a.seconds,a.encoder,a.reuse)


