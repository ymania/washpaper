import argparse,re,hashlib
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from copy import deepcopy
a=argparse.ArgumentParser()
a.add_argument('src',type=Path)
a.add_argument('out',type=Path)
for k in ['clean','split']:
    a.add_argument('--'+k,type=lambda x:set(map(int,x.split(','))),default=set())
o=a.parse_args()
d=Document(o.src)
sha=lambda:hashlib.sha256(o.src.read_bytes()).hexdigest()
h=sha()
log=[h,'仅文档主体直属段落；不含表格、页眉脚注及继承样式。·为空格，↵为换行。']
space=re.compile(r'(?<=[一-鿿]) +(?=[一-鿿])')
w=lambda x:qn('w:'+x)
expected=[]
for i,p in enumerate(d.paragraphs,1):
    e=p._p
    shades=e.xpath('./w:pPr/w:shd|./w:r/w:rPr/w:shd')
    br=e.xpath('./w:r/w:br[not(@w:type) or @w:type="textWrapping"]|./w:r/w:cr')
    simple=all(n.tag in {w(t) for t in 'pPr r'.split()} for n in e) and all(n.tag in {w(t) for t in 'rPr t br cr'.split()} for r in p.runs for n in r._r) and not e.xpath('.//w:sectPr|.//w:numPr|.//w:pPrChange|.//w:rPrChange')
    before=p.text
    changes=[]
    if simple and i in o.clean:
        for s in shades:
            c=s.get(w('fill'),'').upper()
            if re.fullmatch(r'([A-F0-9]{2})\1\1',c) and int(c[:2],16)>=192 and not s.get(w('themeFill')) and s.get(w('val'),'clear') in ('clear','nil'):
                s.getparent().remove(s)
                changes.append('去底纹'+c)
        for t in e.xpath('./w:r/w:t'):
            x,n=space.subn('',t.text or '')
            if n:
                t.text=x
                changes.append(f'去空格{n}处')
    parts=[p.text]
    if simple and i in o.split and br and len(p.runs)==1 and len(br)==len(e.xpath('.//w:br|.//w:cr')) and all(x.strip() for x in p.text.split('\n')):
        parts=p.text.split('\n')
        r=p.runs[0]
        r.text=parts[0]
        anchor=e
        for x in parts[1:]:
            new=deepcopy(e)
            for k in list(new.attrib): del new.attrib[k]
            anchor.addnext(new)
            anchor=new
            from docx.text.paragraph import Paragraph
            Paragraph(new,p._parent).runs[0].text=x
        changes.append('分段')
    expected.extend(parts)
    log.append(f'{i} [{p.style.name}] 底纹{len(shades)} 中文空格{len(space.findall(before))} 换行{len(br)} '+(' '.join(changes) or ('未改' if simple else '复杂结构跳过'))+' | '+before.replace(' ','·').replace('\n','↵'))
o.out.mkdir(parents=True)
if o.clean or o.split:
    dst=o.out/'fixed.docx'
    d.save(dst)
    assert [p.text for p in Document(dst).paragraphs]==expected
assert sha()==h
(o.out/'audit.txt').write_text('\n'.join(log),encoding='utf8')
print(o.out,len(expected),h)
