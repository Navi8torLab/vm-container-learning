"""Regenerate the five 4K light-mode diagrams. Requires Pillow and a sans-serif font."""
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
    text(1856,1045,f'{num:02}   •   VM & CONTAINER GUIDE',18,MUTED,True,'rm')
def save(name):im.save(OUT/name,optimize=True,dpi=(300,300))

# 1 — comparison: matching layers emphasize where isolation lives.
begin(1,'Virtual machines vs. containers','Two approaches to isolation, with different operating-system boundaries.','FOUNDATIONS')
for x,c,f,title,sub in [(64,BLUE,BL,'Virtual machines','Hardware virtualization'),(984,TEAL,TL,'Linux containers','Process isolation')]:
    panel(x,240,872,646,c)
    icon('vm' if x==64 else 'cube',x+38,269,65,c)
    text(x+122,284,title,35,INK,True,'lm')
    text(x+122,327,sub,22,MUTED,False,'lm')
    for i in range(2):
        bx=x+38+i*409
        rect(bx,370,387,256,f,c,16,2)
        text(bx+20,397,f'{"VM" if x==64 else "CONTAINER"} {i+1:02}',17,c,True,'lm')
        node(bx+17,419,353,70,'Application','App process','app',c,WHITE)
        node(bx+17,499,353,49,'Libraries / dependencies',c=c)
        if x==64:node(bx+17,558,353,51,'Guest OS + kernel',c=c,fill=PL,stroke=VIOLET)
        else:node(bx+17,558,353,51,'Isolated user space',c=c,fill=WHITE,stroke=c)
    if x==64:
        node(x+38,644,796,95,'Hypervisor','Virtual CPU, RAM, disks and vNICs','chip',BLUE,BL,BLUE)
    else:
        node(x+38,644,796,95,'Host Linux OS + runtime','One shared kernel · namespaces and cgroups','chip',TEAL,TL,TEAL)
    node(x+38,756,796,90,'Physical server','CPU   •   memory   •   storage   •   network','server',BLUE)
caption(90,917,'Separate guest kernels','Boot and manage each guest OS independently.',BLUE)
caption(1010,917,'Shared host kernel','No independent guest OS kernel per container.',TEAL)
save('01-vm-vs-container.png')

# 2 — VM networking with explicit virtual switch and VM endpoints.
begin(2,'Virtual machine networking','An external or bridged network can make each VM reachable through its own LAN IP.','VIRTUALIZATION')
panel(64,245,360,689,BLUE)
text(91,274,'PHYSICAL NETWORK',19,BLUE,True,'lt')
node(91,320,306,107,'LAN client','192.168.1.50','browser')
arrow([(244,427),(244,484)])
node(91,484,306,107,'Physical switch','LAN / VLAN','switch')
caption(92,650,'NAT alternative','Host forwarding may',GOLD)
text(112,715,'be necessary.',19,MUTED,False,'lt')
panel(490,245,1366,689,BLUE)
text(518,273,'PHYSICAL SERVER / HYPERVISOR',20,BLUE,True,'lt')
node(544,318,1258,90,'Physical NIC / uplink','Carries traffic to the external switch','link',BLUE,BL,BLUE)
arrow([(397,538),(456,538),(456,363),(544,363)])
arrow([(1173,408),(1173,447)])
node(544,447,1258,95,'Virtual switch / port group','Bridges frames to VM virtual NICs','switch',BLUE,BL,BLUE)
for x,title,ip,sub in [(544,'VM 01 · Linux','192.168.1.110','Guest OS + application'),(1188,'VM 02 · Linux','192.168.1.120','Docker Engine + containers')]:
    arrow([(x+307,542),(x+307,586)],TEAL)
    rect(x,586,614,286,TL,TEAL,18,2)
    icon('vm',x+23,607,55,TEAL);text(x+94,635,title,28,INK,True,'lm')
    node(x+24,675,566,79,'Virtual NIC',ip,'network',TEAL)
    node(x+24,767,566,78,sub,'Independent Linux guest kernel','chip',TEAL)
text(1173,902,'Each VM owns a virtual disk; storage may be backed by a datastore.',22,MUTED)
save('02-vm-network.png')

# 3 — lifecycle: image distribution vs. execution.
begin(3,'Docker: build, ship and run','A Dockerfile defines an image; the runtime launches an isolated container process.','DOCKER ENGINE')
panel(64,246,1792,342,BLUE)
text(94,275,'IMAGE LIFECYCLE',20,BLUE,True,'lt')
items=[(100,'Dockerfile','Build recipe','file',BLUE,BL),(553,'Image','Read-only layers','layers',BLUE,BL),(1006,'Registry','Image distribution','registry',VIOLET,PL),(1459,'Container','Instance of image','cube',TEAL,TL)]
for i,(x,t,sub,k,c,f) in enumerate(items):
    rect(x,329,360,201,f,c,18,2);icon(k,x+143,350,74,c)
    text(x+180,456,t,30,INK,True);text(x+180,495,sub,22,MUTED)
for i,label in enumerate(['build','push','pull + run']):
    a=items[i][0]+360;b=items[i+1][0];arrow([(a,421),(b,421)],BLUE)
    text((a+b)/2,396,label,18,BLUE,True)
panel(64,622,1792,340,TEAL)
text(94,652,'ON THE DOCKER HOST',20,TEAL,True,'lt')
for x,t,sub,k,c,f,w in [(100,'Docker CLI','docker run / build','terminal',BLUE,BL,375),(555,'Docker daemon','Manages resources','gear',BLUE,BL,375),(1010,'Container runtime','Starts isolation','chip',TEAL,TL,375),(1465,'App process','Running workload','app',TEAL,TL,354)]:
    node(x,712,w,106,t,sub,k,c,f,c)
for a,b in [(475,555),(930,1010),(1385,1465)]:arrow([(a,765),(b,765)],TEAL)
node(555,846,1264,79,'Linux kernel','Namespaces isolate access; cgroups limit resources','chip',VIOLET,PL,VIOLET)
text(100,875,'CLI sends commands',21,MUTED,False,'lt')
save('03-docker-lifecycle.png')

# 4 — inbound, east-west and outbound.
begin(4,'Docker bridge networking','Follow a request from the LAN to a published container port; peer containers use internal DNS.','CONTAINER NETWORKS')
panel(64,246,360,690,BLUE)
text(91,276,'EXTERNAL CLIENT',19,BLUE,True,'lt')
node(90,344,308,106,'Browser / curl','192.168.1.50','browser')
text(244,490,'192.168.1.120:8080',22,BLUE,True)
rect(90,574,308,278,GL,GOLD,16,2)
text(109,600,'PORT PUBLISHING',18,GOLD,True,'lt')
text(109,641,'LAN access',23,INK,True,'lt')
text(109,676,'-p 8080:80',23,BLUE,True,'lt')
text(109,723,'Host-only access',23,INK,True,'lt')
text(109,758,'-p 127.0.0.1:8080:80',18,MUTED,True,'lt')
text(109,804,'EXPOSE ≠ publish',20,GOLD,True,'lt')
panel(490,246,1366,690,BLUE)
text(518,276,'DOCKER HOST  ·  192.168.1.120',22,BLUE,True,'lt')
node(533,338,453,105,'Host port 8080','TCP published listener','link',BLUE,BL,BLUE)
node(1235,338,572,105,'Docker forwarding','DNAT / port mapping 8080 → 80','shield',GOLD,GL,GOLD)
arrow([(398,397),(533,397)])
arrow([(986,390),(1235,390)])
text(1110,367,'inbound',18,BLUE,True)
rect(533,510,1274,347,TL,TEAL,19,2)
icon('network',555,526,45,TEAL)
text(613,550,'lab-net   •   User-defined bridge   •   172.20.0.0/16',25,TEAL,True,'lm')
node(580,620,478,113,'web container','172.20.0.2:80','cube',TEAL)
node(1310,620,450,113,'Peer container','172.20.0.3','cube',TEAL)
# steer inbound path above text and into web from left.
arrow([(1521,443),(1521,478),(554,478),(554,676),(580,676)],BLUE)
arrow([(1310,676),(1058,676)],TEAL)
text(1184,648,'HTTP',17,TEAL,True)
text(1170,765,'Peer request: http://web:80  ·  Docker DNS resolves service name',22,TEAL,True)
node(580,792,1180,46,'Linux software bridge  ·  virtual Ethernet pairs',c=TEAL)
text(1170,896,'Outbound: container traffic is commonly masqueraded via the Docker host.',21,MUTED)
save('04-docker-network.png')

# 5 — map exact lab configuration.
begin(5,'Docker Compose: web + backend','One compose.yaml defines the services, isolated network, published port and persistent storage.','MULTI-CONTAINER APPLICATION')
panel(64,246,375,690,VIOLET)
text(91,276,'PROJECT DEFINITION',19,VIOLET,True,'lt')
node(91,318,321,105,'compose.yaml','Services + resources','file',VIOLET,PL,VIOLET)
pill(91,442,321,'docker compose up -d',PL,VIOLET)
node(91,560,321,105,'Host browser','localhost:8080','browser',BLUE,BL,BLUE)
caption(91,720,'Access model','Only web is published.',BLUE)
text(111,791,'Backend stays internal.',19,MUTED,False,'lt')
panel(501,246,1355,690,BLUE)
text(530,275,'DOCKER HOST / COMPOSE PROJECT',20,BLUE,True,'lt')
arrow([(412,371),(501,371)],VIOLET,4,13,True)
rect(545,330,1267,441,TL,TEAL,19,2)
icon('network',566,348,48,TEAL)
text(630,371,'app-net   •   Compose bridge network',26,TEAL,True,'lm')
node(585,478,500,128,'web · NGINX','Container TCP port 80','cube',TEAL,WHITE,TEAL)
node(1280,478,487,128,'backend · Python','Container TCP port 8000','cube',TEAL,WHITE,TEAL)
arrow([(412,612),(462,612),(462,542),(585,542)],BLUE)
text(835,443,'127.0.0.1:8080 → 80',23,BLUE,True)
text(1524,443,'No host port published',22,TEAL,True)
arrow([(1085,542),(1280,542)],TEAL)
text(1182,512,'proxy',18,TEAL,True)
text(1178,646,'/api/  →  http://backend:8000/',25,TEAL,True)
text(1178,691,'Docker DNS resolves the backend service name.',21,MUTED)
node(1280,818,487,86,'backend-data','Named volume · /data','disk',GOLD,GL,GOLD)
arrow([(1524,606),(1524,636),(1790,636),(1790,861),(1767,861)],GOLD,4)
node(545,818,682,86,'Bind mounts','NGINX config and static HTML (read-only)','file',BLUE,BL,BLUE)
arrow([(610,818),(610,606)],BLUE,3,12,True)
save('05-docker-compose.png')

# 6 — Annotate the exact Dockerfile used in the build lab.
begin(6,'Anatomy of a Dockerfile','Every instruction has a purpose: choose a base, package the application and define runtime defaults.','DOCKERFILE')
panel(64,246,1792,610,BLUE)
rect(88,274,848,558,DARK,None,17)
icon('file',108,293,44,'#C8DBF2')
text(165,316,'Dockerfile',25,'#FFFFFF',True,'lm')
pill(694,298,219,'NGINX WEBSITE', '#284862','#C8DBF2')
line([(108,350),(916,350)],'#46637A',1.6)
mono_path='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
mono=ImageFont.truetype(mono_path,22*S)
def code_line(y,number,keyword,args,color):
    text(113,y,str(number).zfill(2),17,'#8DA6BE',False,'lm')
    d.text(xy(161,y),keyword+' ',font=mono,fill=color,anchor='lm')
    kw=d.textlength(keyword+' ',font=mono)/S
    d.text(xy(161+kw,y),args,font=mono,fill='#F0F6FC',anchor='lm')

rows=[
('ARG','BASE_IMAGE=docker.io/library/nginx:alpine','Build-time parameter','Override the base registry or image via --build-arg.','BUILD',BLUE,BL),
('FROM','${BASE_IMAGE}','Base image','Starts the build stage with NGINX and its dependencies.','BUILD',BLUE,BL),
('LABEL','maintainer="Navi8torLab"','Image metadata','Records ownership or descriptive information.','METADATA',VIOLET,PL),
('COPY','index.html /usr/share/nginx/html/index.html','Application content','Copies the site from the build context into the image.','BUILD',BLUE,BL),
('EXPOSE','80','Container port','Documents TCP 80 only; use -p to publish it on the host.','METADATA',VIOLET,PL),
('CMD','["nginx", "-g", "daemon off;"]','Default runtime command','Starts NGINX in the foreground when a container runs.','RUNTIME',TEAL,TL),
]
for i,(kw,args,heading,detail,category,c,f) in enumerate(rows):
    y=390+i*74
    if i%2==0: rect(106,y-30,812,60,'#1D3B52',None,6)
    code_line(y,i+1,kw,args,{'BUILD':'#8EC6FF','METADATA':'#C4B5FD','RUNTIME':'#72E1CB'}[category])
    arrow([(936,y),(979,y)],c,3,10)
    rect(979,y-32,849,64,f,c,9,1.5)
    text(999,y-12,heading,23,INK,True,'lm')
    text(999,y+15,detail,19,MUTED,False,'lm')
    # Badge is aligned with heading and never overlays detail.
    pill(1655,y-30,157,category,WHITE,c)
panel(64,879,1792,106,TEAL)
icon('terminal',91,900,58,BLUE)
text(160,909,'docker build -t navi8torlab/hello-web:1.0 .',24,INK,True,'lm')
text(160,946,'Build context = current directory',20,MUTED,False,'lm')
arrow([(842,932),(1020,932)],BLUE,4)
icon('layers',1050,902,54,VIOLET)
text(1116,931,'IMAGE',23,VIOLET,True,'lm')
arrow([(1250,932),(1395,932)],TEAL,4)
icon('cube',1424,901,56,TEAL)
text(1492,912,'docker run',26,INK,True,'lm')
text(1492,948,'Creates a container',20,MUTED,False,'lm')
save('06-dockerfile-annotated.png')

# 7 — Nexus distribution model and air-gap guidance.
begin(7,'Navi8torLab container registry blueprint','Use Nexus for approved base images, build outputs and downstream Docker / Kubernetes pulls.','PRIVATE REGISTRY')
panel(64,245,360,666,BLUE)
text(91,274,'CONNECTED SOURCE',19,BLUE,True,'lt')
node(91,316,306,105,'Docker Hub','Approved base images','registry',BLUE,BL,BLUE)
node(91,500,306,105,'Staging host','Verify and export','shield',GOLD,GL,GOLD)
arrow([(244,421),(244,500)],GOLD,3)
caption(91,670,'Offline boundary','Transfer approved artifacts',GOLD)
text(111,736,'into hosted storage.',19,MUTED,False,'lt')
text(111,771,'No live upstream needed.',19,MUTED,False,'lt')

panel(489,245,883,666,VIOLET)
text(518,274,'NEXUS REPOSITORY  ·  TLS / AUTHENTICATION',20,VIOLET,True,'lt')
node(530,328,367,113,'docker-proxy','Example :5001','registry',BLUE,BL,BLUE)
node(962,328,367,113,'docker-hosted','Example :5000','registry',TEAL,TL,TEAL)
arrow([(397,368),(530,368)],BLUE)
text(463,343,'cache',18,BLUE,True)
arrow([(397,552),(453,552),(453,471),(1145,471),(1145,441)],GOLD,3,12,True)
text(925,488,'Approved offline import into hosted',18,GOLD,True)
node(655,573,553,113,'docker-group','Example :5002 · unified pull endpoint','network',VIOLET,PL,VIOLET)
arrow([(713,441),(713,460),(690,460),(690,573)],BLUE)
arrow([(1210,441),(1210,538),(1170,538),(1170,573)],TEAL)
text(930,528,'Hosted + proxy membership',20,VIOLET,True)
rect(530,751,799,112,GL,GOLD,14)
icon('shield',550,774,54,GOLD)
text(618,774,'Secure distribution',23,INK,True,'lt')
text(618,810,'Trusted CA  •  read-only deploy credentials  •  digest pinning',20,MUTED,False,'lt')
panel(1436,245,420,666,TEAL)
text(1463,274,'CONSUMERS',19,TEAL,True,'lt')
node(1463,328,365,113,'CI runner','Build, test, scan, push','terminal',TEAL,TL,TEAL)
arrow([(1463,384),(1329,384)],TEAL)
text(1396,359,'push',18,TEAL,True)
arrow([(1208,620),(1402,620),(1402,431),(1463,431)],VIOLET,3)
node(1463,542,365,105,'Docker / Compose','Pull + run images','cube',TEAL,WHITE,TEAL)
arrow([(1402,596),(1463,596)],VIOLET,3)
node(1463,686,365,105,'Kubernetes','containerd pulls images','network',TEAL,WHITE,TEAL)
arrow([(1402,620),(1402,738),(1463,738)],VIOLET,3)
text(1392,650,'pull',18,VIOLET,True,'rm')
text(1645,843,'Argo CD syncs Git manifests.',19,MUTED)
text(960,961,'Suggested endpoints only  ·  devops-nexus.navi8torlab.com  ·  configure actual connectors and routes',23,MUTED)
save('07-navi8torlab-registry.png')
