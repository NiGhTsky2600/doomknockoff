import pygame
import math
import random
import numpy as np
import pygame.surfarray as sa

WIDTH, HEIGHT = 640, 480
HALF_HEIGHT   = HEIGHT // 2
FPS           = 60
FOV           = math.pi / 3
NUM_RAYS      = WIDTH // 4
MAX_DEPTH     = 20
DELTA_ANGLE   = FOV / NUM_RAYS
DIST_TO_PROJ  = (WIDTH // 2) / math.tan(FOV / 2)
SCALE         = WIDTH // NUM_RAYS
MOVE_SPEED    = 0.05
ROT_SPEED     = 0.03
TEX_SIZE      = 64

WHITE  = (255,255,255)
GREEN  = (50,200,80)
YELLOW = (240,210,50)
RED    = (220,50,50)
BLACK  = (0,0,0)

# ─── MAPS (3 levels) ────────────────────────────────────────
MAPS = [
    # Level 1 — intro hall
    [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1],
        [1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1],
        [1,0,1,1,0,0,1,0,0,0,1,1,1,0,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,1,0,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,1,1,0,0,1,1,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,1],
        [1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,1],
        [1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,1],
        [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,1,0,0,0,0,0,9,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    ],
    # Level 2 — maze
    [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1],
        [1,0,1,0,1,0,1,1,1,1,0,1,0,1,0,1],
        [1,0,1,0,0,0,1,0,0,1,0,0,0,1,0,1],
        [1,0,1,1,1,0,1,0,1,1,0,1,1,1,0,1],
        [1,0,0,0,1,0,0,0,1,0,0,1,0,0,0,1],
        [1,1,1,0,1,1,1,0,1,0,1,1,0,1,1,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,0,1,1,0,1,1,0,1,1,0,1],
        [1,0,1,0,0,0,1,0,0,1,0,0,1,0,0,1],
        [1,0,0,0,1,0,0,0,1,0,0,1,0,0,1,1],
        [1,1,0,1,1,0,1,0,1,0,1,1,0,1,0,1],
        [1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1],
        [1,0,1,1,0,1,1,0,1,0,0,1,1,0,1,1],
        [1,0,0,0,0,0,0,0,1,0,0,0,0,0,9,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    ],
    # Level 3 — final boss room
    [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,0,0,0,0,0,0,0,0,1,1,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,1,0,0,0,0,0,0,0,0,0,0,1,0,1],
        [1,0,1,1,0,0,0,0,0,0,0,0,1,1,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    ],
]

LEVEL_SPAWNS = [
    [(13.5,1.5),(13.5,5.5),(7.5,7.5),(1.5,13.5),(9.5,13.5)],
    [(1.5,1.5),(14.5,1.5),(7.5,7.5),(1.5,13.5),(14.5,13.5),(7.5,3.5),(3.5,7.5)],
    [(3.5,3.5),(12.5,3.5),(3.5,12.5),(12.5,12.5),(7.5,7.5),(7.5,3.5),(7.5,12.5),(3.5,7.5),(12.5,7.5)],
]
LEVEL_ZOMBIE_TYPES = [
    ["normal","normal","normal","fast","normal"],
    ["normal","fast","tank","normal","fast","normal","normal"],
    ["fast","tank","fast","tank","normal","fast","normal","tank","fast"],
]

current_map = MAPS[0]
MAP_W = 16; MAP_H = 16

wall_arr = floor_arr = ceil_arr = None

# ─── WEAPONS ────────────────────────────────────────────────
WEAPONS = {
    "pistol":  {"name":"PISTOL",  "damage":1, "cooldown":25, "range":12, "spread":0.08, "ammo_type":"pistol"},
    "shotgun": {"name":"SHOTGUN", "damage":1, "cooldown":40, "range":8,  "spread":0.25, "pellets":6, "ammo_type":"shells"},
    "knife":   {"name":"KNIFE",   "damage":5, "cooldown":20, "range":1.2,"spread":0.0,  "ammo_type":"none"},
}

# ─── PARTICLES ──────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, vx, vy, life):
        self.x=x; self.y=y; self.color=color
        self.vx=vx; self.vy=vy; self.life=life; self.max_life=life
    def update(self):
        self.x+=self.vx; self.y+=self.vy
        self.vy+=0.08  # gravity
        self.life-=1
        return self.life>0

# ─── BLOOD SPLAT (wall decal) ───────────────────────────────
class BloodSplat:
    def __init__(self, x, y):
        self.x=x; self.y=y
        self.size=random.randint(3,8)
        self.alpha=200

# ─── PICKUP ─────────────────────────────────────────────────
class Pickup:
    def __init__(self, x, y, kind):
        self.x=x; self.y=y; self.kind=kind
        self.alive=True
        self.bob=0.0
    def update(self):
        self.bob=(self.bob+0.05)%(2*math.pi)

# ─── TEXTURES ───────────────────────────────────────────────
def make_brick_texture():
    random.seed(1)
    tex=pygame.Surface((TEX_SIZE,TEX_SIZE))
    bh,bw=8,16; mortar=(50,40,35)
    bricks=[(120,60,50),(100,50,40),(130,65,55),(110,55,45)]
    for y in range(TEX_SIZE):
        row=y//bh; off=(bw//2) if row%2==1 else 0
        for x in range(TEX_SIZE):
            if y%bh==0 or y%bh==bh-1 or (x+off)%bw==0 or (x+off)%bw==1:
                tex.set_at((x,y),mortar)
            else:
                seed=((x+off)//bw*7+row*13)%len(bricks)
                base=bricks[seed]; n=random.randint(-12,12)
                tex.set_at((x,y),tuple(max(0,min(255,c+n)) for c in base))
    return tex

def make_floor_texture():
    random.seed(2); tex=pygame.Surface((TEX_SIZE,TEX_SIZE))
    for y in range(TEX_SIZE):
        for x in range(TEX_SIZE):
            b=random.randint(28,45); tex.set_at((x,y),(b,b-5,b-8))
    for _ in range(6):
        cx,cy=random.randint(0,TEX_SIZE-1),random.randint(0,TEX_SIZE-1)
        for _ in range(random.randint(5,15)):
            cx=max(0,min(TEX_SIZE-1,cx+random.randint(-1,1)))
            cy=max(0,min(TEX_SIZE-1,cy+random.randint(-1,1)))
            tex.set_at((cx,cy),(15,12,10))
    return tex

def make_ceil_texture():
    random.seed(3); tex=pygame.Surface((TEX_SIZE,TEX_SIZE))
    for y in range(TEX_SIZE):
        for x in range(TEX_SIZE):
            b=random.randint(14,26); tex.set_at((x,y),(b,b,b+6))
    return tex

def make_zombie_sprite(size=64, kind="normal"):
    surf=pygame.Surface((size,size),pygame.SRCALPHA)
    s=size//16
    def px(c,r,col,w=1,h=1): pygame.draw.rect(surf,col,(c*s,r*s,s*w,s*h))
    if kind=="normal":
        body=(60,90,55); head=(100,130,90); eye=(220,20,20)
        px(5,6,body,6,5); px(5,2,head,6,4)
        px(6,3,eye); px(9,3,eye)
        px(6,5,(160,10,10),4,1)
        px(3,6,(55,85,50),2,4); px(11,6,(55,85,50),2,4)
        px(5,11,(40,60,80),2,4); px(9,11,(40,60,80),2,4)
        px(3,4,(80,110,75),2,2); px(11,4,(80,110,75),2,2)
        px(7,5,(180,10,10),1,2)
    elif kind=="fast":
        # skinny, red eyes, darker
        body=(40,70,35); head=(80,110,70); eye=(255,0,0)
        px(6,6,body,4,5); px(6,2,head,4,4)
        px(7,3,eye); px(9,3,eye)
        px(6,5,(140,5,5),3,1)
        px(5,6,(35,65,30),1,5); px(10,6,(35,65,30),1,5)
        px(6,11,(30,50,70),1,4); px(9,11,(30,50,70),1,4)
        px(5,3,(60,90,55),1,3); px(10,3,(60,90,55),1,3)
    elif kind=="tank":
        # huge, dark green, glowing eyes
        body=(30,60,25); head=(60,90,50); eye=(255,120,0)
        px(4,5,body,8,6); px(4,1,head,8,5)
        px(5,2,eye,2,2); px(9,2,eye,2,2)
        px(5,6,(20,50,15),6,2)
        px(2,5,(25,55,20),2,6); px(12,5,(25,55,20),2,6)
        px(4,11,(30,50,70),3,4); px(9,11,(30,50,70),3,4)
    return surf

def make_vignette(w,h):
    surf=pygame.Surface((w,h),pygame.SRCALPHA)
    cx,cy=w//2,h//2; mr=math.sqrt(cx**2+cy**2)
    for y in range(0,h,4):
        for x in range(0,w,4):
            a=min(255,int(180*((math.sqrt((x-cx)**2+(y-cy)**2)/mr)**2)))
            pygame.draw.rect(surf,(0,0,0,a),(x,y,4,4))
    return surf

def make_exit_sprite(size=48):
    surf=pygame.Surface((size,size),pygame.SRCALPHA)
    pygame.draw.rect(surf,(20,200,20),(4,4,size-8,size-8),border_radius=4)
    pygame.draw.rect(surf,(10,255,10),(4,4,size-8,size-8),3,border_radius=4)
    f=pygame.font.SysFont("monospace",14,bold=True)
    t=f.render("EXIT",True,(0,0,0))
    surf.blit(t,(size//2-t.get_width()//2,size//2-t.get_height()//2))
    return surf

# ─── GUN DRAWING ────────────────────────────────────────────
GUN_PX=4
GUN_DATA=[
    (3,0,(80,80,80)),(4,0,(80,80,80)),(5,0,(80,80,80)),(6,0,(80,80,80)),
    (3,1,(90,90,90)),(4,1,(60,60,60)),(5,1,(60,60,60)),(6,1,(90,90,90)),
    (3,2,(70,70,70)),(4,2,(50,50,50)),(5,2,(50,50,50)),(6,2,(70,70,70)),
    (2,3,(100,70,40)),(3,3,(90,65,35)),(4,3,(80,60,30)),(5,3,(90,65,35)),
    (6,3,(100,70,40)),(7,3,(80,60,30)),(8,3,(70,55,25)),
    (2,4,(110,75,40)),(3,4,(95,68,36)),(4,4,(85,62,32)),(5,4,(95,68,36)),
    (6,4,(110,75,40)),(7,4,(90,65,35)),(8,4,(75,58,28)),
    (1,5,(100,70,38)),(2,5,(105,72,39)),(3,5,(90,65,34)),(4,5,(80,60,30)),
    (5,5,(90,65,34)),(6,5,(105,72,39)),(7,5,(95,68,36)),(8,5,(80,60,30)),
    (3,6,(80,55,28)),(4,6,(75,52,26)),(5,6,(80,55,28)),
    (3,7,(70,48,24)),(4,7,(65,45,22)),(5,7,(70,48,24)),
    (4,8,(60,42,20)),(5,8,(60,42,20)),
]
KNIFE_DATA=[
    (5,0,(200,200,210)),(5,1,(190,190,200)),(6,1,(210,210,220)),
    (4,2,(180,180,190)),(5,2,(200,200,210)),(6,2,(170,170,180)),
    (5,3,(190,190,200)),(5,4,(180,180,190)),
    (5,5,(100,70,40)),(6,5,(110,75,42)),(5,6,(90,65,35)),(6,6,(100,70,40)),
    (5,7,(80,55,28)),(6,7,(90,62,32)),(5,8,(75,50,25)),(6,8,(85,58,30)),
]

def draw_gun(screen, weapon, bob=0, flash=False, swing=0):
    gx=WIDTH//2-4*GUN_PX; gy=HEIGHT-9*GUN_PX-20+bob+abs(swing)*3
    if weapon=="knife":
        offset_x=int(swing*10)
        for col,row,color in KNIFE_DATA:
            pygame.draw.rect(screen,color,(gx+col*GUN_PX+offset_x,gy+row*GUN_PX,GUN_PX,GUN_PX))
    else:
        for col,row,color in GUN_DATA:
            # shotgun is slightly bigger
            sc=GUN_PX+1 if weapon=="shotgun" else GUN_PX
            pygame.draw.rect(screen,color,(gx+col*sc,gy+row*sc,sc,sc))
        if flash:
            fx=gx+4*GUN_PX+GUN_PX//2; fy=gy-GUN_PX
            size=18 if weapon=="shotgun" else 12
            for r,c in [(size,(255,220,80)),(size-4,(255,160,40)),(size-8,(255,255,180))]:
                pygame.draw.circle(screen,c,(fx,fy),r)

# ─── FLICKER ────────────────────────────────────────────────
class Flicker:
    def __init__(self):
        self.v=1.0; self.t=1.0; self.timer=0; random.seed(None)
    def update(self):
        self.timer-=1
        if self.timer<=0:
            self.timer=random.randint(8,60); self.t=random.uniform(0.72,1.0)
            if random.random()<0.05: self.t=random.uniform(0.3,0.55)
        self.v+=(self.t-self.v)*0.18; return self.v

# ─── ZOMBIE ─────────────────────────────────────────────────
class Zombie:
    CONFIGS = {
        "normal": {"hp":3,  "speed":0.008, "size":1.0, "damage":8,  "attack_range":0.65, "color":(0,200,50)},
        "fast":   {"hp":2,  "speed":0.022, "size":0.7, "damage":5,  "attack_range":0.55, "color":(0,255,200)},
        "tank":   {"hp":10, "speed":0.004, "size":1.4, "damage":15, "attack_range":0.8,  "color":(255,120,0)},
    }
    def __init__(self,x,y,sprite,kind="normal"):
        cfg=self.CONFIGS[kind]
        self.x=x; self.y=y; self.sprite=sprite; self.kind=kind
        self.hp=cfg["hp"]; self.max_hp=cfg["hp"]
        self.speed=cfg["speed"]; self.size=cfg["size"]
        self.damage=cfg["damage"]; self.attack_range=cfg["attack_range"]
        self.dot_color=cfg["color"]
        self.alive=True; self.hit_flash=0; self.angle=0.0; self.dist=0.0
        self.attack_cd=0; self.jumpscare=False; self.jumpscare_timer=0
    def update(self,player,map_grid):
        if not self.alive: return
        dx=player.x-self.x; dy=player.y-self.y
        self.dist=math.sqrt(dx**2+dy**2)
        if self.dist<0.0001: return
        self.angle=math.atan2(dy,dx)
        if self.dist>self.attack_range:
            spd=self.speed*(2.5 if self.jumpscare else 1.0)
            nx=self.x+math.cos(self.angle)*spd
            ny=self.y+math.sin(self.angle)*spd
            mx,my=int(nx),int(ny)
            if 0<=mx<MAP_W and 0<=my<MAP_H and not map_grid[my][mx]:
                self.x=nx; self.y=ny
        if self.hit_flash>0: self.hit_flash-=1
        if self.attack_cd>0: self.attack_cd-=1
        # jumpscare: activate when close
        if not self.jumpscare and self.dist<3.0:
            if random.random()<0.002:
                self.jumpscare=True; self.jumpscare_timer=120
        if self.jumpscare:
            self.jumpscare_timer-=1
            if self.jumpscare_timer<=0: self.jumpscare=False
    def take_hit(self,dmg=1):
        self.hp-=dmg; self.hit_flash=8
        if self.hp<=0: self.alive=False
        return not self.alive

# ─── PLAYER ─────────────────────────────────────────────────
class Player:
    def __init__(self):
        self.x=1.5; self.y=1.5; self.angle=0.0
        self.hp=100; self.max_hp=100
        self.ammo={"pistol":30,"shells":8,"none":999}
        self.weapons=["pistol","knife"]
        self.weapon_idx=0
        self.bob=0.0; self.bob_dir=1; self.moving=False
        self.damage_flash=0; self.swing=0
    @property
    def weapon(self): return self.weapons[self.weapon_idx]
    def move(self,keys,touch):
        sin_a=math.sin(self.angle); cos_a=math.cos(self.angle)
        dx=dy=0; self.moving=False
        fwd  =keys[pygame.K_w]or keys[pygame.K_UP]  or touch.pressed["up"]
        back =keys[pygame.K_s]or keys[pygame.K_DOWN] or touch.pressed["down"]
        sl   =keys[pygame.K_a]                        or touch.pressed["left"]
        sr   =keys[pygame.K_d]                        or touch.pressed["right"]
        tl   =keys[pygame.K_LEFT]                     or touch.pressed["turn_l"]
        tr   =keys[pygame.K_RIGHT]                    or touch.pressed["turn_r"]
        if fwd:  dx+=cos_a*MOVE_SPEED; dy+=sin_a*MOVE_SPEED; self.moving=True
        if back: dx-=cos_a*MOVE_SPEED; dy-=sin_a*MOVE_SPEED; self.moving=True
        if sl:   dx+=sin_a*MOVE_SPEED; dy-=cos_a*MOVE_SPEED; self.moving=True
        if sr:   dx-=sin_a*MOVE_SPEED; dy+=cos_a*MOVE_SPEED; self.moving=True
        if tl:   self.angle-=ROT_SPEED
        if tr:   self.angle+=ROT_SPEED
        m=0.2
        map_g=current_map
        if dx:
            nx=self.x+dx+(m if dx>0 else -m)
            if 0<=int(nx)<MAP_W and map_g[int(self.y)][int(nx)] not in (1,): self.x+=dx
        if dy:
            ny=self.y+dy+(m if dy>0 else -m)
            if 0<=int(ny)<MAP_H and map_g[int(ny)][int(self.x)] not in (1,): self.y+=dy
        self.angle%=2*math.pi
        if self.moving:
            self.bob+=0.15*self.bob_dir
            if abs(self.bob)>5: self.bob_dir*=-1
        else: self.bob*=0.85
        if self.damage_flash>0: self.damage_flash-=1
        if self.swing!=0: self.swing=self.swing*0.7 if abs(self.swing)>0.1 else 0

# ─── TOUCH CONTROLS ─────────────────────────────────────────
class TouchControls:
    def __init__(self):
        self.btn=55; gap=self.btn; pad=10
        lx=pad; ly=HEIGHT-self.btn*3-pad
        self.btns={
            "up":    pygame.Rect(lx+gap,    ly,       self.btn,self.btn),
            "down":  pygame.Rect(lx+gap,    ly+gap*2, self.btn,self.btn),
            "left":  pygame.Rect(lx,        ly+gap,   self.btn,self.btn),
            "right": pygame.Rect(lx+gap*2,  ly+gap,   self.btn,self.btn),
            "turn_l":pygame.Rect(lx,        ly-gap-5, self.btn,self.btn),
            "turn_r":pygame.Rect(lx+gap*2,  ly-gap-5, self.btn,self.btn),
            "shoot": pygame.Rect(WIDTH-self.btn*2-pad,HEIGHT-self.btn-pad,self.btn*2,self.btn),
            "swap":  pygame.Rect(WIDTH-self.btn-pad,  HEIGHT-self.btn*2-pad-5,self.btn,self.btn),
        }
        self.pressed={k:False for k in self.btns}
        self.finger_map={}
    def handle_event(self,event):
        if event.type in (pygame.FINGERDOWN,pygame.FINGERMOTION):
            fx=int(event.x*WIDTH); fy=int(event.y*HEIGHT); fid=event.finger_id
            for name,rect in self.btns.items():
                if rect.collidepoint(fx,fy):
                    self.pressed[name]=True; self.finger_map[fid]=name; break
        elif event.type==pygame.FINGERUP:
            fid=event.finger_id
            if fid in self.finger_map:
                self.pressed[self.finger_map[fid]]=False; del self.finger_map[fid]
        if event.type==pygame.MOUSEBUTTONDOWN:
            mx,my=event.pos
            for name,rect in self.btns.items():
                if rect.collidepoint(mx,my): self.pressed[name]=True
        elif event.type==pygame.MOUSEBUTTONUP:
            for name in self.pressed: self.pressed[name]=False
    def draw(self,screen,font):
        labels={"up":"↑","down":"↓","left":"←","right":"→",
                "turn_l":"◀","turn_r":"▶","shoot":"SHOOT","swap":"SWAP"}
        for name,rect in self.btns.items():
            pressed=self.pressed[name]
            if name=="shoot": bg=(180,30,30,200) if not pressed else (220,60,60,230); brd=(255,80,80)
            elif name=="swap": bg=(30,80,180,200) if not pressed else (60,110,220,230); brd=(80,150,255)
            else: bg=(40,40,40,180) if not pressed else (80,80,80,220); brd=(120,120,120)
            s=pygame.Surface((rect.w,rect.h),pygame.SRCALPHA); s.fill(bg)
            screen.blit(s,rect.topleft)
            pygame.draw.rect(screen,brd,rect,2,border_radius=8)
            lbl=font.render(labels[name],True,WHITE)
            screen.blit(lbl,(rect.x+rect.w//2-lbl.get_width()//2,rect.y+rect.h//2-lbl.get_height()//2))

# ─── FLOOR/CEILING ──────────────────────────────────────────
def draw_floor_ceiling(screen_arr,player,flick):
    pa=player.angle
    rx0=math.cos(pa-FOV/2); ry0=math.sin(pa-FOV/2)
    rx1=math.cos(pa+FOV/2); ry1=math.sin(pa+FOV/2)
    ys=np.arange(HALF_HEIGHT,HEIGHT,dtype=np.float32)
    row_dist=(HEIGHT*0.5)/(ys-HALF_HEIGHT+0.0001)
    fsx=row_dist*(rx1-rx0)/WIDTH; fsy=row_dist*(ry1-ry0)/WIDTH
    xs=np.arange(WIDTH,dtype=np.float32)
    for i,y in enumerate(range(HALF_HEIGHT,HEIGHT)):
        rd=row_dist[i]; fog=max(0.0,1.0-rd/6.0)*flick
        if fog<=0: continue
        fx=player.x+rd*rx0+fsx[i]*xs; fy=player.y+rd*ry0+fsy[i]*xs
        tx=(fx*TEX_SIZE).astype(np.int32)%TEX_SIZE; ty=(fy*TEX_SIZE).astype(np.int32)%TEX_SIZE
        screen_arr[:,y]=(floor_arr[tx,ty]*fog).astype(np.uint8)
        cy2=HEIGHT-y-1
        if 0<=cy2<HEIGHT: screen_arr[:,cy2]=(ceil_arr[tx,ty]*fog*0.55).astype(np.uint8)

# ─── RAYCASTING ─────────────────────────────────────────────
def cast_rays(screen_arr,player,flick):
    z_buf=np.full(NUM_RAYS,MAX_DEPTH,dtype=np.float32)
    map_g=current_map
    for ray in range(NUM_RAYS):
        angle=player.angle-FOV/2+ray*DELTA_ANGLE
        sin_a=math.sin(angle); cos_a=math.cos(angle)
        for d in range(1,MAX_DEPTH*10):
            df=d*0.05
            tx=player.x+cos_a*df; ty=player.y+sin_a*df
            mx=int(tx); my=int(ty)
            if 0<=mx<MAP_W and 0<=my<MAP_H and map_g[my][mx]==1:
                df*=math.cos(player.angle-angle)
                z_buf[ray]=df
                wh=min(int(DIST_TO_PROJ/(df+0.0001)),HEIGHT)
                side=0.65 if abs(sin_a)>abs(cos_a) else 1.0
                texx=int((tx if abs(sin_a)>abs(cos_a) else ty)*TEX_SIZE)%TEX_SIZE
                fog=max(0.0,1.0-df/MAX_DEPTH)*flick*side
                tex_col=wall_arr[texx,:,:].astype(np.float32)
                indices=np.linspace(0,TEX_SIZE-1,wh).astype(np.int32)
                col_pixels=(tex_col[indices]*fog).clip(0,255).astype(np.uint8)
                y_start=max(HALF_HEIGHT-wh//2,0); y_end=min(HALF_HEIGHT+wh//2,HEIGHT)
                offset=y_start-(HALF_HEIGHT-wh//2)
                seg=col_pixels[offset:offset+(y_end-y_start)]
                x_start=ray*SCALE; x_end=min(x_start+SCALE,WIDTH)
                for xp in range(x_start,x_end): screen_arr[xp,y_start:y_end]=seg
                break
    return z_buf

# ─── SPRITES ────────────────────────────────────────────────
def draw_sprites(screen,player,zombies,pickups,exit_spr,exit_pos,z_buf):
    items=[]
    for z in zombies:
        if z.alive: items.append(("zombie",z,z.dist))
    for p in pickups:
        if p.alive:
            d=math.sqrt((p.x-player.x)**2+(p.y-player.y)**2)
            items.append(("pickup",p,d))
    if exit_pos:
        d=math.sqrt((exit_pos[0]-player.x)**2+(exit_pos[1]-player.y)**2)
        items.append(("exit",exit_pos,d))
    items.sort(key=lambda x: x[2],reverse=True)

    for item in items:
        kind=item[0]
        if kind=="zombie":
            z=item[1]; dist=max(z.dist,0.1)
            ox=z.x; oy=z.y; spr=z.sprite; sz=z.size
        elif kind=="pickup":
            p=item[1]; dist=max(item[2],0.1)
            ox=p.x; oy=p.y+math.sin(p.bob)*0.1; spr=None; sz=0.6
        elif kind=="exit":
            pos=item[1]; dist=max(item[2],0.1)
            ox=pos[0]; oy=pos[1]; spr=exit_spr; sz=1.0

        dx=ox-player.x; dy=oy-player.y
        sa2=math.atan2(dy,dx)-player.angle
        while sa2>math.pi:  sa2-=2*math.pi
        while sa2<-math.pi: sa2+=2*math.pi
        if abs(sa2)>FOV*0.75: continue
        sx=int((WIDTH//2)*(1+sa2/(FOV/2)))
        sh=min(int(DIST_TO_PROJ/(dist+0.0001)*sz),HEIGHT*2); sw=sh
        draw_x=sx-sw//2; draw_y=HALF_HEIGHT-sh//2

        if kind=="pickup":
            # draw as colored square pickup
            p=item[1]
            col={"health":(220,30,30),"ammo_pistol":(220,200,30),"ammo_shells":(200,120,30),"shotgun":(100,100,200)}.get(p.kind,(200,200,200))
            pick_surf=pygame.Surface((sw,sh),pygame.SRCALPHA)
            pick_surf.fill((*col,180))
            pygame.draw.rect(pick_surf,(255,255,255),pick_surf.get_rect(),2)
            f=pygame.font.SysFont("monospace",max(8,sw//4),bold=True)
            lbl={"health":"HP","ammo_pistol":"AMO","ammo_shells":"SHL","shotgun":"GUN"}.get(p.kind,"?")
            t=f.render(lbl,True,WHITE)
            pick_surf.blit(t,(sw//2-t.get_width()//2,sh//2-t.get_height()//2))
            screen.blit(pick_surf,(draw_x,draw_y))
            continue

        if spr is None: continue
        scaled=pygame.transform.scale(spr,(sw,sh))
        fog=max(0.0,1.0-dist/MAX_DEPTH)
        tinted=scaled.copy()
        if kind=="zombie" and item[1].hit_flash>0:
            rs=pygame.Surface((sw,sh),pygame.SRCALPHA)
            rs.fill((255,0,0,160)); tinted.blit(rs,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        if kind=="zombie" and item[1].jumpscare and item[1].dist<2:
            rs=pygame.Surface((sw,sh),pygame.SRCALPHA)
            rs.fill((255,100,0,100)); tinted.blit(rs,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        dark=pygame.Surface((sw,sh),pygame.SRCALPHA)
        dark.fill((0,0,0,int((1-fog)*200))); tinted.blit(dark,(0,0))
        ray_w=max(1,WIDTH//NUM_RAYS)
        for col in range(sw):
            screen_x=draw_x+col
            if screen_x<0 or screen_x>=WIDTH: continue
            ray_idx=min(NUM_RAYS-1,screen_x//ray_w)
            if dist<z_buf[ray_idx]:
                screen.blit(tinted.subsurface((col,0,1,sh)),(screen_x,draw_y))

        # health bar for tank
        if kind=="zombie" and item[1].kind=="tank" and sw>20:
            z2=item[1]
            bw=sw; bh=6
            bx=draw_x; by=draw_y-10
            pygame.draw.rect(screen,(60,0,0),(bx,by,bw,bh))
            pygame.draw.rect(screen,(220,30,30),(bx,by,int(bw*(z2.hp/z2.max_hp)),bh))

# ─── PARTICLES ──────────────────────────────────────────────
def spawn_blood(px,py,count=8):
    parts=[]
    for _ in range(count):
        angle=random.uniform(0,2*math.pi)
        spd=random.uniform(0.5,2.5)
        parts.append(Particle(px,py,(random.randint(150,220),0,0),
            math.cos(angle)*spd,math.sin(angle)*spd,random.randint(20,45)))
    return parts

def draw_particles(screen,particles,player,z_buf):
    i=0
    while i<len(particles):
        p=particles[i]
        if not p.update(): particles.pop(i); continue
        dx=p.x-player.x; dy=p.y-player.y
        dist=math.sqrt(dx**2+dy**2)
        if dist<0.1: i+=1; continue
        sa2=math.atan2(dy,dx)-player.angle
        while sa2>math.pi:  sa2-=2*math.pi
        while sa2<-math.pi: sa2+=2*math.pi
        if abs(sa2)<FOV*0.75:
            sx=int((WIDTH//2)*(1+sa2/(FOV/2)))
            sy=int(HALF_HEIGHT+(-0.5/(dist+0.01))*DIST_TO_PROJ)
            sz=max(2,int(8/dist))
            ray_idx=min(NUM_RAYS-1,max(0,sx//(WIDTH//NUM_RAYS)))
            if dist<z_buf[ray_idx]:
                alpha=int(255*(p.life/p.max_life))
                col=(*p.color[:3],alpha)
                s=pygame.Surface((sz,sz),pygame.SRCALPHA); s.fill(col)
                screen.blit(s,(sx-sz//2,sy-sz//2))
        i+=1

# ─── MINIMAP ────────────────────────────────────────────────
MINI=6;MOX=8;MOY=8
def draw_minimap(screen,player,zombies,pickups,exit_pos):
    map_g=current_map
    surf=pygame.Surface((MAP_W*MINI,MAP_H*MINI),pygame.SRCALPHA)
    surf.fill((0,0,0,120)); screen.blit(surf,(MOX,MOY))
    for r in range(MAP_H):
        for c in range(MAP_W):
            v=map_g[r][c]
            col=(55,55,55) if v==0 else (20,200,20) if v==9 else (140,45,45)
            pygame.draw.rect(screen,col,(MOX+c*MINI,MOY+r*MINI,MINI-1,MINI-1))
    for p in pickups:
        if p.alive: pygame.draw.circle(screen,(220,220,0),(int(MOX+p.x*MINI),int(MOY+p.y*MINI)),2)
    for z in zombies:
        if z.alive:
            pygame.draw.circle(screen,z.dot_color,(int(MOX+z.x*MINI),int(MOY+z.y*MINI)),2)
    px2=int(MOX+player.x*MINI); py2=int(MOY+player.y*MINI)
    pygame.draw.circle(screen,(255,255,0),(px2,py2),3)
    pygame.draw.line(screen,(255,255,0),(px2,py2),(int(px2+math.cos(player.angle)*8),int(py2+math.sin(player.angle)*8)),2)

# ─── HUD ────────────────────────────────────────────────────
def draw_hud(screen,font,player,kills,total,level):
    panel=pygame.Surface((WIDTH,48),pygame.SRCALPHA)
    panel.fill((0,0,0,170)); screen.blit(panel,(0,HEIGHT-48))
    bw=140; filled=int(bw*(player.hp/player.max_hp))
    bc=(220,30,30) if player.hp>30 else (255,80,0)
    pygame.draw.rect(screen,(60,0,0),(10,HEIGHT-34,bw,14))
    pygame.draw.rect(screen,bc,(10,HEIGHT-34,filled,14))
    pygame.draw.rect(screen,(180,180,180),(10,HEIGHT-34,bw,14),1)
    screen.blit(font.render(f"HP {player.hp}",True,WHITE),(12,HEIGHT-33))
    # weapon + ammo
    w=WEAPONS[player.weapon]
    ammo=player.ammo[w["ammo_type"]]
    ammo_str="∞" if w["ammo_type"]=="none" else str(ammo)
    wt=font.render(f"{w['name']} [{ammo_str}]",True,YELLOW)
    screen.blit(wt,(WIDTH-wt.get_width()-10,HEIGHT-33))
    # kills + level
    kt=font.render(f"LVL{level+1}  KILLS {kills}/{total}",True,(200,100,100))
    screen.blit(kt,(WIDTH//2-kt.get_width()//2,HEIGHT-33))
    # crosshair
    cx,cy=WIDTH//2,HEIGHT//2
    pygame.draw.line(screen,(200,200,200),(cx-12,cy),(cx+12,cy),1)
    pygame.draw.line(screen,(200,200,200),(cx,cy-12),(cx,cy+12),1)
    pygame.draw.circle(screen,(200,200,200),(cx,cy),4,1)
    if player.damage_flash>0:
        alpha=int(140*(player.damage_flash/12))
        red=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        red.fill((200,0,0,alpha)); screen.blit(red,(0,0))

def draw_overlay(screen,font_big,font,text,sub,color):
    ov=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
    ov.fill((0,0,0,190)); screen.blit(ov,(0,0))
    t=font_big.render(text,True,color)
    screen.blit(t,(WIDTH//2-t.get_width()//2,HEIGHT//2-60))
    s=font.render(sub,True,WHITE)
    screen.blit(s,(WIDTH//2-s.get_width()//2,HEIGHT//2+20))

def draw_level_banner(screen,font_big,font,level,alpha):
    ov=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
    ov.fill((0,0,0,min(180,alpha))); screen.blit(ov,(0,0))
    t=font_big.render(f"LEVEL {level+1}",True,(220,180,30))
    t.set_alpha(min(255,alpha))
    screen.blit(t,(WIDTH//2-t.get_width()//2,HEIGHT//2-40))
    sub=["ABANDONED HALL","THE MAZE","FINAL STAND"][level]
    s=font.render(sub,True,WHITE); s.set_alpha(min(255,alpha))
    screen.blit(s,(WIDTH//2-s.get_width()//2,HEIGHT//2+20))

# ─── LEVEL SETUP ────────────────────────────────────────────
def setup_level(level):
    global current_map
    current_map=MAPS[level]
    map_g=current_map
    spawns=LEVEL_SPAWNS[level]
    types=LEVEL_ZOMBIE_TYPES[level]
    sprites={"normal":make_zombie_sprite(64,"normal"),
             "fast":make_zombie_sprite(64,"fast"),
             "tank":make_zombie_sprite(96,"tank")}
    zombies=[Zombie(x,y,sprites[t],t) for (x,y),t in zip(spawns,types)]

    # find exit tile (9)
    exit_pos=None
    for r in range(MAP_H):
        for c in range(MAP_W):
            if map_g[r][c]==9: exit_pos=(c+0.5,r+0.5)

    # spawn pickups
    pickup_spots=[]
    for r in range(1,MAP_H-1):
        for c in range(1,MAP_W-1):
            if map_g[r][c]==0: pickup_spots.append((c+0.5,r+0.5))
    random.shuffle(pickup_spots)
    pickups=[]
    kinds=["health","ammo_pistol","ammo_shells"] + (["shotgun"] if level==1 else [])
    for i,kind in enumerate(kinds):
        if i<len(pickup_spots): pickups.append(Pickup(*pickup_spots[i],kind))

    return zombies,pickups,exit_pos

# ─── MAIN ───────────────────────────────────────────────────
def main():
    global wall_arr,floor_arr,ceil_arr,current_map
    pygame.init()
    screen=pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption("PIXEL DOOM")
    clock=pygame.time.Clock()
    font=pygame.font.SysFont("monospace",13,bold=True)
    font_big=pygame.font.SysFont("monospace",48,bold=True)

    wtex=make_brick_texture(); ftex=make_floor_texture(); ctex=make_ceil_texture()
    wall_arr=sa.array3d(wtex).astype(np.float32)
    floor_arr=sa.array3d(ftex).astype(np.float32)
    ceil_arr=sa.array3d(ctex).astype(np.float32)
    vign=make_vignette(WIDTH,HEIGHT)
    exit_spr=make_exit_sprite()

    level=0
    player=Player()
    player.x,player.y=1.5,1.5
    flicker=Flicker()
    touch=TouchControls()
    zombies,pickups,exit_pos=setup_level(level)
    total_zombies=len(zombies)
    particles=[]

    muzzle=0; shoot_cd=0; state="banner"
    banner_alpha=300; flick=1.0
    knife_swing=0

    running=True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                # weapon swap
                if event.key==pygame.K_q and state=="play":
                    player.weapon_idx=(player.weapon_idx+1)%len(player.weapons)
                if state=="play":
                    if event.key==pygame.K_SPACE and shoot_cd<=0:
                        w=WEAPONS[player.weapon]
                        at=w["ammo_type"]
                        if at=="none" or player.ammo[at]>0:
                            muzzle=6; shoot_cd=w["cooldown"]
                            if at!="none": player.ammo[at]-=1
                            knife_swing=1 if player.weapon=="knife" else 0
                            # hit detection
                            pellets=w.get("pellets",1)
                            for _ in range(pellets):
                                spread=random.uniform(-w["spread"],w["spread"])
                                for z in zombies:
                                    if not z.alive: continue
                                    dx=z.x-player.x; dy=z.y-player.y
                                    dist=math.sqrt(dx**2+dy**2)
                                    if dist>w["range"]: continue
                                    ang=math.atan2(dy,dx)-player.angle+spread
                                    while ang>math.pi:  ang-=2*math.pi
                                    while ang<-math.pi: ang+=2*math.pi
                                    if abs(ang)<0.18:
                                        killed=z.take_hit(w["damage"])
                                        particles+=spawn_blood(z.x,z.y,12 if killed else 6)
                                        break
                elif state in ("dead","win_game"):
                    if event.key==pygame.K_r: main(); return

            # touch events
            was_shoot=touch.pressed.get("shoot",False)
            was_swap=touch.pressed.get("swap",False)
            if event.type in (pygame.FINGERDOWN,pygame.MOUSEBUTTONDOWN):
                touch.handle_event(event)
                if touch.pressed.get("shoot") and not was_shoot and state=="play":
                    if shoot_cd<=0:
                        w=WEAPONS[player.weapon]; at=w["ammo_type"]
                        if at=="none" or player.ammo[at]>0:
                            muzzle=6; shoot_cd=w["cooldown"]
                            if at!="none": player.ammo[at]-=1
                            knife_swing=1 if player.weapon=="knife" else 0
                            pellets=w.get("pellets",1)
                            for _ in range(pellets):
                                spread=random.uniform(-w["spread"],w["spread"])
                                for z in zombies:
                                    if not z.alive: continue
                                    dx=z.x-player.x; dy=z.y-player.y
                                    dist=math.sqrt(dx**2+dy**2)
                                    if dist>w["range"]: continue
                                    ang=math.atan2(dy,dx)-player.angle+spread
                                    while ang>math.pi:  ang-=2*math.pi
                                    while ang<-math.pi: ang+=2*math.pi
                                    if abs(ang)<0.18:
                                        killed=z.take_hit(w["damage"])
                                        particles+=spawn_blood(z.x,z.y,12 if killed else 6)
                                        break
                if touch.pressed.get("swap") and not was_swap and state=="play":
                    player.weapon_idx=(player.weapon_idx+1)%len(player.weapons)
                if state in ("dead","win_game") and touch.pressed.get("shoot"):
                    main(); return
            else:
                touch.handle_event(event)

        if muzzle>0: muzzle-=1
        if shoot_cd>0: shoot_cd-=1

        if state=="banner":
            banner_alpha-=3
            if banner_alpha<=0: state="play"

        if state=="play":
            keys=pygame.key.get_pressed()
            player.move(keys,touch)
            flick=flicker.update()

            for p in pickups:
                if not p.alive: continue
                p.update()
                dist=math.sqrt((p.x-player.x)**2+(p.y-player.y)**2)
                if dist<0.7:
                    if p.kind=="health" and player.hp<player.max_hp:
                        player.hp=min(player.max_hp,player.hp+30); p.alive=False
                    elif p.kind=="ammo_pistol":
                        player.ammo["pistol"]+=15; p.alive=False
                    elif p.kind=="ammo_shells":
                        player.ammo["shells"]+=6; p.alive=False
                    elif p.kind=="shotgun":
                        if "shotgun" not in player.weapons:
                            player.weapons.insert(1,"shotgun")
                            player.ammo["shells"]=8
                        p.alive=False

            for z in zombies:
                z.update(player,MAP_H and current_map)
                if z.alive and z.dist<z.attack_range and z.attack_cd<=0:
                    player.hp=max(0,player.hp-z.damage)
                    player.damage_flash=12; z.attack_cd=60

            # check exit
            kills=sum(1 for z in zombies if not z.alive)
            if exit_pos:
                edist=math.sqrt((exit_pos[0]-player.x)**2+(exit_pos[1]-player.y)**2)
                if edist<1.0 and kills==total_zombies:
                    level+=1
                    if level>=len(MAPS): state="win_game"
                    else:
                        player.x,player.y=1.5,1.5; player.angle=0
                        zombies,pickups,exit_pos=setup_level(level)
                        total_zombies=len(zombies)
                        particles=[]; state="banner"; banner_alpha=300

            if player.hp<=0: state="dead"

        # ── DRAW ──
        screen_arr=sa.array3d(screen); screen_arr[:,:,:]=(8,6,6)
        draw_floor_ceiling(screen_arr,player,flick)
        z_buf=cast_rays(screen_arr,player,flick)
        sa.blit_array(screen,screen_arr)

        kills=sum(1 for z in zombies if not z.alive)
        draw_sprites(screen,player,zombies,pickups,exit_spr,exit_pos,z_buf)
        draw_particles(screen,particles,player,z_buf)
        screen.blit(vign,(0,0))
        draw_gun(screen,player.weapon,bob=int(player.bob),flash=muzzle>0 and player.weapon!="knife",swing=knife_swing)
        draw_minimap(screen,player,zombies,pickups,exit_pos)
        draw_hud(screen,font,player,kills,total_zombies,level)
        screen.blit(font.render(f"FPS {int(clock.get_fps())}",True,(70,70,70)),(WIDTH-60,8))
        touch.draw(screen,font)

        if state=="banner": draw_level_banner(screen,font_big,font,level,banner_alpha)
        elif state=="dead": draw_overlay(screen,font_big,font,"YOU DIED","Tap SHOOT or R to restart",(220,30,30))
        elif state=="win_game": draw_overlay(screen,font_big,font,"YOU WIN!","Tap SHOOT or R to play again",(50,220,80))

        pygame.display.flip()
    pygame.quit()

if __name__=="__main__":
    main()