# 🔥 ANIME LEGENDS: RETRO RPG – COMPLETE SINGLE FILE 🔥
import pygame, random, sys, json, os, time

pygame.init()
WIDTH, HEIGHT = 640, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Anime Legends: Retro RPG")
clock = pygame.time.Clock()

# ----------------- FONTS -----------------
font = pygame.font.SysFont("courier",16)
big = pygame.font.SysFont("courier",28)
huge = pygame.font.SysFont("courier",44)

# ----------------- COLORS -----------------
BLACK=(0,0,0); WHITE=(255,255,255)
RED=(200,0,0); GREEN=(0,200,0)
BLUE=(0,120,255); YELLOW=(255,255,0)
PURPLE=(160,0,160); ORANGE=(255,140,0)

# ----------------- SPRITES -----------------
def sprite(c,w=32,h=32):
    s=pygame.Surface((w,h)); s.fill(c); return s

boy_img = sprite(BLUE)
girl_img = sprite(PURPLE)
enemy_img = sprite(RED)
boss_img = sprite((120,0,120),64,64)
fireball_img = sprite(ORANGE,10,10)

# ----------------- SAVE SYSTEM -----------------
SAVE_FILE="save.json"
def save_game():
    with open(SAVE_FILE,"w") as f:
        json.dump({
            "level":level,"exp":exp,"gold":gold,
            "atk":atk,"armor":armor,
            "max_hp":max_hp,"max_mp":max_mp,
            "weapon":weapon,"kills":kills
        },f)

def load_game():
    global level,exp,gold,atk,armor,max_hp,max_mp,hp,mp,weapon,kills
    if os.path.exists(SAVE_FILE):
        d=json.load(open(SAVE_FILE))
        level=d["level"]; exp=d["exp"]; gold=d["gold"]
        atk=d["atk"]; armor=d["armor"]; weapon=d["weapon"]
        max_hp=d["max_hp"]; max_mp=d["max_mp"]
        hp=max_hp; mp=max_mp; kills=d["kills"]

# ----------------- PLAYER -----------------
player = pygame.Rect(300,220,32,32)
player_img = boy_img
hp,max_hp = 120,120
mp,max_mp = 40,40
atk = 6
armor = 0
level = 1
exp = 0
gold = 100
speed = 4
weapon = "Rusty Sword"

# ----------------- GAME STATE -----------------
zone="INTRO"
fireballs=[]
screen_shake=0
inventory=["Potion"]
quest="Defeat 5 enemies"
kills=0
show_quests=False
show_dialog=False
dialogue=[]

enemy = pygame.Rect(100,100,32,32)
enemy_hp=40
boss = pygame.Rect(420,240,64,64)
boss_hp=350
boss_phase=1

# ----------------- MUSIC -----------------
def play_music(file,vol=0.6):
    try:
        pygame.mixer.music.load(file)
        pygame.mixer.music.set_volume(vol)
        pygame.mixer.music.play(-1)
    except:
        print("Failed to load music:", file)

# Start intro music
play_music("intro_music.ogg")

# ----------------- DIALOGUE -----------------
def say(lines):
    global dialogue, show_dialog
    dialogue=lines.copy()
    show_dialog=True

# ----------------- CUTSCENE -----------------
def cutscene(lines):
    for line in lines:
        say([line])
        waiting=True
        while waiting:
            clock.tick(60)
            for e in pygame.event.get():
                if e.type==pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type==pygame.KEYDOWN and e.key==pygame.K_SPACE:
                    waiting=False
            screen.fill(BLACK)
            if dialogue:
                pygame.draw.rect(screen,BLACK,(20,350,600,100))
                pygame.draw.rect(screen,WHITE,(20,350,600,100),2)
                screen.blit(font.render(dialogue[0],True,WHITE),(40,380))
                screen.blit(font.render("SPACE",True,YELLOW),(520,420))
            pygame.display.flip()
        dialogue.clear()

# ----------------- INTRO -----------------
flash=0
while zone=="INTRO":
    screen.fill(BLACK)
    title = huge.render("ANIME LEGENDS RPG",True,YELLOW)
    title = pygame.transform.rotate(title,flash%8-4)
    screen.blit(title,(110,180))
    screen.blit(font.render("Press ENTER",True,WHITE),(260,300))
    pygame.display.flip()
    flash+=1
    for e in pygame.event.get():
        if e.type==pygame.QUIT: sys.exit()
        if e.type==pygame.KEYDOWN and e.key==pygame.K_RETURN:
            pygame.mixer.music.stop()
            zone="GENDER"

# ----------------- CHARACTER SELECT -----------------
while zone=="GENDER":
    screen.fill(BLACK)
    screen.blit(big.render("Choose Your Hero",True,YELLOW),(180,140))
    screen.blit(font.render("1 - Boy (Balanced)",True,WHITE),(220,220))
    screen.blit(font.render("2 - Girl (Magic Boost)",True,WHITE),(220,260))
    pygame.display.flip()
    for e in pygame.event.get():
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_1:
                player_img=boy_img; zone="TOWN"
            if e.key==pygame.K_2:
                player_img=girl_img; mp+=10; max_mp+=10; zone="TOWN"

# Load saved data
load_game()

# ----------------- MAIN LOOP -----------------
running=True
while running:
    clock.tick(60)
    screen.fill(BLACK)
    keys=pygame.key.get_pressed()

    # ----------------- MOVE -----------------
    player.x+=(keys[pygame.K_RIGHT]-keys[pygame.K_LEFT])*speed
    player.y+=(keys[pygame.K_DOWN]-keys[pygame.K_UP])*speed

    # ----------------- FIREBALL -----------------
    if keys[pygame.K_f] and mp>=5:
        fireballs.append(pygame.Rect(player.x,player.y,10,10))
        mp-=5

    for f in fireballs[:]:
        f.x+=6
        if f.colliderect(enemy):
            enemy_hp-=atk*2; fireballs.remove(f)
        if f.colliderect(boss):
            boss_hp-=atk*2; fireballs.remove(f)
        if f.x>WIDTH: fireballs.remove(f)

    # ----------------- ENEMY AI -----------------
    if zone!="TOWN":
        enemy.x+=1 if enemy.x<player.x else -1
        enemy.y+=1 if enemy.y<player.y else -1
        if player.colliderect(enemy):
            hp-=max(1,3-armor)
            if enemy_hp<=0:
                enemy_hp=40
                kills+=1; gold+=15; exp+=10

    # ----------------- QUEST -----------------
    if kills>=5:
        quest="Quest Complete! (+100 Gold)"
        gold+=100

    # ----------------- LEVEL UP -----------------
    if exp>=50:
        level+=1; exp=0
        atk+=2; max_hp+=10; max_mp+=5
        hp=max_hp; mp=max_mp

    # ----------------- ZONE CHANGE -----------------
    if player.x>WIDTH:
        zone="BOSS"; player.x=0
        play_music("boss_music.ogg",0.7)
        cutscene(["You enter the Dark Realm...","The Boss awaits!"])

    # ----------------- BOSS AI -----------------
    if zone=="BOSS":
        if boss_hp<200: boss_phase=2
        boss.x+=random.choice([-2,2])
        if player.colliderect(boss):
            hp-=max(1,5-armor)

    # ----------------- DRAW -----------------
    screen.blit(player_img,player)
    if zone!="TOWN": screen.blit(enemy_img,enemy)
    if zone=="BOSS": screen.blit(boss_img,boss)
    for f in fireballs: screen.blit(fireball_img,f)

    # ----------------- UI -----------------
    pygame.draw.rect(screen,RED,(10,10,120,8))
    pygame.draw.rect(screen,GREEN,(10,10,120*(hp/max_hp),8))
    pygame.draw.rect(screen,BLUE,(10,22,120*(mp/max_mp),6))
    screen.blit(font.render(f"LVL:{level} GOLD:{gold}",True,WHITE),(10,40))
    screen.blit(font.render(f"QUEST: {quest}",True,YELLOW),(10,60))

    if hp<25:
        overlay=pygame.Surface((WIDTH,HEIGHT))
        overlay.set_alpha(80); overlay.fill(RED)
        screen.blit(overlay,(0,0))

    # ----------------- SAVE -----------------
    if pygame.time.get_ticks()%3000<20: save_game()

    # ----------------- EVENTS -----------------
    for e in pygame.event.get():
        if e.type==pygame.QUIT: running=False

    pygame.display.flip()

    # ----------------- BOSS DEFEAT -----------------
    if zone=="BOSS" and boss_hp<=0:
        save_game()
        cutscene(["The boss has been defeated!","You are the hero of legend!"])
        zone="ENDING"
        break

# ----------------- ENDING -----------------
play_music("intro_music.ogg",0.6)  # play ending music
while zone=="ENDING":
    screen.fill(BLACK)
    screen.blit(huge.render("VICTORY!",True,YELLOW),(220,150))
    screen.blit(font.render(f"Level: {level}",True,WHITE),(260,230))
    screen.blit(font.render(f"Gold: {gold}",True,WHITE),(260,260))
    screen.blit(font.render("Thanks for playing!",True,WHITE),(220,320))
    pygame.display.flip()
    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            pygame.quit(); sys.exit()

 
