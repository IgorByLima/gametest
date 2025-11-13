# -*- coding: utf-8 -*-

import random
from pygame.rect import Rect 
import math 


WIDTH = 800
HEIGHT = 600
TITLE = "Coletor Espacial"
FULLSCREEN = True


SPRITE_SIZE_PX = 28 
SPRITE_SCALE = 0.5
SCORE_TO_SPEED_INCREASE = 100 


PLAYER_SPEED = 5.0          
SPRINT_MULTIPLIER = 3.0     
SPRINT_DURATION = 0.5       
SPRINT_COOLDOWN = 2.0       

MENU = 0
GAME = 1
GAME_OVER = 2
GAME_STATE = MENU

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
YELLOW = (255, 255, 0)

SOUND_ON = True
SCORE = 0
ENEMY_BASE_SPEED = 1.5
ENEMY_SPEED = ENEMY_BASE_SPEED
NUM_ENEMIES = 3
NUM_ITEMS = 6

music.set_volume(0.5) 
music.play('musica') 


class GameObject:
    def __init__(self, image_prefix, x_pos, y_pos, frame_count=1, scale=1.0): 
        self.image_prefix = image_prefix
        self.frame_count = frame_count
        
        img_name = f'{image_prefix}_1' if frame_count > 1 else image_prefix
        self.actor = Actor(img_name) 
        self.actor.pos = (x_pos, y_pos)
        
        self.actor.scale = scale 
        
        self.frame_index = 0
        self.anim_timer = 0.0
        self.frame_speed = 0.2

    def draw(self):
        self.actor.draw()

    def animate(self, dt):
        if self.frame_count > 1:
            self.anim_timer += dt
            if self.anim_timer >= self.frame_speed:
                self.anim_timer = 0.0
                self.frame_index = (self.frame_index + 1) % self.frame_count
                self.actor.image = f'{self.image_prefix}_{self.frame_index + 1}'

class Player(GameObject):
    def __init__(self, x_pos, y_pos):
        super().__init__('nave_jogador', x_pos, y_pos, frame_count=2, scale=SPRITE_SCALE)
        
        self.current_speed = PLAYER_SPEED
        self.is_sprinting = False
        self.sprint_timer = 0.0
        self.cooldown_timer = 0.0
        
    def start_sprint(self):
        if not self.is_sprinting and self.cooldown_timer <= 0:
            self.is_sprinting = True
            self.sprint_timer = SPRINT_DURATION
            if SOUND_ON:
                sounds.sprint.set_volume(0.8)
                sounds.sprint.play()

    def update_sprint(self, dt):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt
            
        if self.is_sprinting:
            self.sprint_timer -= dt
            self.current_speed = PLAYER_SPEED * SPRINT_MULTIPLIER
            if self.sprint_timer <= 0:
                self.is_sprinting = False
                self.current_speed = PLAYER_SPEED
                self.cooldown_timer = SPRINT_COOLDOWN 
        elif not self.is_sprinting and self.cooldown_timer <= 0:
            self.current_speed = PLAYER_SPEED

    def move(self):
        speed = self.current_speed 
        
        if keyboard.left or keyboard.a:
            self.actor.x -= speed
        if keyboard.right or keyboard.d:
            self.actor.x += speed
        if keyboard.up or keyboard.w:
            self.actor.y -= speed
        if keyboard.down or keyboard.s:
            self.actor.y += speed
        
        self.actor.clamp_ip(0, 0, WIDTH, HEIGHT)

class Enemy(GameObject):
    def __init__(self, x_pos, y_pos):
        super().__init__('enemy', x_pos, y_pos, frame_count=2, scale=SPRITE_SCALE)
        
        self.random_timer = 0.0
        self.target_dx = 0
        self.target_dy = 0
        self.random_speed = ENEMY_BASE_SPEED * 0.8 
        
    def pursue(self, target_actor):
        dx = target_actor.x - self.actor.x
        dy = target_actor.y - self.actor.y
        
        distance = math.sqrt(dx**2 + dy**2)
        if distance > 1: 
            self.actor.x += (dx / distance) * ENEMY_SPEED
            self.actor.y += (dy / distance) * ENEMY_SPEED
            
    def move_randomly(self, dt):
        self.random_timer -= dt
        
        if self.random_timer <= 0:
            self.random_timer = 1.0 + random.random() * 0.5
            
            self.target_dx = random.choice([-1, 0, 1])
            self.target_dy = random.choice([-1, 0, 1])

        self.actor.x += self.target_dx * self.random_speed 
        self.actor.y += self.target_dy * self.random_speed
        self.actor.clamp_ip(0, 0, WIDTH, HEIGHT)

class Item(GameObject):
    def __init__(self, x_pos, y_pos):
        super().__init__('item', x_pos, y_pos, frame_count=2, scale=SPRITE_SCALE)


player = Player(WIDTH // 2, HEIGHT - 100)
enemies = []
items = []

def spawn_enemy_at_random_edge():
    edge = random.choice(['top', 'bottom', 'left', 'right'])
    
    if edge == 'top':
        return Enemy(random.randint(0, WIDTH), -50)
    elif edge == 'bottom':
        return Enemy(random.randint(0, WIDTH), HEIGHT + 50)
    elif edge == 'left':
        return Enemy(-50, random.randint(0, HEIGHT))
    else:
        return Enemy(WIDTH + 50, random.randint(0, HEIGHT))

def spawn_item_randomly():
    x = random.randint(SPRITE_SIZE_PX, WIDTH - SPRITE_SIZE_PX)
    y = random.randint(SPRITE_SIZE_PX, HEIGHT - SPRITE_SIZE_PX)
    
    if abs(x - player.actor.x) < (100 * SPRITE_SCALE) and abs(y - player.actor.y) < (100 * SPRITE_SCALE):
        return spawn_item_randomly() 
        
    return Item(x, y)

def reset_game_objects():
    global enemies, items, ENEMY_SPEED, SCORE
    enemies = []
    items = []
    SCORE = 0
    ENEMY_SPEED = ENEMY_BASE_SPEED 
    player.actor.pos = (WIDTH // 2, HEIGHT - 100) 

    for _ in range(NUM_ENEMIES):
        enemies.append(spawn_enemy_at_random_edge())
    for _ in range(NUM_ITEMS):
        items.append(spawn_item_randomly())

reset_game_objects()


def draw_menu():
    screen.fill(BLACK)
    screen.draw.text(TITLE, center=(WIDTH/2, HEIGHT/4), fontsize=70, color=WHITE)

    start_rect = Rect((WIDTH/2 - 150, HEIGHT/2 - 50), (300, 60))
    music_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 50), (300, 60))
    exit_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 150), (300, 60))

    screen.draw.filled_rect(start_rect, GREEN); screen.draw.text("Iniciar missão", center=start_rect.center, fontsize=40, color=BLACK)
    music_text = f"Música: {'ON' if SOUND_ON else 'OFF'}"
    screen.draw.filled_rect(music_rect, RED); screen.draw.text(music_text, center=music_rect.center, fontsize=40, color=WHITE)
    screen.draw.filled_rect(exit_rect, (50, 50, 50)); screen.draw.text("Exit", center=exit_rect.center, fontsize=40, color=WHITE)
    
    return start_rect, music_rect, exit_rect

def draw_game_over():
    screen.fill(BLACK) 
    screen.draw.text("Sua nave foi abatida!", center=(WIDTH/2, HEIGHT/2 - 50), fontsize=80, color=RED, owidth=1, ocolor=WHITE)
    screen.draw.text(f"Dados Coletados: {SCORE}", center=(WIDTH/2, HEIGHT/2 + 20), fontsize=40, color=WHITE)
    screen.draw.text("Pressione a barra de espaço para ligar os motores", center=(WIDTH/2, HEIGHT/2 + 80), fontsize=30, color=YELLOW)

def draw():
    if GAME_STATE == MENU:
        draw_menu()
    elif GAME_STATE == GAME:
        screen.fill(BLACK) 
        
        for item in items:
            item.draw()
        for i, enemy in enumerate(enemies):
            if i == 0:
                screen.draw.text("Pursuer", center=(enemy.actor.x, enemy.actor.y - 20 * SPRITE_SCALE), color=RED, fontsize=20)
            enemy.draw()
        player.draw()
        
        screen.draw.text(f"SCORE: {SCORE}", (10, 10), fontsize=30, color=WHITE)
        
        status = "PRONTO"
        color = GREEN
        if player.is_sprinting:
            status = f"VIAGEM EM DOBRA ATIVA ({player.sprint_timer:.1f}s)"
            color = YELLOW
        elif player.cooldown_timer > 0:
            status = f"RECARGA ({player.cooldown_timer:.1f}s)"
            color = RED
            
        screen.draw.text(f"VIAGEM EM DOBRA: {status}", (10, 40), fontsize=30, color=color)

    elif GAME_STATE == GAME_OVER:
        draw_game_over()


def update(dt):
    global GAME_STATE, SCORE, ENEMY_SPEED
    
    if GAME_STATE == GAME:
        
        player.update_sprint(dt) 
        player.move()
        player.animate(dt)

        new_speed = ENEMY_BASE_SPEED + (SCORE // SCORE_TO_SPEED_INCREASE) * 0.2
        if new_speed > ENEMY_SPEED:
            ENEMY_SPEED = new_speed

        for i, enemy in enumerate(enemies):
            if i == 0:
                enemy.pursue(player.actor) 
            else:
                enemy.move_randomly(dt) 
                
            enemy.animate(dt)

            if player.actor.colliderect(enemy.actor):
                ENEMY_SPEED += 0.5 
                GAME_STATE = GAME_OVER
                if SOUND_ON:
                    sounds.nave_abatida.set_volume(1.0) 
                    sounds.nave_abatida.play()
                return 

        items_to_remove = []
        for item in items:
            item.animate(dt)
            
            if player.actor.colliderect(item.actor):
                items_to_remove.append(item)
                SCORE += 10
                if SOUND_ON:
                    sounds.colected.set_volume(0.3)
                    sounds.colected.play()

        for item in items_to_remove:
            items.remove(item)
            items.append(spawn_item_randomly())

def on_key_down(key):
    global GAME_STATE
    
    if GAME_STATE == GAME_OVER and key == keys.SPACE:
        GAME_STATE = GAME
        reset_game_objects()
        return
        
    if GAME_STATE == GAME and key == keys.SPACE:
        player.start_sprint()
        return

def on_mouse_down(pos):
    global GAME_STATE, SOUND_ON
    
    if GAME_STATE == MENU:
        start_rect = Rect((WIDTH/2 - 150, HEIGHT/2 - 50), (300, 60))
        music_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 50), (300, 60))
        exit_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 150), (300, 60))
        
        if start_rect.collidepoint(pos):
            GAME_STATE = GAME
        
        elif music_rect.collidepoint(pos):
            SOUND_ON = not SOUND_ON
            if SOUND_ON:
                music.unpause()
            else:
                music.pause()

        elif exit_rect.collidepoint(pos):
            exit()