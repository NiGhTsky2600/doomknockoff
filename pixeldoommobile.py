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
GREEN  = (50, 200, 80)
YELLOW = (240,210, 50)
RED    = (220, 50, 50)
BLACK  = (0,0,0)

MAP = [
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
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]
MAP_W = len(MAP[0])
MAP_H = len(MAP)

wall_arr  = None
floor_arr = None
ceil_arr  = None

# ─── TOUCH CONTROLS ─────────────────────────────────────────
class TouchControls:
    def __init__(self):
        # Button sizes
        self.btn = 55          # dpad button size
        self.pad = 10          # padding from edge
        gap = self.btn

        # D-PAD (bottom left)
        lx = self.pad
        ly = HEIGHT - self.btn*3 - self.pad
        self.btns = {
            "up":     pygame.Rect(lx+gap,       ly,          self.btn, self.btn),
            "down":   pygame.Rect(lx+gap,       ly+gap*2,    self.btn, self.btn),
            "left":   pygame.Rect(lx,           ly+gap,      self.btn, self.btn),
            "right":  pygame.Rect(lx+gap*2,     ly+gap,      self.btn, self.btn),
            # Turn buttons (above dpad)
            "turn_l": pygame.Rect(lx,           ly-gap-5,    self.btn, self.btn),
            "turn_r": pygame.Rect(lx+gap*2,     ly-gap-5,    self.btn, self.btn),
            # SHOOT (bottom right)
            "shoot":  pygame.Rect(WIDTH-self.btn*2-self.pad, HEIGHT-self.btn-self.pad, self.btn*2, self.btn),
        }
        # active touches per button
        self.pressed = {k: False for k in self.btns}
        # track finger -> button mapping
        self.finger_map = {}

    def handle_event(self, event):
        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            fx = int(event.x * WIDTH)
            fy = int(event.y * HEIGHT)
            fid = event.finger_id
            for name, rect in self.btns.items():
                if rect.collidepoint(fx, fy):
                    self.pressed[name] = True
                    self.finger_map[fid] = name
                    break
        elif event.type == pygame.FINGERUP:
            fid = event.finger_id
            if fid in self.finger_map:
                self.pressed[self.finger_map[fid]] = False
                del self.finger_map[fid]

        # also handle mouse clicks (for PC testing)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for name, rect in self.btns.items():
                if rect.collidepoint(mx, my):
                    self.pressed[name] = True
        elif event.type == pygame.MOUSEBUTTONUP:
            for name in self.pressed:
                self.pressed[name] = False

    def draw(self, screen, font):
        labels = {
            "up": "↑", "down": "↓", "left": "←", "right": "→",
            "turn_l": "◀", "turn_r": "▶", "shoot": "SHOOT"
        }
        for name, rect in self.btns.items():
            pressed = self.pressed[name]
            # background
            col_bg  = (180, 30, 30, 200) if name=="shoot" else (40, 40, 40, 180)
            col_brd = (255, 80, 80)       if name=="shoot" else (120,120,120)
            if pressed:
                col_bg = (220, 60, 60, 230) if name=="shoot" else (80, 80, 80, 220)

            surf = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            surf.fill(col_bg)
            screen.blit(surf, rect.topleft)
            pygame.draw.rect(screen, col_brd, rect, 2, border_radius=8)

            # label
            lbl = font.render(labels[name], True, WHITE)
            lx = rect.x + rect.w//2 - lbl.get_width()//2
            ly = rect.y + rect.h//2 - lbl.get_height()//2
            screen.blit(lbl, (lx, ly))

# ─── TEXTURES ───────────────────────────────────────────────
def make_brick_texture():
    random.seed(1)
    tex = pygame.Surface((TEX_SIZE, TEX_SIZE))
    bh,bw = 8,16
    mortar = (50,40,35)
    bricks = [(120,60,50),(100,50,40),(130,65,55),(110,55,45)]
    for y in range(TEX_SIZE):
        row=y//bh; off=(bw//2) if row%2==1 else 0
        for x in range(TEX_SIZE):
            if y%bh==0 or y%bh==bh-1 or (x+off)%bw==0 or (x+off)%bw==1:
                tex.set_at((x,y), mortar)
            else:
                seed=((x+off)//bw*7+row*13)%len(bricks)
                base=bricks[seed]; n=random.randint(-12,12)
                tex.set_at((x,y), tuple(max(0,min(255,c+n)) for c in base))
    return tex

def make_floor_texture():
    random.seed(2)
    tex = pygame.Surface((TEX_SIZE, TEX_SIZE))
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
    random.seed(3)
    tex = pygame.Surface((TEX_SIZE, TEX_SIZE))
    for y in range(TEX_SIZE):
        for x in range(TEX_SIZE):
            b=random.randint(14,26); tex.set_at((x,y),(b,b,b+6))
    return tex

def make_zombie_sprite(size=64):
    surf = pygame.Surface((size,size), pygame.SRCALPHA)
    s = size//16
    def px(c,r,col,w=1,h=1): pygame.draw.rect(surf,col,(c*s,r*s,s*w,s*h))
    px(5,6,(60,90,55),6,5);   px(5,2,(100,130,90),6,4)
    px(6,3,(220,20,20));      px(9,3,(220,20,20))
    px(6,5,(160,10,10),4,1);  px(3,6,(55,85,50),2,4)
    px(11,6,(55,85,50),2,4);  px(5,11,(40,60,80),2,4)
    px(9,11,(40,60,80),2,4);  px(3,4,(80,110,75),2,2)
    px(11,4,(80,110,75),2,2); px(7,5,(180,10,10),1,2)
    return surf

def make_vignette(w,h):
    surf=pygame.Surface((w,h),pygame.SRCALPHA)
    cx,cy=w//2,h//2; mr=math.sqrt(cx**2+cy**2)
    for y in range(0,h,4):
        for x in range(0,w,4):
            a=min(255,int(180*((math.sqrt((x-cx)**2+(y-cy)**2)/mr)**2)))
            pygame.draw.rect(surf,(0,0,0,a),(x,y,4,4))
    return surf

# ─── GUN SPRITE ─────────────────────────────────────────────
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
def draw_gun(screen, bob=0, flash=False):
    gx=WIDTH//2-4*GUN_PX; gy=HEIGHT-9*GUN_PX-20+bob
    for col,row,color in GUN_DATA:
        pygame.draw.rect(screen,color,(gx+col*GUN_PX,gy+row*GUN_PX,GUN_PX,GUN_PX))
    if flash:
        fx=gx+4*GUN_PX+GUN_PX//2; fy=gy-GUN_PX
        for r,c in [(12,(255,220,80)),(8,(255,160,40)),(4,(255,255,180))]:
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
    def __init__(self,x,y,sprite):
        self.x=x; self.y=y; self.sprite=sprite
        self.hp=3; self.speed=0.008; self.alive=True
        self.hit_flash=0; self.angle=0.0; self.dist=0.0
    def update(self,player,map_grid):
        if not self.alive: return
        dx=player.x-self.x; dy=player.y-self.y
        self.dist=math.sqrt(dx**2+dy**2)
        if self.dist<0.0001: return
        self.angle=math.atan2(dy,dx)
        if self.dist>0.6:
            nx=self.x+math.cos(self.angle)*self.speed
            ny=self.y+math.sin(self.angle)*self.speed
            mx,my=int(nx),int(ny)
            if 0<=mx<MAP_W and 0<=my<MAP_H and not map_grid[my][mx]:
                self.x=nx; self.y=ny
        if self.hit_flash>0: self.hit_flash-=1
    def take_hit(self):
        self.hp-=1; self.hit_flash=8
        if self.hp<=0: self.alive=False

# ─── PLAYER ─────────────────────────────────────────────────
class Player:
    def __init__(self):
        self.x=1.5; self.y=1.5; self.angle=0.0
        self.hp=100; self.ammo=30
        self.bob=0.0; self.bob_dir=1; self.moving=False; self.damage_flash=0
    def move(self, keys, touch):
        sin_a=math.sin(self.angle); cos_a=math.cos(self.angle)
        dx=dy=0; self.moving=False

        # keyboard
        fwd  = keys[pygame.K_w] or keys[pygame.K_UP]
        back = keys[pygame.K_s] or keys[pygame.K_DOWN]
        sl   = keys[pygame.K_a]
        sr   = keys[pygame.K_d]
        tl   = keys[pygame.K_LEFT]
        tr   = keys[pygame.K_RIGHT]

        # touch overlay
        fwd  = fwd  or touch.pressed["up"]
        back = back or touch.pressed["down"]
        sl   = sl   or touch.pressed["left"]
        sr   = sr   or touch.pressed["right"]
        tl   = tl   or touch.pressed["turn_l"]
        tr   = tr   or touch.pressed["turn_r"]

        if fwd:  dx+=cos_a*MOVE_SPEED; dy+=sin_a*MOVE_SPEED; self.moving=True
        if back: dx-=cos_a*MOVE_SPEED; dy-=sin_a*MOVE_SPEED; self.moving=True
        if sl:   dx+=sin_a*MOVE_SPEED; dy-=cos_a*MOVE_SPEED; self.moving=True
        if sr:   dx-=sin_a*MOVE_SPEED; dy+=cos_a*MOVE_SPEED; self.moving=True
        if tl:   self.angle-=ROT_SPEED
        if tr:   self.angle+=ROT_SPEED

        m=0.2
        if dx:
            nx=self.x+dx+(m if dx>0 else -m)
            if 0<=int(nx)<MAP_W and not MAP[int(self.y)][int(nx)]: self.x+=dx
        if dy:
            ny=self.y+dy+(m if dy>0 else -m)
            if 0<=int(ny)<MAP_H and not MAP[int(ny)][int(self.x)]: self.y+=dy

        self.angle%=2*math.pi
        if self.moving:
            self.bob+=0.15*self.bob_dir
            if abs(self.bob)>5: self.bob_dir*=-1
        else: self.bob*=0.85
        if self.damage_flash>0: self.damage_flash-=1

# ─── FLOOR/CEILING ──────────────────────────────────────────
def draw_floor_ceiling(screen_arr, player, flick):
    pa=player.angle
    rx0=math.cos(pa-FOV/2); ry0=math.sin(pa-FOV/2)
    rx1=math.cos(pa+FOV/2); ry1=math.sin(pa+FOV/2)
    ys=np.arange(HALF_HEIGHT, HEIGHT, dtype=np.float32)
    row_dist=(HEIGHT*0.5)/(ys-HALF_HEIGHT+0.0001)
    fsx=row_dist*(rx1-rx0)/WIDTH
    fsy=row_dist*(ry1-ry0)/WIDTH
    xs=np.arange(WIDTH, dtype=np.float32)
    for i,y in enumerate(range(HALF_HEIGHT, HEIGHT)):
        rd=row_dist[i]
        fog=max(0.0, 1.0-rd/6.0)*flick
        if fog<=0: continue
        fx=player.x+rd*rx0+fsx[i]*xs
        fy=player.y+rd*ry0+fsy[i]*xs
        tx=(fx*TEX_SIZE).astype(np.int32)%TEX_SIZE
        ty=(fy*TEX_SIZE).astype(np.int32)%TEX_SIZE
        fc=floor_arr[tx,ty]
        screen_arr[:,y]=(fc*fog).astype(np.uint8)
        cy2=HEIGHT-y-1
        if 0<=cy2<HEIGHT:
            cc=ceil_arr[tx,ty]
            screen_arr[:,cy2]=(cc*fog*0.55).astype(np.uint8)

# ─── RAYCASTING ─────────────────────────────────────────────
def cast_rays(screen_arr, player, flick):
    z_buf=np.full(NUM_RAYS, MAX_DEPTH, dtype=np.float32)
    for ray in range(NUM_RAYS):
        angle=player.angle-FOV/2+ray*DELTA_ANGLE
        sin_a=math.sin(angle); cos_a=math.cos(angle)
        for d in range(1, MAX_DEPTH*10):
            df=d*0.05
            tx=player.x+cos_a*df; ty=player.y+sin_a*df
            mx=int(tx); my=int(ty)
            if 0<=mx<MAP_W and 0<=my<MAP_H and MAP[my][mx]:
                df*=math.cos(player.angle-angle)
                z_buf[ray]=df
                wh=min(int(DIST_TO_PROJ/(df+0.0001)), HEIGHT)
                side=0.65 if abs(sin_a)>abs(cos_a) else 1.0
                texx=int((tx if abs(sin_a)>abs(cos_a) else ty)*TEX_SIZE)%TEX_SIZE
                fog=max(0.0,1.0-df/MAX_DEPTH)*flick*side
                tex_col=wall_arr[texx,:,:].astype(np.float32)
                indices=np.linspace(0,TEX_SIZE-1,wh).astype(np.int32)
                col_pixels=(tex_col[indices]*fog).clip(0,255).astype(np.uint8)
                y_start=max(HALF_HEIGHT-wh//2,0)
                y_end=min(HALF_HEIGHT+wh//2,HEIGHT)
                offset=y_start-(HALF_HEIGHT-wh//2)
                seg=col_pixels[offset:offset+(y_end-y_start)]
                x_start=ray*SCALE; x_end=min(x_start+SCALE,WIDTH)
                for xp in range(x_start,x_end):
                    screen_arr[xp,y_start:y_end]=seg
                break
    return z_buf

# ─── SPRITES ────────────────────────────────────────────────
def draw_sprites(screen, player, zombies, z_buf):
    alive=[z for z in zombies if z.alive]
    alive.sort(key=lambda z: z.dist, reverse=True)
    for z in alive:
        dx=z.x-player.x; dy=z.y-player.y; dist=max(z.dist,0.1)
        sa2=math.atan2(dy,dx)-player.angle
        while sa2>math.pi:  sa2-=2*math.pi
        while sa2<-math.pi: sa2+=2*math.pi
        if abs(sa2)>FOV*0.75: continue
        sx=int((WIDTH//2)*(1+sa2/(FOV/2)))
        sh=min(int(DIST_TO_PROJ/(dist+0.0001)),HEIGHT*2); sw=sh
        draw_x=sx-sw//2; draw_y=HALF_HEIGHT-sh//2
        scaled=pygame.transform.scale(z.sprite,(sw,sh))
        fog=max(0.0,1.0-dist/MAX_DEPTH)
        tinted=scaled.copy()
        if z.hit_flash>0:
            rs=pygame.Surface((sw,sh),pygame.SRCALPHA)
            rs.fill((255,0,0,160)); tinted.blit(rs,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        dark=pygame.Surface((sw,sh),pygame.SRCALPHA)
        dark.fill((0,0,0,int((1-fog)*200))); tinted.blit(dark,(0,0))
        ray_w=max(1,WIDTH//NUM_RAYS)
        for col in range(sw):
            screen_x=draw_x+col
            if screen_x<0 or screen_x>=WIDTH: continue
            ray_idx=min(NUM_RAYS-1,screen_x//ray_w)
            if dist<z_buf[ray_idx]:
                screen.blit(tinted.subsurface((col,0,1,sh)),(screen_x,draw_y))

# ─── MINIMAP ────────────────────────────────────────────────
MINI=6; MOX=8; MOY=8
def draw_minimap(screen, player, zombies):
    surf=pygame.Surface((MAP_W*MINI,MAP_H*MINI),pygame.SRCALPHA)
    surf.fill((0,0,0,120)); screen.blit(surf,(MOX,MOY))
    for r in range(MAP_H):
        for c in range(MAP_W):
            col=(55,55,55) if MAP[r][c]==0 else (140,45,45)
            pygame.draw.rect(screen,col,(MOX+c*MINI,MOY+r*MINI,MINI-1,MINI-1))
    for z in zombies:
        if z.alive:
            pygame.draw.circle(screen,(0,200,50),(int(MOX+z.x*MINI),int(MOY+z.y*MINI)),2)
    px2=int(MOX+player.x*MINI); py2=int(MOY+player.y*MINI)
    pygame.draw.circle(screen,(255,255,0),(px2,py2),3)
    pygame.draw.line(screen,(255,255,0),(px2,py2),
        (int(px2+math.cos(player.angle)*8),int(py2+math.sin(player.angle)*8)),2)

# ─── HUD ────────────────────────────────────────────────────
def draw_hud(screen, font, player, kills, total):
    panel=pygame.Surface((WIDTH,45),pygame.SRCALPHA)
    panel.fill((0,0,0,170)); screen.blit(panel,(0,HEIGHT-45))
    bw=150; filled=int(bw*(player.hp/100))
    bc=(220,30,30) if player.hp>30 else (255,80,0)
    pygame.draw.rect(screen,(60,0,0),(10,HEIGHT-32,bw,16))
    pygame.draw.rect(screen,bc,(10,HEIGHT-32,filled,16))
    pygame.draw.rect(screen,(180,180,180),(10,HEIGHT-32,bw,16),1)
    screen.blit(font.render(f"HP {player.hp}%",True,WHITE),(12,HEIGHT-31))
    at=font.render(f"AMMO {player.ammo}",True,YELLOW)
    screen.blit(at,(WIDTH-at.get_width()-10,HEIGHT-31))
    kt=font.render(f"KILLS {kills}/{total}",True,(200,100,100))
    screen.blit(kt,(WIDTH//2-kt.get_width()//2,HEIGHT-31))
    # crosshair
    cx,cy=WIDTH//2,HEIGHT//2
    pygame.draw.line(screen,(200,200,200),(cx-12,cy),(cx+12,cy),1)
    pygame.draw.line(screen,(200,200,200),(cx,cy-12),(cx,cy+12),1)
    pygame.draw.circle(screen,(200,200,200),(cx,cy),4,1)
    if player.damage_flash>0:
        alpha=int(120*(player.damage_flash/12))
        red=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        red.fill((200,0,0,alpha)); screen.blit(red,(0,0))

def draw_overlay(screen,font_big,font,text,sub,color):
    ov=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
    ov.fill((0,0,0,180)); screen.blit(ov,(0,0))
    t=font_big.render(text,True,color)
    screen.blit(t,(WIDTH//2-t.get_width()//2,HEIGHT//2-60))
    screen.blit(font.render(sub,True,WHITE),(WIDTH//2-font.size(sub)[0]//2,HEIGHT//2+20))

# ─── MAIN ───────────────────────────────────────────────────
def main():
    global wall_arr, floor_arr, ceil_arr
    pygame.init()
    screen=pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption("PIXEL DOOM")
    clock=pygame.time.Clock()
    font=pygame.font.SysFont("monospace",13,bold=True)
    font_big=pygame.font.SysFont("monospace",52,bold=True)

    wtex=make_brick_texture(); ftex=make_floor_texture(); ctex=make_ceil_texture()
    wall_arr  = sa.array3d(wtex).astype(np.float32)
    floor_arr = sa.array3d(ftex).astype(np.float32)
    ceil_arr  = sa.array3d(ctex).astype(np.float32)

    vign=make_vignette(WIDTH,HEIGHT)
    zspr=make_zombie_sprite(64)
    player=Player()
    flicker=Flicker()
    touch=TouchControls()

    spawn_points=[(13.5,1.5),(13.5,5.5),(13.5,9.5),(1.5,13.5),
                  (7.5,7.5),(9.5,13.5),(5.5,13.5),(13.5,13.5)]
    zombies=[Zombie(x,y,zspr) for x,y in spawn_points]
    total_zombies=len(zombies)

    muzzle=0; shoot_cd=0; state="play"; flick=1.0

    running=True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                if state=="play":
                    if event.key==pygame.K_SPACE and shoot_cd<=0 and player.ammo>0:
                        muzzle=6; shoot_cd=18; player.ammo-=1
                        best=None; best_dist=999
                        for z in zombies:
                            if not z.alive: continue
                            dx=z.x-player.x; dy=z.y-player.y
                            dist=math.sqrt(dx**2+dy**2)
                            if dist>8: continue
                            ang=math.atan2(dy,dx)-player.angle
                            while ang>math.pi:  ang-=2*math.pi
                            while ang<-math.pi: ang+=2*math.pi
                            if abs(ang)<0.18 and dist<best_dist: best=z; best_dist=dist
                        if best: best.take_hit()
                elif state in ("dead","win"):
                    if event.key==pygame.K_r: main(); return

            # touch shoot
            if event.type in (pygame.FINGERDOWN, pygame.MOUSEBUTTONDOWN):
                was_shooting = touch.pressed.get("shoot", False)
                touch.handle_event(event)
                if touch.pressed.get("shoot") and not was_shooting:
                    if state=="play" and shoot_cd<=0 and player.ammo>0:
                        muzzle=6; shoot_cd=18; player.ammo-=1
                        best=None; best_dist=999
                        for z in zombies:
                            if not z.alive: continue
                            dx=z.x-player.x; dy=z.y-player.y
                            dist=math.sqrt(dx**2+dy**2)
                            if dist>8: continue
                            ang=math.atan2(dy,dx)-player.angle
                            while ang>math.pi:  ang-=2*math.pi
                            while ang<-math.pi: ang+=2*math.pi
                            if abs(ang)<0.18 and dist<best_dist: best=z; best_dist=dist
                        if best: best.take_hit()
                if state in ("dead","win") and touch.pressed.get("shoot"):
                    main(); return
            else:
                touch.handle_event(event)

        if muzzle>0: muzzle-=1
        if shoot_cd>0: shoot_cd-=1

        if state=="play":
            keys=pygame.key.get_pressed()
            player.move(keys, touch)
            flick=flicker.update()
            for z in zombies:
                z.update(player,MAP)
                if z.alive and z.dist<0.65:
                    if random.random()<0.015:
                        player.hp=max(0,player.hp-8); player.damage_flash=12
            kills=sum(1 for z in zombies if not z.alive)
            if player.hp<=0: state="dead"
            if kills==total_zombies: state="win"

        # ── DRAW ──
        screen_arr=sa.array3d(screen)
        screen_arr[:,:]=( 8,6,6)
        draw_floor_ceiling(screen_arr, player, flick)
        z_buf=cast_rays(screen_arr, player, flick)
        sa.blit_array(screen, screen_arr)

        draw_sprites(screen, player, zombies, z_buf)
        screen.blit(vign,(0,0))
        draw_gun(screen, bob=int(player.bob), flash=muzzle>0)
        draw_minimap(screen, player, zombies)
        kills=sum(1 for z in zombies if not z.alive)
        draw_hud(screen, font, player, kills, total_zombies)
        screen.blit(font.render(f"FPS {int(clock.get_fps())}",True,(70,70,70)),(WIDTH-60,8))

        # draw touch controls ON TOP
        touch.draw(screen, font)

        if state=="dead":
            draw_overlay(screen,font_big,font,"YOU DIED","Tap SHOOT to restart",(220,30,30))
        elif state=="win":
            draw_overlay(screen,font_big,font,"YOU WIN!","Tap SHOOT to play again",(50,220,80))

        pygame.display.flip()
    pygame.quit()

if __name__=="__main__":
    main()