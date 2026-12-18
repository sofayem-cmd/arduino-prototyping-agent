from PIL import Image, ImageDraw, ImageFont
W,H=1800,1160
im=Image.new("RGB",(W,H),"#f7f7f4"); d=ImageDraw.Draw(im)
F=lambda s,b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"%("-Bold" if b else ""),s)
d.text((40,25),"Sea sensor logger, stage 1 wiring (concept)",font=F(40,True),fill="#222")
d.text((40,80),"ESP32-DevKitC (WROOM-32) + NEO-6M GPS + DS18B20 probe. USB powered. Power off while wiring. Pin labels from the table; check them against your actual board.",font=F(20),fill="#555")
# ESP32 board
bx,by,bw,bh=120,200,420,780
d.rounded_rectangle((bx,by,bx+bw,by+bh),20,fill="#1f3b57")
d.rectangle((bx+130,by+40,bx+290,by+260),fill="#c9ccd1"); d.text((bx+150,by+130),"ESP32-\nWROOM-32",font=F(22,True),fill="#333")
d.rectangle((bx+170,by+bh-40,bx+250,by+bh+10),fill="#999"); d.text((bx+160,by+bh+18),"USB to computer",font=F(18),fill="#333")
d.text((bx+120,by+300),"ESP32 DevKit",font=F(28,True),fill="white")
pins={"3V3":by+380,"GND":by+460,"GPIO4":by+540,"GPIO16 (RX2)":by+620,"GPIO17 (TX2)":by+700}
P={}
for n,y in pins.items():
    x=bx+bw; d.ellipse((x-14,y-14,x+14,y+14),fill="#e0b040",outline="#333",width=2)
    d.text((x-30,y),n,font=F(22,True),fill="white",anchor="rm"); P[n]=(x,y)
# GPS module
gx,gy=1150,170
d.rounded_rectangle((gx,gy,gx+460,gy+300),16,fill="#2a6b3a")
d.rectangle((gx+40,gy+40,gx+200,gy+200),fill="#d9c58a",outline="#7a6a3a",width=3); d.text((gx+120,gy+120),"patch\nantenna",font=F(20),fill="#333",anchor="mm",align="center")
d.text((gx+230,gy+50),"NEO-6M GPS\n(GY-NEO6MV2)",font=F(26,True),fill="white")
gp={"VCC":gy+150,"RX":gy+195,"TX":gy+240,"GND":gy+285}
G={}
for i,(n,y) in enumerate(gp.items()):
    x=gx; y=gy+70+i*60; d.ellipse((x-14,y-14,x+14,y+14),fill="#e0b040",outline="#333",width=2)
    d.text((x+22,y),n,font=F(22,True),fill="white",anchor="lm"); G[n]=(x,y)
# DS18B20 probe
RED,BLK,YEL,BLU,GRN="#d22","#222","#e8c800","#2a7de1","#18a058"
def wire(pts,c,w=7):
    d.line(pts,fill=c,width=w,joint="curve")
def dot(p,c="#333"): d.ellipse((p[0]-9,p[1]-9,p[0]+9,p[1]+9),fill=c)
d.rounded_rectangle((1440,770,1700,840),30,fill="#b8bcc2",outline="#666",width=3)
d.text((1570,805),"DS18B20 steel probe",font=F(20,True),fill="#222",anchor="mm")
d.text((1450,850),"waterproof, 3 wires",font=F(18),fill="#555")
D={}
for n,lab,c,y in [("VDD","VDD (often red)",RED,560),("DQ","DQ data (often yellow)",YEL,740),("GND","GND (often black)",BLK,800)]:
    x=1250; d.line((x,y,1440,805),fill=c,width=6)
    d.ellipse((x-14,y-14,x+14,y+14),fill="#e0b040",outline="#333",width=2)
    d.text((x+5,y-38),lab,font=F(18),fill="#333"); D[n]=(x,y)
wire([P["3V3"],(700,P["3V3"][1]),(700,G["VCC"][1]),G["VCC"]],RED)
wire([(700,P["3V3"][1]),(740,P["3V3"][1]),(740,560),D["VDD"]],RED)
wire([P["GND"],(780,P["GND"][1]),(780,G["GND"][1]),G["GND"]],BLK)
wire([(780,P["GND"][1]),(820,P["GND"][1]),(820,800),D["GND"]],BLK)
wire([P["GPIO4"],D["DQ"]],YEL)
wire([P["GPIO16 (RX2)"],(1000,P["GPIO16 (RX2)"][1]),(1000,G["TX"][1]),G["TX"]],GRN)
wire([P["GPIO17 (TX2)"],(960,P["GPIO17 (TX2)"][1]),(960,G["RX"][1]),G["RX"]],BLU)
# pull-up between VDD line and DQ line, vertical at x=1120
rx=1120
d.line((rx,560,rx,600),fill=RED,width=5); d.line((rx,700,rx,740),fill=YEL,width=5)
d.rectangle((rx-16,600,rx+16,700),fill="#d8b98a",outline="#555",width=2)
for i,c in enumerate(["#ff0","#8b00ff","#f00","#c90"]): d.rectangle((rx-16,612+i*22,rx+16,622+i*22),fill=c)
d.text((rx+28,650),"4.7 kΩ\npull-up",font=F(18,True),fill="#333",anchor="lm")
for p in [(700,580),(780,660),(rx,560),(rx,740)]: dot(p)
# table
tx,ty=1150,900
rows=[("ESP32","Goes to","Why"),("3V3","GPS VCC, probe VDD, resistor","power"),("GND","GPS GND, probe GND","common ground"),("GPIO16","GPS TX","GPS data in"),("GPIO17","GPS RX","optional config"),("GPIO4","probe DQ + resistor","temperature data")]
for i,r in enumerate(rows):
    f=F(19,i==0)
    for j,(c,xx) in enumerate(zip(r,(0,110,430))): d.text((tx+xx,ty+i*30),c,font=f,fill="#222")
d.text((40,H-40),"Status: concept drawing, Not run. Probe wire colours vary by seller; confirm VDD/DQ/GND from your listing. Confirm GPS VCC range on your module.",font=F(18),fill="#a33")
im.save("/mnt/project-files/sea-sensor/wiring-stage1.png")
