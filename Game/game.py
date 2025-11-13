# -*- coding: utf-8 -*-
import random
from pygame.rect import Rect # Classe permitida
import math # Usado para a lógica de perseguição

# ----------------------
# 1. CONFIGURAÇÕES GLOBAIS E CONSTANTES
# ----------------------
WIDTH = 800
HEIGHT = 600
TITLE = "Space Pursuit"

# IMPORTANTE: Para o visual tipo Pac-Man, REDIMENSIONE TODAS AS SUAS IMAGENS
# na pasta 'images/' para um tamanho pequeno, como 32x32 pixels.
SPRITE_SIZE_PX = 32 

# Estados do Jogo
MENU = 0
GAME = 1
GAME_OVER = 2
GAME_STATE = MENU

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
YELLOW = (255, 255, 0)

# Variáveis do Jogo
SOUND_ON = True
SCORE = 0
PLAYER_SPEED = 5
ENEMY_BASE_SPEED = 2.5 
ENEMY_SPEED = ENEMY_BASE_SPEED
NUM_ENEMIES = 4 
NUM_ITEMS = 8   

# INICIALIZAÇÃO DA MÚSICA (AGORA DESCOMENTADO)
music.play('theme') 
music.set_volume(0.5)

# ----------------------
# 2. CLASSES DE OBJETOS DO JOGO
# ----------------------
class GameObject:
    """Classe base para todos os objetos interativos."""
    def __init__(self, image_prefix, x_pos, y_pos, frame_count=1):
        self.image_prefix = image_prefix
        self.frame_count = frame_count
        
        img_name = f'{image_prefix}_1' if frame_count > 1 else image_prefix
        self.actor = Actor(img_name) 
        self.actor.pos = (x_pos, y_pos)
        
        self.frame_index = 0
        self.anim_timer = 0.0
        self.frame_speed = 0.2

    def draw(self):
        """Desenha o ator na tela."""
        self.actor.draw()

    def animate(self, dt):
        """Implementa animação de sprite contínua e cíclica."""
        if self.frame_count > 1:
            self.anim_timer += dt
            if self.anim_timer >= self.frame_speed:
                self.anim_timer = 0.0
                self.frame_index = (self.frame_index + 1) % self.frame_count
                self.actor.image = f'{self.image_prefix}_{self.frame_index + 1}'

class Player(GameObject):
    """A nave espacial do jogador."""
    def __init__(self, x_pos, y_pos):
        super().__init__('nave_jogador', x_pos, y_pos, frame_count=2)
        
    def move(self):
        """Gerencia o movimento do jogador (W, A, S, D ou Setas)."""
        if keyboard.left or keyboard.a:
            self.actor.x -= PLAYER_SPEED
        if keyboard.right or keyboard.d:
            self.actor.x += PLAYER_SPEED
        if keyboard.up or keyboard.w:
            self.actor.y -= PLAYER_SPEED
        if keyboard.down or keyboard.s:
            self.actor.y += PLAYER_SPEED
        
        self.actor.clamp_ip(0, 0, WIDTH, HEIGHT)

class Enemy(GameObject):
    """Uma nave inimiga que persegue ou anda aleatoriamente."""
    def __init__(self, x_pos, y_pos):
        super().__init__('enemy', x_pos, y_pos, frame_count=2)
        
        # REMOVIDO: self.ai_type não é mais definido aqui, mas sim no loop de update
        
        # Variáveis para Movimento Aleatório
        self.random_timer = 0.0
        self.target_dx = 0
        self.target_dy = 0
        self.random_speed = ENEMY_BASE_SPEED * 0.8 # Um pouco mais lento que a perseguição
        
    def pursue(self, target_actor):
        """Lógica de perseguição (IA PURSUIT)."""
        dx = target_actor.x - self.actor.x
        dy = target_actor.y - self.actor.y
        
        distance = math.sqrt(dx**2 + dy**2)
        if distance > 1: 
            self.actor.x += (dx / distance) * ENEMY_SPEED
            self.actor.y += (dy / distance) * ENEMY_SPEED
            
    def move_randomly(self, dt):
        """Lógica de movimento aleatório (IA RANDOM)."""
        self.random_timer -= dt
        
        if self.random_timer <= 0:
            self.random_timer = 1.0 + random.random() * 0.5
            
            self.target_dx = random.choice([-1, 0, 1])
            self.target_dy = random.choice([-1, 0, 1])

        # Aplica o movimento e mantém na tela
        self.actor.x += self.target_dx * self.random_speed 
        self.actor.y += self.target_dy * self.random_speed
        self.actor.clamp_ip(0, 0, WIDTH, HEIGHT)

class Item(GameObject):
    """Um item fixo que o jogador pode coletar para pontuar."""
    def __init__(self, x_pos, y_pos):
        super().__init__('item', x_pos, y_pos, frame_count=2)

# ----------------------
# 3. INSTANCIAÇÃO DOS OBJETOS DO JOGO E FUNÇÕES DE SPAWN
# ----------------------
player = Player(WIDTH // 2, HEIGHT - 100)
enemies = []
items = []

def spawn_enemy_at_random_edge():
    """Cria um inimigo em uma das bordas da tela."""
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
    """Cria um item em uma posição aleatória e FIXA dentro da tela."""
    x = random.randint(SPRITE_SIZE_PX, WIDTH - SPRITE_SIZE_PX)
    y = random.randint(SPRITE_SIZE_PX, HEIGHT - SPRITE_SIZE_PX)
    
    # Verifica a distância do jogador inicial para evitar spawns imediatos
    if abs(x - player.actor.x) < 100 and abs(y - player.actor.y) < 100:
        return spawn_item_randomly() # Tenta de novo se estiver muito perto do jogador
        
    return Item(x, y)

def reset_game_objects():
    """Reseta o estado do jogo para reiniciar."""
    global enemies, items, ENEMY_SPEED, SCORE
    enemies = []
    items = []
    SCORE = 0
    ENEMY_SPEED = ENEMY_BASE_SPEED # Reseta a velocidade
    player.actor.pos = (WIDTH // 2, HEIGHT - 100) # Posição inicial

    for _ in range(NUM_ENEMIES):
        enemies.append(spawn_enemy_at_random_edge())
    for _ in range(NUM_ITEMS):
        items.append(spawn_item_randomly())

reset_game_objects()

# ----------------------
# 4. FUNÇÕES DE DESENHO
# ----------------------
def draw_menu():
    """Desenha o menu principal."""
    screen.fill(BLACK)
    screen.draw.text(TITLE, center=(WIDTH/2, HEIGHT/4), fontsize=70, color=WHITE)

    # Botões (usando Rects para áreas clicáveis)
    start_rect = Rect((WIDTH/2 - 150, HEIGHT/2 - 50), (300, 60))
    music_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 50), (300, 60))
    exit_rect = Rect((WIDTH/2 - 150, HEIGHT/2 + 150), (300, 60))

    screen.draw.filled_rect(start_rect, GREEN); screen.draw.text("Start Game", center=start_rect.center, fontsize=40, color=BLACK)
    music_text = f"Music: {'ON' if SOUND_ON else 'OFF'}"
    screen.draw.filled_rect(music_rect, RED); screen.draw.text(music_text, center=music_rect.center, fontsize=40, color=WHITE)
    screen.draw.filled_rect(exit_rect, (50, 50, 50)); screen.draw.text("Exit", center=exit_rect.center, fontsize=40, color=WHITE)
    
    return start_rect, music_rect, exit_rect

def draw_game_over():
    """Desenha a tela de Fim de Jogo e o botão de Retry."""
    screen.draw.text("CAPTURED!", center=(WIDTH/2, HEIGHT/2 - 50), fontsize=80, color=RED, owidth=1, ocolor=WHITE)
    screen.draw.text(f"SCORE: {SCORE}", center=(WIDTH/2, HEIGHT/2 + 20), fontsize=40, color=WHITE)
    screen.draw.text("Press SPACE to RETRY", center=(WIDTH/2, HEIGHT/2 + 80), fontsize=30, color=YELLOW)

def draw():
    """Função principal de desenho."""
    if GAME_STATE == MENU:
        draw_menu()
    elif GAME_STATE == GAME:
        screen.fill(BLACK) 
        
        for item in items:
            item.draw()
        for i, enemy in enumerate(enemies):
            # NOVIDADE: Destaca o inimigo que persegue (o primeiro)
            if i == 0:
                screen.draw.text("Pursuer", center=(enemy.actor.x, enemy.actor.y - 20), color=RED, fontsize=20)
            enemy.draw()
        player.draw()
        
        screen.draw.text(f"SCORE: {SCORE}", (10, 10), fontsize=30, color=WHITE)
    elif GAME_STATE == GAME_OVER:
        draw_game_over()

# ----------------------
# 5. FUNÇÕES DE LÓGICA E EVENTOS
# ----------------------
def update(dt):
    """Atualiza a lógica do jogo (movimento, colisão, pontuação)."""
    global GAME_STATE, SCORE, ENEMY_SPEED
    
    if GAME_STATE == GAME:
        # Movimento e Animação do Jogador
        player.move()
        player.animate(dt)

        # Inimigos: Perseguição/Aleatório e Colisão
        for i, enemy in enumerate(enemies):
            
            # CORREÇÃO APLICADA: APENAS O PRIMEIRO INIMIGO PERSEGUE
            if i == 0:
                enemy.pursue(player.actor) 
            else:
                enemy.move_randomly(dt) 
                
            enemy.animate(dt)

            # Colisão Inimigo-Jogador (Game Over)
            if player.actor.colliderect(enemy.actor):
                GAME_STATE = GAME_OVER
                if SOUND_ON:
                    pass # sounds.hit.play()
                ENEMY_SPEED += 0.5 # Aumenta a dificuldade para a próxima rodada
                return 

        # Itens: Coleta
        items_to_remove = []
        for item in items:
            item.animate(dt)
            
            # Colisão Item-Jogador (Coleta)
            if player.actor.colliderect(item.actor):
                items_to_remove.append(item)
                SCORE += 10
                if SOUND_ON:
                    pass # sounds.collect.play()

        # Remove e re-cria itens coletados em novas posições FIXAS
        for item in items_to_remove:
            items.remove(item)
            items.append(spawn_item_randomly())

    # Retorno (Retry) após Game Over
    elif GAME_STATE == GAME_OVER and keyboard.space:
        GAME_STATE = GAME # Volta direto para o jogo
        reset_game_objects() # Inicia um novo jogo

def on_mouse_down(pos):
    """Gerencia cliques do mouse no menu."""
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