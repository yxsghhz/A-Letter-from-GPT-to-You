"""Compile an explicit local letter manifest to one offline HTML file."""
from pathlib import Path
from html import escape
import argparse,base64,json,re

def build(manifest,output,css=None):
    root=manifest.resolve().parent
    doc=json.loads(manifest.read_text(encoding='utf-8-sig'))
    raw=Path(__file__).with_name('template.html').read_text('utf8')
    def media(name):
        file=(root/name).resolve()
        mime={'.jpg':'jpeg','.jpeg':'jpeg','.png':'png','.webp':'webp'}[file.suffix.lower()]
        return 'data:image/'+mime+';base64,'+base64.b64encode(file.read_bytes()).decode()
    def block(row):
        key=next(k for k in ('images','code','signature','title','quote','accent','pull','p') if k in row)
        if key in ('images','code'):
            cap=escape(row.get('caption',''))
            if key=='images':
                h=int(row.get('height',312))
                assert 80<=h<=700 and 1<=len(row[key])<=3
                images=''.join(f'<img src="{media(name)}" alt="{cap}" tabindex="0" role="button">' for name in row[key])
                area=f'<div class="album" style="height:{h}px">{images}</div>'
            else:
                area='<pre>'+escape(row[key])+'</pre>'
            return '<figure>'+area+'<figcaption>'+cap+'</figcaption></figure>'
        t=escape(row[key])
        if key=='signature':
            first,_,date=t.partition('\n')
            return f'<p class="sign"><b>{first}</b>{date}</p>'
        if key=='title':return '<h1>'+t+'</h1>'
        if key=='quote':return '<blockquote>'+t+'</blockquote>'
        return '<p class="'+('em' if key=='accent' else key)+'">'+t+'</p>'
    pages=[''.join(map(block,page)) for page in doc['pages']]
    if not pages or not all(pages):raise ValueError('Missing page content')
    tokens={k:escape(doc[k]) for k in ('title','date','to','sender','salute')}
    tokens.update(head=tokens['date'].replace('.',' · '),pages=json.dumps(pages,ensure_ascii=False).replace('<',r'\u003c'),fonts=css.read_text('utf8') if css else '')
    result=re.sub(r'@(title|date|to|sender|salute|head|pages|fonts)\b',lambda m:tokens[m[1]],raw)
    output.write_text(result,'utf8')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('manifest',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--css',type=Path,help='Trusted local font CSS with embedded data URLs')
    a=cli.parse_args()
    build(a.manifest,a.output,a.css)

