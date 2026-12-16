"""Index only ATS public sample links supplied by its own catalog. Never mirror publisher video files."""
import json,re,html,sys
from pathlib import Path
R,P,S=map(Path,sys.argv[1:])
items=re.findall('<li><a href="(https://player.vimeo.com/[^"]+)"[^>]*>(.*?)</a>',(R/'sample').read_text(),re.S)
verified=json.loads((R/'verified.json').read_text())
plan="""01A|0 25 38|How does a support assignment differ from authorization to enter a hazard area?
01B|99 100|Which officer has command and how would the crew learn of a transfer?
02A|55 10|Identify one tool function and one defect that should stop its use.
02B|55 49|What could change after a door opens? Compare the decision with SOP 133.
03A|47|Which component supports the fly section and what would prevent use?
03B|48|Where could a crew lose control during movement or placement?
04A|51 67|Follow the water path. Which fitting changes size and which one divides flow?
04B|52 53|Where would you position support to keep a turn from restricting flow?
05A|58|Where will water go once the cover starts collecting it?
05B|59 11|What must remain protected during inspection for concealed heat?
06A|54|How would you recognize whether water reached the intended surface?
06B|66|What information is needed to check product and fuel compatibility?
07A|49 40|Identify the potential inlet, exhaust and crews between them.
07B|50 63|What changes in structure or fire conditions would require reassessment?
08A|37|How would you communicate an incomplete search?
08B|62 33 105|What must be stabilized or isolated before a rescue team changes the load?
09A|70 27|How can a visitor demonstrate that they understood the message?
09B|69|Which observations belong in a survey and which need follow-up?
10A|64|What would confirm that the source can sustain the requested demand?
10B|96 94|How would a delayed tanker change the supply plan?
11A|60|What is the difference between an outlet and a supply connection?
11B|56|What information can an alarm communicate and what still needs confirmation?
12A|40|Which examples show heat transfer between materials?
12B|40 49|How could an opening change conditions for a crew inside?
13A|1 56|What details require confirmation before dispatch?
13B|1 100|Which times and messages would you preserve in an incident report?
14A|68|Which details are direct observations and which are hypotheses?
14B|68 59|How should necessary movement of property be documented?
15A|46 65 104|What conditions must the team report before changing assignments?
15B|65 75 76 111|Which cues require specialized resources or a change in the safety perimeter?
16A|5 8 57 106|What exposure could be missed if you focused only on the work area?
16B|39 114|What location and crew information would help command respond to distress?
17A|5 38|Apply the general safety principles to a wildland scene. How would slope and wind change exposure?
17B|1 39|How would you communicate loss of an escape route to the whole crew?
18A|43|Which interface could remain exposed even when all components are present?
18B|41 42|Identify the air supply, alarms and facepiece. SOP 114 restricts recruits to observation without masking up.
19A|45|What evidence besides appearance establishes whether a rope is fit for use?
19B|45|Which connection would require a second check before loading?
20A|44|What hazard does each label address and what does the label leave unknown?
20B|44 5|Which changes would make you stop the attempt and withdraw?
21A|61|Trace a load from a roof through the supports to the foundation.
21B|61 39|Which signs should be reported as possible structural instability?"""
library={}
for n,title,status in verified:
 url,actual=items[n]
 assert html.unescape(re.sub('<[^>]+>','',actual)).strip().strip('\u200b')==title and status=='200 video/mp4'
 library[n]=[title,html.unescape(url)]
lessons={}
for line in plan.splitlines():
 code,indexes,prompt=line.split('|')
 lessons[code]=[list(map(int,indexes.split())),prompt]
assert len(lessons)==42 and {n for k,_ in lessons.values()for n in k}==set(library)
for d in [P,S]:
 (d/'samples.js').write_text('window.atsSamples='+json.dumps(dict(library=library,lessons=lessons),ensure_ascii=False)+';')
