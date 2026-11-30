#!/usr/bin/env python3
"""Generate the share preview from the actual styles dataset, not a fixed count."""
import hashlib, json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, features
ROOT = Path(__file__).resolve().parents[1]
def build(root=ROOT):
    raw = (root/'data/styles.json').read_bytes()
    styles = json.loads(raw)
    assert isinstance(styles, list) and styles, 'Styles must be a nonempty list'
    assert len({s['id'] for s in styles}) == len(styles), 'Duplicate style IDs'
    assert features.check('raqm'), 'Pillow needs libraqm for Persian shaping'
    count = len(styles)
    fa = str(count).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
    key = hashlib.sha256(raw).hexdigest()[:12]
    def font(size,bold=False):
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    im = Image.new('RGB',(1200,630),'#1d1d1b')
    by = {s['id']:s for s in styles}
    picks = ['safavid-tabriz-miniature','thuluth','shahnameh-epic-tazhib-frame','risograph','bauhaus','diwani-calligraphy']
    selected = [by[i] for i in picks if i in by and (root/by[i].get('image','-')).is_file()]
    selected += [s for s in styles if s not in selected and (root/s.get('image','-')).is_file()]
    for k,s in enumerate(selected[:6]):
        tile = ImageOps.fit(Image.open(root/s['image']).convert('RGB'),(178,190))
        im.paste(tile,(810+(k%2)*186,22+(k//2)*198))
    d = ImageDraw.Draw(im)
    d.rectangle((48,50,60,580),fill='#dcc181')
    d.text((748,82),'واژه‌نامهٔ طراحی',font=font(55,True),fill='#faf6eb',anchor='rt',direction='rtl',language='fa')
    d.text((748,165),'با هوش مصنوعی',font=font(43),fill='#faf6eb',anchor='rt',direction='rtl',language='fa')
    d.text((748,255),'Glossary of Design',font=font(36),fill='#bdb9ad',anchor='rt')
    d.text((748,325),fa,font=font(105,True),fill='#dcc181',anchor='rt',direction='rtl')
    d.text((748,463),'سبک تصویری و ویدئویی',font=font(31),fill='#faf6eb',anchor='rt',direction='rtl',language='fa')
    d.text((105,558),'alirezach.github.io/glossary-of-design',font=font(22),fill='#bdb9ad')
    out=root/'images/og-card.jpg'
    out.parent.mkdir(parents=True,exist_ok=True)
    im.save(out,quality=92,optimize=True)
    filename=f'og-card-{key}.jpg'
    (out.parent/filename).write_bytes(out.read_bytes())
    pattern=r'https://alirezach\.github\.io/glossary-of-design/images/og-card(?:-[0-9a-f]{12})?\.jpg(?:\?v=[^\s\x22\x27<>]+)?'
    url='https://alirezach.github.io/glossary-of-design/images/'+filename
    for p in root.rglob('*.html'):
        if '.git' in p.parts: continue
        text=p.read_text(encoding='utf-8')
        updated=re.sub(pattern,lambda _:url,text)
        if updated!=text: p.write_text(updated,encoding='utf-8')
    manifest={'count':count,'count_fa':fa,'image':filename,'data_sha256':hashlib.sha256(raw).hexdigest()}
    (out.parent/'og-card.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False))
    return manifest
if __name__=='__main__': build()
