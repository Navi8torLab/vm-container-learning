"""Regenerate the three 4K Linux container internals diagrams. Requires Pillow and a sans-serif font."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math

OUT=Path(__file__).resolve().parents[1]/"diagrams"
OUT.mkdir(exist_ok=True)
S=2
W,H=1920,1080
BG='#F2F6FA'; WHITE='#FFFFFF'; INK='#122D46'; MUTED='#4D6379'; LINE='#CAD8E4'
BLUE='#1763B2'; BL='#EAF3FF'; TEAL='#087D72'; TL='#E4F6F1'
VIOLET='#6454A4'; PL='#F1EDFC'; GOLD='#A56716'; GL='#FFF4DE'; DARK='#142D43'
FONT_DIR=Path('/usr/share/fonts/truetype/artifacts/inter')
@lru_cache(None)
def font(n,b=False):
    for p in [FONT_DIR/('Inter_700Bold.ttf' if b else 'Inter_400Regular.ttf'),Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')]:
        if p.exists(): return ImageFont.truetype(str(p),round(n*S))
    return ImageFont.truetype('DejaVuSans.ttf',round(n*S))
def xy(x,y):return (round(x*S),round(y*S))
def rect(x,y,w,h,fill=WHITE,stroke=None,r=16,sw=1.5):
    d.rounded_rectangle((*xy(x,y),*xy(x+w,y+h)),radius=round(r*S),fill=fill,outline=stroke,width=max(1,round(sw*S)))
def text(x,y,s,n=25,c=INK,b=False,a='mm'):
    d.text(xy(x,y),s,font=font(n,b),fill=c,anchor=a)
def line(points,c=LINE,w=2):
    d.line([xy(*p) for p in points],fill=c,width=round(w*S),joint='curve')
def ellipse(x,y,w,h,fill=None,outline=None,sw=2):
    d.ellipse((*xy(x,y),*xy(x+w,y+h)),fill=fill,outline=outline,width=round(sw*S))
def poly(points,fill):
    d.polygon([xy(*p) for p in points],fill=fill)
def arrow(points,c=BLUE,w=4,head=13, dashed=False):
    if dashed:
        for (x1,y1),(x2,y2) in zip(points,points[1:]):
            l=math.hypot(x2-x1,y2-y1); ux=(x2-x1)/l;uy=(y2-y1)/l
            for j in range(0,int(l),18):
                line([(x1+j*ux,y1+j*uy),(x1+min(l,j+10)*ux,y1+min(l,j+10)*uy)],c,w)
    else: line(points,c,w)
    x1,y1=points[-2];x,y=points[-1];l=math.hypot(x-x1,y-y1);ux=(x-x1)/l;uy=(y-y1)/l
    poly([(x,y),(x-head*ux+head*.55*uy,y-head*uy-head*.55*ux),(x-head*ux-head*.55*uy,y-head*uy+head*.55*ux)],c)
def icon(kind,x,y,s=56,c=BLUE):
    # simple diagram-native glyphs, using 64×64 view coordinates.
    def p(a,b):return(x+a*s/64,y+b*s/64)
    def L(vals,w=2.8):line([p(*v) for v in vals],c,w*s/64)
    def R(a,b,ww,hh,rr=4):rect(*p(a,b),ww*s/64,hh*s/64,None,c,rr*s/64,2.6*s/64)
    def E(a,b,ww,hh):ellipse(*p(a,b),ww*s/64,hh*s/64,None,c,2.6*s/64)
    if kind=='server':
        for j in [6,24,42]:
            R(7,j,50,15,3);E(12,j+5,5,5);L([(25,j+8),(50,j+8)])
    elif kind=='browser':
        R(5,10,54,37);L([(5,20),(59,20)]);L([(32,47),(32,55),(20,55),(44,55)])
    elif kind=='chip':
        R(13,13,38,38);R(23,23,18,18)
        for j in [20,32,44]:
            L([(j,5),(j,13)]);L([(j,51),(j,59)]);L([(5,j),(13,j)]);L([(51,j),(59,j)])
    elif kind=='cube':
        L([(32,5),(57,19),(57,45),(32,59),(7,45),(7,19),(32,5),(32,32),(57,19)])
        L([(7,19),(32,32),(32,59)])
    elif kind=='file':
        L([(16,5),(39,5),(51,17),(51,59),(16,59),(16,5),(39,5),(39,17),(51,17)])
        for j in [29,38,47]:L([(23,j),(44,j)])
    elif kind=='layers':
        for j in [7,19,31]:
            L([(32,j),(59,j+13),(32,j+26),(5,j+13),(32,j)])
    elif kind=='registry':
        E(10,6,44,15);L([(10,14),(10,49)]);L([(54,14),(54,49)])
        for j in [24,39]:E(10,j,44,15)
    elif kind=='terminal':
        R(5,10,54,44);L([(5,20),(59,20)]);L([(15,30),(23,37),(15,44)]);L([(30,44),(48,44)])
    elif kind=='switch':
        R(4,15,56,34);L([(12,22),(52,22)])
        for j in [11,22,33,44]:R(j,30,8,10,1)
    elif kind=='network':
        E(25,5,14,14);E(4,44,14,14);E(46,44,14,14)
        L([(32,19),(32,31),(11,31),(11,44)]);L([(32,31),(53,31),(53,44)])
    elif kind=='shield':
        L([(32,5),(54,14),(51,40),(32,58),(13,40),(10,14),(32,5)])
        L([(20,32),(29,41),(45,23)])
    elif kind=='disk':
        E(9,6,46,15);L([(9,13),(9,50)]);L([(55,13),(55,50)]);E(9,43,46,15);L([(9,32),(20,38),(44,38),(55,32)])
    elif kind=='app':
        R(7,7,50,50)
        for a,b in [(15,15),(35,15),(15,35),(35,35)]:R(a,b,13,13,2)
    elif kind=='vm':
        R(5,8,54,42);L([(32,50),(32,57),(19,57),(45,57)])
        R(14,16,36,26,2);L([(14,24),(50,24)])
    elif kind=='gear':
        E(14,14,36,36);E(26,26,12,12)
        for a in range(0,360,45):
            u=math.cos(math.radians(a));v=math.sin(math.radians(a));L([(32+18*u,32+18*v),(32+28*u,32+28*v)],4)
    elif kind=='link':
        L([(5,23),(19,23),(28,32),(19,41),(5,41),(5,23)]);L([(59,23),(45,23),(36,32),(45,41),(59,41),(59,23)]);L([(28,32),(36,32)])

def pill(x,y,w,label,fill,c):
    rect(x,y,w,35,fill,None,17)
    text(x+w/2,y+18,label,17,c,True)
def panel(x,y,w,h,c=BLUE,fill=WHITE):
    rect(x+4,y+6,w,h,'#E3EAF0',None,22)
    rect(x,y,w,h,fill,LINE,22)
    rect(x+18,y+11,76,5,c,None,3)
def node(x,y,w,h,title,sub='',kind=None,c=BLUE,fill=WHITE,stroke=LINE):
    rect(x,y,w,h,fill,stroke,15,1.7)
    if kind:
        icon(kind,x+20,y+(h-52)/2,52,c)
        text(x+86,y+h/2-(13 if sub else 0),title,25,INK,True,'lm')
        if sub:text(x+86,y+h/2+18,sub,19,MUTED,False,'lm')
    else:
        text(x+w/2,y+h/2-(13 if sub else 0),title,25,INK,True)
        if sub:text(x+w/2,y+h/2+18,sub,19,MUTED)
def caption(x,y,title,detail,c=BLUE):
    ellipse(x,y+4,10,10,c)
    text(x+20,y,title,21,c,True,'lt')
    text(x+20,y+32,detail,19,MUTED,False,'lt')
def begin(num,title,subtitle,topic):
    global im,d
    im=Image.new('RGB',(W*S,H*S),BG);d=ImageDraw.Draw(im)
    # Sparse architectural grid inside the drawing field.
    for x in range(64,W-60,32):
        for y in range(240,945,32):ellipse(x,y,1.5,1.5,'#DCE6EF')
    rect(0,0,W,12,BLUE,None,0)
    text(64,46,'NAVI8TORLAB',26,BLUE,True,'lm')
    text(260,46,'INFRASTRUCTURE / LEARNING SERIES',17,MUTED,True,'lm')
    pill(1560,29,296,topic,WHITE,BLUE)
    text(64,106,title,54,INK,True,'lm')
    text(66,168,subtitle,27,MUTED,False,'lm')
    line([(64,211),(1856,211)],LINE,2)
    line([(64,1015),(1856,1015)],LINE,2)
    text(64,1045,'LEARN  /  EXPERIMENT  /  AUTOMATE',18,MUTED,True,'lm')
    text(1856,1045,f'{num:02}   •   LINUX CONTAINER INTERNALS',18,MUTED,True,'rm')
def save(name):im.save(OUT/name,optimize=True,dpi=(300,300))

# 1 — One kernel, different process resource views.
begin(8,'Linux namespaces: one kernel, isolated views','The same host kernel maintains separate namespace objects for container processes.','LINUX NAMESPACES')
panel(64,245,1792,713,BLUE)
text(94,275,'LINUX HOST  •  ONE KERNEL',20,BLUE,True,'lt')
pill(90,322,1744//4,'USER SPACE',BL,BLUE)
for x,color,fill,title,process,pid,ip,host in [
    (108,BLUE,BL,'Container A','NGINX','PID 1  /  host PID 2417','172.20.0.2','web'),
    (988,TEAL,TL,'Container B','Python API','PID 1  /  host PID 2568','172.20.0.3','api')]:
    rect(x,370,824,137,fill,color,18,2)
    icon('cube',x+22,397,56,color)
    text(x+95,403,title,29,INK,True,'lm')
    text(x+95,441,process+'   •   '+pid,22,MUTED,False,'lm')
    text(x+95,477,'Image root filesystem + application files',20,MUTED,False,'lm')
    arrow([(x+412,507),(x+412,565)],color,4)
    text(x+437,535,'system calls',18,color,True,'lm')
rect(88,562,1744,352,PL,VIOLET,18,2)
text(113,586,'KERNEL SPACE   /   SHARED LINUX KERNEL',21,VIOLET,True,'lt')
for x,color,fill,data in [
    (108,BLUE,BL,[('PID','PID 1, worker PIDs'),('NET','eth0 · 172.20.0.2'),('MNT','NGINX root filesystem'),('UTS','hostname: web')]),
    (988,TEAL,TL,[('PID','PID 1, worker PIDs'),('NET','eth0 · 172.20.0.3'),('MNT','Python root filesystem'),('UTS','hostname: api')])]:
    rect(x,630,824,170,WHITE,color,13,1.7)
    text(x+20,651,'Namespace references for container processes',20,color,True,'lt')
    for i,(ns,value) in enumerate(data):
        bx=x+18+(i%2)*400;by=686+(i//2)*50
        rect(bx,by,58,34,fill,None,8);text(bx+29,by+17,ns,16,color,True)
        text(bx+68,by+17,value,18,INK,False,'lm')
node(108,823,1704,72,'Shared kernel services','Scheduler   •   memory manager   •   TCP/IP networking   •   VFS   •   device drivers','chip',VIOLET,WHITE,VIOLET)
text(960,935,'Host sees both processes; each container sees only its configured namespace view.',22,MUTED)
save('08-linux-namespace-isolation.png')

# 2 — cgroup hierarchy and independent resource enforcement.
begin(9,'Control groups (cgroups): resource governance','A hierarchy of cgroups lets the shared kernel account for and constrain groups of processes.','CGROUP V2')
panel(64,245,1792,713,TEAL)
text(94,274,'LINUX HOST  •  EXAMPLE CGROUP V2 HIERARCHY',20,TEAL,True,'lt')
node(654,321,612,79,'Root cgroup / system hierarchy','Parent policies apply to descendants','server',VIOLET,PL,VIOLET)
line([(960,400),(960,430),(502,430)],VIOLET,3)
arrow([(502,430),(502,462)],VIOLET,3)
line([(960,430),(1418,430)],VIOLET,3)
arrow([(1418,430),(1418,462)],VIOLET,3)
for x,color,fill,title,cpus,mem,pids in [(108,BLUE,BL,'Container A · web','50000 100000','268435456','64'),(1024,TEAL,TL,'Container B · api','100000 100000','536870912','128')]:
    rect(x,462,788,255,fill,color,18,2)
    icon('cube',x+22,482,55,color)
    text(x+91,501,title,28,INK,True,'lm')
    text(x+91,535,'Processes assigned to this cgroup',20,MUTED,False,'lm')
    for i,(name,value,meaning) in enumerate([('cpu.max',cpus,'CPU quota / period (µs)'),('memory.max',mem,'Hard memory limit (bytes)'),('pids.max',pids,'Max tasks')]):
        y=565+i*44
        rect(x+18,y,752,37,WHITE,None,6)
        text(x+30,y+18,name,19,color,True,'lm')
        text(x+217,y+18,value,19,INK,True,'lm')
        text(x+446,y+18,meaning,18,MUTED,False,'lm')
    arrow([(x+394,717),(x+394,762)],color,4)
rect(108,762,1704,133,PL,VIOLET,18,2)
text(132,784,'SHARED LINUX KERNEL ENFORCES POLICIES',20,VIOLET,True,'lt')
for x,t,sub,k in [(132,'CPU scheduler','Throttles at quota','chip'),(692,'Memory controller','Reclaim / cgroup OOM','layers'),(1252,'PID controller','Rejects new tasks at limit','shield')]:
    node(x,813,536,72,t,sub,None,VIOLET,WHITE)
text(960,931,'Limits are ceilings, not dedicated hardware allocations or guaranteed resource reservations.',22,MUTED)
save('09-linux-cgroups-resource-control.png')

# 3 — same host, same bridge, TCP request flows through the kernel.
begin(10,'How two containers communicate through Linux','Same host and user-defined bridge network. All networking devices and TCP/IP stacks live in one kernel.','PACKET WALK')
panel(64,238,1792,744,BLUE)
text(91,266,'USER SPACE  /  APPLICATION PROCESSES',19,BLUE,True,'lt')
node(109,309,625,96,'Container A · client','HTTP GET http://api:8080/','terminal',BLUE,BL,BLUE)
node(1186,309,625,96,'Container B · API server','Listens on 0.0.0.0:8080','app',TEAL,TL,TEAL)
text(960,352,'Same Linux host',23,MUTED,True)
rect(88,458,1744,471,PL,VIOLET,18,2)
text(960,483,'KERNEL SPACE  /  SHARED LINUX KERNEL',21,VIOLET,True)
for x,color,fill,title,ip in [(109,BLUE,BL,'Network namespace A','172.20.0.2/16'),(1186,TEAL,TL,'Network namespace B','172.20.0.3/16')]:
    rect(x,525,625,188,fill,color,15,2)
    text(x+20,546,title,23,color,True,'lt')
    node(x+20,579,585,59,'TCP/IP stack · socket',c=color,fill=WHITE,stroke=LINE)
    node(x+20,650,585,45,'eth0  ·  '+ip,c=color,fill=WHITE,stroke=LINE)
    if x==109:arrow([(x+312,638),(x+312,650)],color,3,8)
    else:arrow([(x+312,650),(x+312,638)],color,3,8)
arrow([(421,405),(421,579)],BLUE,4)
text(443,436,'1  socket / connect / send',18,BLUE,True,'lm')
arrow([(1498,579),(1498,405)],TEAL,4)
text(1474,436,'6  recv() delivers data',18,TEAL,True,'rm')
# host namespace area
rect(109,762,1702,140,WHITE,VIOLET,14,1.8)
text(129,778,'HOST NETWORK NAMESPACE',18,VIOLET,True,'lt')
node(130,821,450,61,'veth-A (host end)',c=BLUE,fill=BL,stroke=BLUE)
node(740,811,440,83,'Linux bridge (br-…)','Learns / forwards Ethernet frames','switch',VIOLET,PL,VIOLET)
node(1340,821,450,61,'veth-B (host end)',c=TEAL,fill=TL,stroke=TEAL)
# endpoints and bridge path.
arrow([(421,695),(421,821)],BLUE,4)
text(443,738,'2  veth pair A',19,BLUE,True,'lm')
arrow([(580,851),(740,851)],BLUE,4)
text(659,828,'3',18,BLUE,True)
arrow([(1180,851),(1340,851)],TEAL,4)
text(1260,828,'4',18,TEAL,True)
arrow([(1498,821),(1498,695)],TEAL,4)
text(1475,738,'5  veth pair B',19,TEAL,True,'rm')
# center notes, clear of path
rect(770,525,380,188,WHITE,LINE,13)
text(960,552,'Destination lookup',23,INK,True)
text(960,593,'Docker DNS: api → 172.20.0.3',18,MUTED)
text(960,626,'ARP resolves destination MAC.',18,MUTED)
text(960,666,'TCP handshake, then HTTP.',18,MUTED)
text(960,951,'Reply follows the reverse path. No physical NIC, published host port or NAT is required for this same-bridge flow.',22,MUTED)
save('10-container-kernel-packet-flow.png')
