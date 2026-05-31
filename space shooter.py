import pygame
import random
import math

# Инициализация
pygame.init()
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neo Bullet Hell: Impossible Edition")
clock = pygame.time.Clock()

# Палитра
BG_COLOR = (5, 5, 12)
PLAYER_COLOR = (0, 255, 255)
HITBOX_COLOR = (255, 255, 255)
PLAYER_LASER = (0, 255, 100)
ENEMY_COLOR = (255, 0, 100)
BULLET_COLOR = (255, 150, 0)

# Глобальный список частиц
particles = []


class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.color = color
        self.radius = random.uniform(2, 5)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.lifetime = random.randint(20, 40)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        if self.radius > 0.1: self.radius -= 0.1

    def draw(self, surface):
        if self.lifetime > 0 and self.radius > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius))


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, PLAYER_COLOR, [(20, 0), (0, 40), (40, 40)], 2)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 100))
        self.speed = 5
        # В хардкорных играх хитбокс гораздо меньше самого корабля
        self.hitbox_radius = 4

    def update(self):
        keys = pygame.key.get_pressed()
        # Зажатый Shift замедляет корабль для точного маневрирования (Focus Mode)
        current_speed = self.speed if not keys[pygame.K_LSHIFT] else 2.5

        if keys[pygame.K_LEFT] and self.rect.left > 0: self.rect.x -= current_speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH: self.rect.x += current_speed
        if keys[pygame.K_UP] and self.rect.top > 0: self.rect.y -= current_speed
        if keys[pygame.K_DOWN] and self.rect.bottom < HEIGHT: self.rect.y += current_speed

    def draw_hitbox(self, surface):
        # Рисуем яркую точку уязвимости в центре
        pygame.draw.circle(surface, HITBOX_COLOR, self.rect.center, self.hitbox_radius)
        pygame.draw.circle(surface, PLAYER_COLOR, self.rect.center, self.hitbox_radius + 2, 1)


class PlayerLaser(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((4, 15), pygame.SRCALPHA)
        pygame.draw.rect(self.image, PLAYER_LASER, (0, 0, 4, 15))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = -15

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0: self.kill()


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed):
        super().__init__()
        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 255, 255), (6, 6), 5)
        pygame.draw.circle(self.image, BULLET_COLOR, (6, 6), 5, 2)
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if not (0 <= self.rect.centerx <= WIDTH and 0 <= self.rect.centery <= HEIGHT):
            self.kill()


class EliteEnemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, ENEMY_COLOR, [(30, 60), (60, 20), (45, 0), (15, 0), (0, 20)], 3)

        self.rect = self.image.get_rect(x=random.randint(100, WIDTH - 100), y=-60)
        self.target_y = random.randint(80, 200)
        self.vx = random.choice([-3, 3])
        self.shoot_cooldown = 0
        self.hp = 15
        self.time = random.uniform(0, 100)

    def update(self):
        self.time += 0.05
        # Выход на позицию, затем волновое движение
        if self.rect.y < self.target_y:
            self.rect.y += 3
        else:
            self.rect.x += self.vx
            self.rect.y += math.sin(self.time) * 2
            if self.rect.left < 50 or self.rect.right > WIDTH - 50:
                self.vx *= -1

        # Адские паттерны стрельбы
        self.shoot_cooldown += 1
        if self.shoot_cooldown >= 45:
            self.shoot_cooldown = 0
            self.pattern_spiral()

    def pattern_spiral(self):
        # Залп по кругу со смещением
        base_angle = random.uniform(0, math.pi)
        bullets_count = 12
        for i in range(bullets_count):
            angle = base_angle + (i * (math.pi * 2 / bullets_count))
            b = EnemyBullet(self.rect.centerx, self.rect.centery, angle, 3.5)
            enemy_bullets.add(b)
            all_sprites.add(b)


# Инициализация групп
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
player_lasers = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

score = 0
font = pygame.font.SysFont("Consolas", 22, bold=True)
spawn_timer = 0
running = True

# Фоновые звезды
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(1, 3)] for _ in range(60)]

while running:
    clock.tick(60)
    spawn_timer += 1

    # 1. События
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Автострельба игрока (зажимать ничего не нужно, только уклоняться)
    if spawn_timer % 6 == 0:
        l1 = PlayerLaser(player.rect.left + 5, player.rect.top)
        l2 = PlayerLaser(player.rect.right - 5, player.rect.top)
        player_lasers.add(l1, l2)
        all_sprites.add(l1, l2)

    # Спавн сильных врагов
    if spawn_timer % 120 == 0 and len(enemies) < 4:
        enemy = EliteEnemy()
        enemies.add(enemy)
        all_sprites.add(enemy)

    # 2. Обновления
    all_sprites.update()

    for star in stars:
        star[1] += star[2]
        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    for p in particles[:]:
        p.update()
        if p.lifetime <= 0: particles.remove(p)

    # 3. Коллизии: Лазеры игрока бьют врагов
    for laser in player_lasers:
        hit_enemies = pygame.sprite.spritejoin = pygame.sprite.spritecollide(laser, enemies, False)
        for enemy in hit_enemies:
            laser.kill()
            enemy.hp -= 1
            for _ in range(2):
                particles.append(Particle(laser.rect.centerx, laser.rect.top, PLAYER_LASER))
            if enemy.hp <= 0:
                score += 500
                for _ in range(40):
                    particles.append(Particle(enemy.rect.centerx, enemy.rect.centery, ENEMY_COLOR))
                enemy.kill()

    # Точная проверка столкновения пуль с микро-хитбоксом игрока
    px, py = player.rect.center
    for bullet in enemy_bullets:
        bx, by = bullet.rect.center
        distance = math.hypot(px - bx, py - by)
        if distance < (player.hitbox_radius + 4):  # 4 - радиус пули
            for _ in range(60):
                particles.append(Particle(px, py, PLAYER_COLOR))
            running = False  # Мгновенная смерть

    # Столкновение с корпусом врага
    if pygame.sprite.spritecollideany(player, enemies):
        running = False

    # 4. Отрисовка
    screen.fill(BG_COLOR)

    # Звезды
    for star in stars:
        pygame.draw.circle(screen, (70, 70, 120), (int(star[0]), int(star[1])), int(star[2]))

    # Спрайты и частицы
    all_sprites.draw(screen)
    for p in particles: p.draw(screen)

    # Визуальный хитбокс поверх корабля
    player.draw_hitbox(screen)

    # UI
    score_txt = font.render(f"SCORE: {score:06d}", True, (255, 255, 255))
    tip_txt = font.render("HOLD SHIFT TO SLOW DOWN", True, (0, 255, 255))
    screen.blit(score_txt, (20, 20))
    screen.blit(tip_txt, (20, HEIGHT - 40))

    pygame.display.flip()

# Экран Game Over
screen.fill(BG_COLOR)
go_text = font.render("MISSION FAILED", True, ENEMY_COLOR)
final_txt = font.render(f"FINAL SCORE: {score}", True, (255, 255, 255))
screen.blit(go_text, (WIDTH // 2 - 70, HEIGHT // 2 - 20))
screen.blit(final_txt, (WIDTH // 2 - 85, HEIGHT // 2 + 20))
pygame.display.flip()

waiting = True
while waiting:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or event.type == pygame.KEYDOWN:
            waiting = False
pygame.quit()
