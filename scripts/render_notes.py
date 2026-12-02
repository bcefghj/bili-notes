#!/usr/bin/env python3
"""Render an editorial notes.json into the established per-episode LaTeX layout."""
import json
from pathlib import Path
import argparse
from build import tex_text as esc

def clock(s):
 h,r=divmod(int(s),3600); m,s=divmod(r,60)
 return f'{h}:{m:02}:{s:02}' if h else f'{m:02}:{s:02}'
def watch(s):return rf'\watch{{{s}}}{{{clock(s)}}}'
def box(b):
 title=esc(b['title'])
 if 'seconds' in b:title += r'\hfill '+watch(b['seconds'])
 return r'\begin{casebox}{'+b.get('color','jade')+'}{'+title+'}\n'+esc(b['text'])+'\n'+r'\end{casebox}'
def blocks(items):
 out=[]
 for b in items:
  k=b['type']
  if k=='topic':out.append(rf'\topic{{{b["seconds"]}}}{{{clock(b["seconds"])}}}{{{esc(b["title"])}}}'+'\n'+esc(b['text']))
  elif k=='para':out.append(esc(b['text']))
  elif k=='timedpara':out.append(watch(b['seconds'])+r'\enspace '+esc(b['text']))
  elif k=='box':out.append(box(b))
  elif k=='compare':out.append(r'\duo{'+box(b['items'][0])+'}{'+box(b['items'][1])+'}')
  elif k=='steps':
   if len(b['items'])!=3:raise ValueError('A steps diagram needs exactly three stages')
   out.append(r'\par\noindent\begin{minipage}{\linewidth}')
   if b.get('title'):out.append(r'{\sffamily\bfseries\color{jade}'+esc(b['title'])+r'\par}')
   cells=[]
   for i,item in enumerate(b['items']):
    cells.append(box(dict(title=f'{i+1:02}  '+item['title'],text=item['text'],color='gold' if i==1 else 'jade')))
   out.append(r'\trio{'+r'}{'.join(cells)+'}')
   out.append(r'\end{minipage}\par')
  elif k=='photo':out.append(rf'\def\frametime{{{clock(b["seconds"])}}}'+'\n'+rf'\framephoto{{155mm}}{{{b["file"]}}}{{{esc(b["caption"])}}}{{{b["seconds"]}}}')
  elif k=='reference':
   if any(ch in b['url'] for ch in '\\{}%#'):
    raise ValueError('Reference URL needs explicit LaTeX encoding')
   out.append(r'\smallnote{\href{'+b['url']+r'}{'+esc(b.get('label','原论文'))+'}}')
  elif k=='figure':
   time_link=(r'\enspace'+watch(b['seconds'])) if 'seconds' in b else ''
   out.append(r'\par\noindent\begin{minipage}{\linewidth}'+'\n'+rf'\includegraphics[width=155mm]{{{b["file"]}}}\par'+'\n'+r'\smallnote{'+esc(b['caption'])+r'\enspace\href{'+b['source_url']+r'}{图源}'+time_link+'}'+'\n'+r'\end{minipage}\par')
  else:raise ValueError(k)
 return '\n\n'.join(out)+'\n'
def table(chapters,short=False,columns=1,row_stretch=None):
 # Long interviews need a longer index; keep the large original screenshot.
 if (len(chapters)>15 and (not short or columns==2)) or (not short and columns==2):
  size=r'\small' if short else r'\footnotesize'
  out=['{'+size+r'\renewcommand{\arraystretch}{'+str(row_stretch if row_stretch is not None else 1.12)+r'}\noindent',r'\begin{tabularx}{\linewidth}{@{}p{14mm}X@{\hspace{4mm}}p{14mm}X@{}}',r'\toprule']
  for start in range(0,len(chapters),2):
   cells=[]
   for index in (start,start+1):
    if index<len(chapters):
     c=chapters[index];title=esc(f'{index+1:02}  '+c['index'])
     number=c.get('chapter_number',index+1)
     label=(rf'\sffamily\bfseries {title}' if short else rf'\hyperlink{{c{number:02}}}{{\sffamily\bfseries {title}}}')
     cells.extend([watch(c['seconds']),label])
    else:cells.extend(['',''])
   out.append('&'.join(cells)+r'\\')
  out.extend([r'\bottomrule',r'\end{tabularx}\par}'])
  return '\n'.join(out)+'\n'
 opening=(r'{\small\renewcommand{\arraystretch}{1.10}\noindent' if len(chapters)>10 else r'{\renewcommand{\arraystretch}{1.25}\noindent')
 out=[opening,r'\begin{tabularx}{\linewidth}{@{}p{19mm}X@{}}',r'\toprule']
 for i,c in enumerate(chapters):
  title=esc(f'{i+1:02}  '+c['index'])
  number=c.get('chapter_number',i+1)
  out.append((rf'\shortrow{{{c["seconds"]}}}{{{clock(c["seconds"])}}}{{{title}}}' if short else rf'\indexrow{{{c["seconds"]}}}{{{clock(c["seconds"])}}}{{c{number:02}}}{{{title}}}'))
 out.extend([r'\bottomrule',r'\end{tabularx}\par}'])
 return '\n'.join(out)+'\n'
def head(title,edition,avoid_single_lines=False,genre='访谈'):
 penalty=(r'\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000'+'\n') if avoid_single_lines else ''
 return '\\input{访谈样式}\n'+rf'\newcommand{{\edition}}{{{edition}}}'+'\n'+rf'\hypersetup{{pdftitle={{{esc(title)}{esc(genre)} · {edition}}}}}'+'\n'+penalty+'\\begin{document}\n\\color{ink}\n'
def validate_text_times(chapters,duration):
 # Moving a paragraph must not silently leave its old timestamp in another chapter.
 previous=-1
 for i,c in enumerate(chapters):
  start=c['seconds'];end=chapters[i+1]['seconds'] if i+1<len(chapters) else duration
  if not previous<start<end<=duration:raise ValueError(f'Invalid chapter interval: {start}–{end}')
  for block in c['blocks']:
   items=block['items'] if block['type']=='compare' else [block]
   for item in items:
    if item.get('type') in ('photo','figure'):continue
    if 'seconds' in item and not start<=item['seconds']<end:
     raise ValueError(f'Chapter {i+1}: text time {item["seconds"]} is outside {start}–{end}')
  previous=start
def main():
 p=argparse.ArgumentParser();p.add_argument('episode',type=Path);a=p.parse_args();ep=a.episode
 n=json.loads((ep/'notes.json').read_text());meta=json.loads((ep/'raw/metadata.json').read_text());chap=n['chapters'];name=n['name'];dur=meta['duration'];doc=[]
 if not name or '/' in name or chr(92) in name:raise ValueError('Expected a file-safe episode name')
 (ep/'source').mkdir(exist_ok=True)
 validate_text_times(chap,dur)
 flow=n.get('flow',False)
 title=f'{name}｜图文伴读';out=head(name,'图文伴读',n.get('avoid_single_lines',False),n.get('document_genre','访谈'));
 if flow:out=out.replace('\\begin{document}',r'\usepackage{needspace}'+'\n'+r'\setlength{\parskip}{'+str(n.get('paragraph_skip_pt',5))+r'pt}'+'\n'+r'\begin{document}')
 overview=n.get('overview_index',chap)
 for item in overview:
  number=item.get('chapter_number')
  if number is not None and (not 1<=number<=len(chap) or chap[number-1]['seconds']!=item['seconds']):raise ValueError('Overview index must target an existing chapter at its start time')
 out+=r'\markpage{home}{全片索引}'+'\n'+rf'\hero{{原片 {clock(dur)} \hfill 图文伴读}}{{{esc(name)}}}{{{esc(n["subtitle"])}}}'+'\n';out+=blocks([n['cover']]);out+=esc(n['intro'])+'\n\n'+table(overview,columns=n.get('full_index_columns',1),row_stretch=n.get('full_index_row_stretch'))
 out+=r'\smallnote{'+esc(n.get('time_note','章序按原片话题与发布者时间轴整理。'))+'}\n'
 photos=[1]
 for i,c in enumerate(chap):
  end=chap[i+1]['seconds'] if i+1<len(chap) else dur
  gap=(r'\vspace{'+str(n['chapter_gap_pt'])+r'pt}' if 'chapter_gap_pt' in n else r'\bigskip')
  boundary=('\n\\newpage\n' if i==0 or not flow else '\n\\par'+gap+'\\Needspace{'+str(c.get('keep_mm',n.get('chapter_keep_mm',45)))+'mm}\n')
  header=rf'\markpage{{c{i+1:02}}}{{{i+1:02} {esc(c["index"])}}}'+'\n'+rf'\pagehead{{{i+1:02} \enspace {esc(c["index"].split(" · ")[0])} \hfill {clock(c["seconds"])}–{clock(end)}}}{{{esc(c["title"])}}}'+'\n'
  # For dense flow layouts, size the heading and its first paragraph together.
  # A fixed Needspace estimate cannot account for two-line CJK headings.
  if flow and n.get('keep_heading_with_first_paragraph') and c['blocks'][0]['type'] in ('timedpara','para'):
   boundary=('\n\\newpage\n' if i==0 else '\n\\par'+gap+'\n')
   out+=boundary+r'\noindent\begin{minipage}{\linewidth}'+'\n'+header+blocks(c['blocks'][:1])+r'\end{minipage}\par'+'\n'+blocks(c['blocks'][1:])
  else:
   out+=boundary+header+blocks(c['blocks'])
  if any(b['type']=='photo' for b in c['blocks']):photos.append(i+2)
  if i+1<len(chap) and not flow:out+=rf'\nextroute{{{end}}}{{{clock(end)}}}{{c{i+2:02}}}'+'\n'
  elif i+1==len(chap):out+=r'\sourcebar'+'\n'
 out+=r'\end{document}'+'\n'
 if flow:
  out=out.replace(r'\def\frametime',r'\Needspace{'+str(n.get('photo_keep_mm',98))+r'mm}\def\frametime')
  out=out.replace(r'\topic',r'\Needspace{25mm}\topic')
 (ep/'source'/f'{title}.tex').write_text(out)
 doc.append(dict(source=f'source/{title}.tex',expected_pages=len(chap)+1,photo_pages=photos,index_page=1,check_chapter_destinations=True))
 if n.get('allow_full_page_figures'):doc[-1]['allow_full_page_figures']=True
 s=n['short'];title=f'{name}｜三页速览';out=head(name,'三页速览',n.get('avoid_single_lines',False),n.get('document_genre','访谈'))+r'\markpage{home}{看前与选段}'+'\n'+rf'\hero{{原片 {clock(dur)} \hfill 三页速览}}{{{esc(name)}}}{{{esc(n["subtitle"])}}}'+'\n'+blocks([n['cover']])+esc(s['intro'])+'\n\n'+blocks(s['picks'])+(r'\par'+'\n' if n.get('short_routes_on_own_line') else '')+r'\smallnote{\hyperlink{recap}{案例回顾}\hfill\hyperlink{chapters}{全片时间表}}'+'\n\\newpage\n'+r'\markpage{recap}{案例回顾}'+'\n'+rf'\pagehead{{案例回顾}}{{{esc(s["recap_title"])}}}'+'\n'+blocks(s['recap'])+'\n\\newpage\n'+r'\markpage{chapters}{回顾与全片时间表}'+'\n'+rf'\pagehead{{复习与选段}}{{{esc(s["closing_title"])}}}'+'\n'+blocks(s['closing'])+(r'\par\smallskip' if s['closing'] and s['closing'][-1]['type'] in ('topic','para') else '')+r'{\sffamily\bfseries\color{jade}全片时间表}\par'+'\n'+table(overview,True,n.get('short_index_columns',1),n.get('short_index_row_stretch'))+r'\sourcebar'+'\n'+r'\end{document}'+'\n';(ep/'source'/f'{title}.tex').write_text(out)
 doc.append(dict(source=f'source/{title}.tex',expected_pages=3,photo_pages=[1],index_page=3,check_chapter_destinations=False))
 config=dict(title=name,video_title=meta['title'],publication_date=meta['publication_date'],publication_timezone=meta.get('publication_timezone','Asia/Shanghai'),series=n.get('series',meta.get('series','访谈')),bvid=meta['bvid'],duration_seconds=dur,minimum_screenshot_width_mm=150,transcript=n.get('transcript',f'deliverables/{name}｜全片字幕.md'),sources={'video':f'https://www.bilibili.com/video/{meta["bvid"]}/'},chapters=[dict(seconds=c['seconds'],anchor=f'c{i+1:02}',title=c['index'],page=i+2) for i,c in enumerate(chap)],documents=doc,source_links=n.get('source_links',[dict(label='Bilibili 原片与发布者时间轴',url=f'https://www.bilibili.com/video/{meta["bvid"]}/')]),asr={'model':None,'source':'unspecified','manually_proofread':False})
 if n.get('release_name'):config['title']=n['release_name']
 origin_file=ep/'raw/transcript-origin.json'
 if 'overview_index' in n:config['overview_index']=[dict(seconds=x['seconds'],anchor=f'c{x["chapter_number"]:02}') for x in overview]
 if origin_file.exists():
  origin=json.loads(origin_file.read_text());config['asr']={'model':origin.get('model'),'source':origin['kind'],'manually_proofread':False}
 for item, chapter in zip(config['chapters'], chap):
  first=chapter['blocks'][0]
  if first['type']=='compare':first=first['items'][0]
  if 'seconds' in first:item['first_content_seconds']=first['seconds']
 (ep/'episode.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
 print(f"Rendered LaTeX for {len(chap)} chapters in {ep / 'source'}")
if __name__=='__main__':main()
