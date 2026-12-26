from fontTools import subset
from fontTools.ttLib import TTFont
from pathlib import Path
from os import environ
import re
src=Path(environ['R'])/'assets/fonts/dialogue-preview'
text="".join(f.read_text() for f in Path("docs/zh").glob('*.html'))
for original,new in [('Nunito','nunito'), ('ResourceHanRoundedCN-Heavy','rounded-hans')]:
 font=TTFont(src/(original+'.ttf'))
 if 'fvar' in font: print([(ax.axisTag,ax.minValue,ax.maxValue) for ax in font['fvar'].axes])
 opts=subset.Options()
 opts.name_IDs=['*']
 opts.name_languages=['*']
 s=subset.Subsetter(options=opts)
 if new=='nunito':
  s.populate(unicodes=[*range(0x20,0x300),*range(0x2000,0x2100),0x2192,0x2190])
 else:
  s.populate(text=''.join(c for c in text if ord(c)>0x2e00))
 s.subset(font)
 for entry in font['name'].names:
  if entry.nameID in [1,3,4,6,16,17]:
   name='OMCWebsite'+('Latin' if new=='nunito' else 'Han')
   if entry.nameID in (1,3,4,6,16): entry.string=name.encode(entry.getEncoding())
 font.flavor='woff2'
 font.save('docs/assets/'+new+'.woff2')
