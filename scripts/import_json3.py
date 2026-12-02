#!/usr/bin/env python3
"""Normalize timed publisher JSON3 subtitles, preserving their wording."""
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('input',type=Path);p.add_argument('output',type=Path)
p.add_argument('--duration',type=float,required=True)
a=p.parse_args()
if a.input.resolve()==a.output.resolve():raise ValueError('Preserve the original subtitles')
data=json.loads(a.input.read_text());segments=[];adjustments=[]
for event in data.get('events',[]):
 text=''.join(part.get('utf8','') for part in event.get('segs',[])).strip()
 if not text:continue
 start=event['tStartMs']/1000;end=start+event.get('dDurationMs',0)/1000
 if not (0<=start<=end):raise ValueError(f'Invalid event: {event}')
 if end>a.duration:
  if end-a.duration>1:raise ValueError(f'Subtitle exceeds source duration: {end}')
  adjustments.append({'start':start,'old_end':end,'new_end':a.duration});end=a.duration
 if segments and start<segments[-1]['start']:raise ValueError('Nonmonotonic subtitles')
 segments.append({'id':len(segments),'start':start,'end':end,'text':text})
if not segments:raise ValueError('No subtitle events')
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps({'origin':'publisher_subtitles','language':'zh','segments':segments,'export_adjustments':adjustments},ensure_ascii=False,indent=2)+'\n')
print(f'{len(segments)} events; last end {segments[-1]["end"]}; {len(adjustments)} boundary adjustments')
