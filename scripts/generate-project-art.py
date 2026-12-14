from pathlib import Path
from html import escape
out=Path('public/assets/projects');out.mkdir(exist_ok=True)
def rect(x,y,w,h,f,r=0,stroke='none',sw=1):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{stroke}" stroke-width="{sw}"/>'
def text(x,y,t,s=22,f='#fff',weight=400,anchor='start',family='Arial,sans-serif'):return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{s}" fill="{f}" font-weight="{weight}" text-anchor="{anchor}">{escape(t)}</text>'
def line(x,y,x2,y2,c='#fff',w=2):return f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def circle(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def phone(x,y,w,h,bg='#171c18'):return rect(x+9,y+15,w,h,'#00000030',22)+rect(x,y,w,h,'#111',22)+rect(x+8,y+9,w-16,h-18,bg,16)+rect(x+w*.36,y+15,w*.28,8,'#111',4)
def browser(x,y,w,h,bg='#fff'):return rect(x+9,y+12,w,h,'#00000022',8)+rect(x,y,w,h,bg,8)+rect(x,y,w,27,'#25272a',8)+rect(x,y+18,w,9,'#25272a')+''.join(circle(x+14+i*12,y+13,3,c) for i,c in enumerate(['#e47266','#eac374','#8cc988']))
def waveform(x,y,col):return ''.join(rect(x+i*14,y-h/2,8,h,col,4) for i,h in enumerate([23,46,70,100,70,46,23]))
def save(id,bg,ink,label,art,sub):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="600" viewBox="0 0 900 600"><defs><pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="{ink}" opacity=".07"/></pattern></defs>{rect(0,0,900,600,bg)}{rect(0,0,900,600,"url(#grid)")}{text(35,44,label,14,ink,700)}{line(35,61,865,61,ink,1)}{art}{line(35,548,865,548,ink,1)}{text(35,574,sub,14,ink,400)}{text(865,574,"HIMANTA.CV / PROJECT STUDY",12,ink,400,"end")}</svg>'
 (out/(id+'.svg')).write_text(s)
# 01 music: hero phone with waveform and tracklist
p=phone(346,87,208,435)+text(369,140,'XURIFY',15,'#c6ff66',700)+rect(369,158,162,155,'#303d28',10)+waveform(403,235,'#c6ff66')+text(369,345,'Your music',22,'#fff',700)+text(369,369,'Private library',13,'#afbaac')+line(369,398,529,398,'#677365',3)+line(369,398,435,398,'#c6ff66',3)+circle(450,443,24,'#c6ff66')+'<path d="M444 432L460 443L444 454Z" fill="#172016"/>'+text(245,245,'DRIVE',21,'#21331f',700,'end')+line(255,258,330,258,'#21331f')+text(655,340,'LOCAL',21,'#21331f',700)+line(570,353,644,353,'#21331f')
save('01','#c8d7b8','#243424','01 / XURIFY ANDROID',p,'PRIVATE MUSIC PLAYER · KOTLIN / GOOGLE DRIVE')
# desktop
p=browser(115,120,670,368,'#171a1b')+rect(115,147,148,341,'#242b28')+text(134,186,'XURIFY',21,'#c6ff66',700)+''.join(text(138,230+i*36,t,16,'#c0c8c1') for i,t in enumerate(['Library','Albums','Favourites','Downloads']))+text(288,187,'Music library',30,'#fff',700)+''.join(rect(288,214+i*47,465,34,'#242b28',3)+circle(307,231+i*47,9,'#9ab16e')+text(327,236+i*47,t,15,'#e8ede6') for i,t in enumerate(['Recently played','From your Drive','Local tracks','Offline collection']))+rect(263,431,522,57,'#303a2d')+waveform(283,459,'#c6ff66')+circle(568,458,17,'#c6ff66')+'<path d="M564 450L576 458L564 466Z" fill="#222"/>'
save('02','#d2d6d0','#26312e','02 / XURIFY WINDOWS',p,'DESKTOP MUSIC PLAYER · C# / WPF')
# relay
p=phone(196,100,202,410,'#e8eff8')+text(220,147,'RelayX',22,'#1a3655',700)+''.join(rect(217,172+i*64,160,52,'#fff',8)+circle(239,197+i*64,13,'#77a9de')+text(260,193+i*64,t,14,'#233b55',700)+line(260,207+i*64,354,207+i*64,'#bacbdf') for i,t in enumerate(['Accounts','Dashboard','Settings','Connection']))+phone(500,100,202,410,'#21354a')+text(524,151,'TDLib',23,'#fff',700)+''.join(rect(520,182+i*66,163,48,'#304b65',8)+text(535,212+i*66,t,14,'#e0efff') for i,t in enumerate(['Native client','Authorization','Local state','Account vault']))+line(410,305,490,305,'#22476e',3)+circle(450,305,8,'#22476e')
save('03','#c2d5ed','#20364e','03 / RELAYX',p,'TELEGRAM CLIENT · DEVELOPMENT STUDY')
# payment system
p=rect(65,190,215,214,'#f5f0e8',10)+text(88,227,'Payment email',21,'#243126',700)+rect(87,250,170,66,'#deded1',5)+'<path d="M87 250L172 292L257 250" fill="none" stroke="#485e4b" stroke-width="3"/>'+text(88,354,'UTR / amount',16,'#485e4b')+rect(345,190,210,214,'#dfb678',10)+text(450,235,'Cloudflare',22,'#492c16',700,'middle')+text(450,265,'Email Worker',20,'#492c16',400,'middle')+circle(450,322,36,'#fff3de')+text(450,335,'✓',34,'#704820',700,'middle')+rect(620,190,215,214,'#233a31',10)+text(642,236,'Go backend',22,'#fff',700)+text(642,278,'Signed record',16,'#c9d8c9')+text(642,311,'Verification',16,'#c9d8c9')+text(642,344,'Cloudflare KV',16,'#c9d8c9')+line(285,297,335,297,'#5e553d',3)+line(560,297,610,297,'#5e553d',3)
save('04','#e9ddc8','#4b3d2d','04 / FAMPAY AUTOPAY',p,'EMAIL-BASED PAYMENT VERIFICATION · GO / CLOUDFLARE')
# bannerforge terminal
p=browser(96,135,708,340,'#121923')+text(126,202,'$ pip install bannerforge',20,'#c7deec',400,family='monospace')+text(126,240,'>>> banner("HELLO", "World")',19,'#c7deec',400,family='monospace')
# pixel letters
letters={'H':['10001','10001','11111','10001','10001'],'E':['11111','10000','11110','10000','11111'],'L':['10000','10000','10000','10000','11111'],'O':['01110','10001','10001','10001','01110']}
for j,ch in enumerate('HELLO'):
 for row,pat in enumerate(letters[ch]):
  for col,v in enumerate(pat):
   if v=='1':p+=rect(133+j*114+col*18,270+row*18,16,16,['#ffac77','#f0cf79','#c1df9b','#79c6dc','#a7a5ed'][j],1)
p+=text(708,396,'World',19,'#fff',400,'end','monospace')+text(126,444,'$ _',19,'#c7deec',400,family='monospace')
save('05','#d6d3e2','#343046','05 / BANNERFORGE',p,'COLOURFUL TERMINAL BANNERS · PYTHON / PYPI')
# college portal
p=browser(76,112,540,372,'#f4f6fa')+rect(76,139,540,80,'#1e3a66')+text(99,177,'JDSG College',29,'#fff',700)+text(100,200,'Student portal',14,'#d9e3fa')+text(100,258,'Noticeboard',22,'#20334e',700)+''.join(rect(100,277+i*43,488,32,'#e1e8f4',4)+text(114,298+i*43,t,15,'#263e60') for i,t in enumerate(['Academic notices','Student profile','College updates','Resources']))+phone(648,133,173,344,'#edf1f8')+text(666,181,'JDSG',22,'#1e3a66',700)+''.join(rect(664,205+i*54,140,42,'#d6e3f8',6)+text(673,231+i*54,t,12,'#1e3a66') for i,t in enumerate(['Noticeboard','Profile','Updates','Portal']))
save('06','#cbd6e3','#20334e','06 / JDSG COLLEGE',p,'COLLEGE PORTAL · ANDROID / WEB / GO')
# other projects
p=browser(96,117,708,360,'#19241b')+text(133,199,'XURIFY',23,'#c6ff66',700)+text(133,260,'Your music.',53,'#e8f6df',700)+text(133,316,'Your cloud.',53,'#c6ff66',700)+text(133,376,'A private listening space',19,'#d7e4d0')+phone(620,173,138,270,'#263b24')+waveform(644,268,'#c6ff66')+text(638,350,'Library',16,'#fff',700)
save('07','#c8d7b8','#243424','07 / XURIFY WEB',p,'PRODUCT WEBSITE · TYPESCRIPT / VITE')
p=phone(340,86,220,430,'#f8f2e4')+text(364,144,'Daymark',25,'#493d2c',700)+text(364,171,'Daily journal',15,'#806b4d')+''.join(rect(362+(i%2)*88,197+(i//2)*79,80,68,['#e8d7ba','#d6e0c4','#e5c7b7'][i%3],7)+text(370+(i%2)*88,232+(i//2)*79,t,12,'#493d2c') for i,t in enumerate(['Today','Ideas','Meals','Goals','Travel','Tomorrow']))+text(450,466,'LOCAL FIRST',13,'#6b5d45',700,'middle')
save('08','#e6d8ba','#493d2c','08 / DAYMARK',p,'OFFLINE-FIRST JOURNAL · ANDROID / SQLITE')
p=rect(72,173,210,250,'#f5f1e9',8)+text(92,212,'Daily entry',22,'#253746',700)+''.join(line(92,245+i*29,260-i*12,245+i*29,'#9cabb3',3) for i in range(5))+rect(345,173,210,250,'#335469',8)+text(450,222,'Node.js API',23,'#fff',700,'middle')+text(450,272,'Format',18,'#d0e2ec',400,'middle')+text(450,309,'Organize',18,'#d0e2ec',400,'middle')+text(450,346,'Commit',18,'#d0e2ec',400,'middle')+rect(618,173,210,250,'#1c2933',8)+text(638,215,'Repository',22,'#fff',700)+''.join(text(638,260+i*35,t,15,'#d1e3ed',400,family='monospace') for i,t in enumerate(['2026/','  entries/','  ideas.md','  today.md']))+line(290,298,336,298,'#3a5365',3)+line(563,298,610,298,'#3a5365',3)
save('09','#cbdbe3','#243e51','09 / DAYMARK BACKEND',p,'JOURNALING SERVICE · NODE.JS / GITHUB API')
p=browser(97,116,706,380,'#f4f0e9')+text(130,192,'XIMANTA',16,'#35312b',700)+text(130,270,'Developer',52,'#24211d',700)+text(130,323,'Portfolio',52,'#24211d',700)+rect(523,178,241,127,'#193ac5')+text(541,218,'SELECTED',15,'#fff',700)+text(541,253,'WORK',35,'#fff',700)+''.join(rect(130+i*160,370,146,95,c) for i,c in enumerate(['#d5d8e1','#c2d7b9','#d9c1a6','#d9d4d0']))
save('10','#dedbd3','#37352f','10 / XIMANTA PORTFOLIO',p,'DEVELOPER WEBSITE · REACT / TYPESCRIPT')
p=browser(105,115,690,370,'#eef3f8')+text(134,184,'DeepSeek backup',27,'#243c57',700)+rect(134,210,220,230,'#d9e6f1',7)+text(152,239,'Conversations',18,'#243c57',700)+''.join(rect(151,259+i*37,185,25,'#f6faff',4)+line(165,272+i*37,303,272+i*37,'#98adc2',2) for i in range(4))+text(433,239,'Exported files',18,'#243c57',700)+''.join(rect(430,258+i*45,326,33,'#d1dfea',4)+text(443,280+i*45,t,15,'#243c57',400,family='monospace') for i,t in enumerate(['chat_001.txt','chat_002.txt','chat_003.txt','chat_004.txt']))+line(367,319,419,319,'#42678b',3)
save('11','#c9d9ed','#243c57','11 / DEEPSEEK BACKUP',p,'PERSONAL CHAT EXPORT · PYTHON / TEXT FILES')
