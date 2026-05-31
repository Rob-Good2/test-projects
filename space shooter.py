import pygame
import random
import math

# Инициализация
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Space Shooter")
clock = pygame.time.Clock()

# Цвета (Неоновая палитра)
BG_COLOR = (10, 10, 20)
PLAYER_COLOR = (0, 255, 204)
LASER_COLOR = (255, 0, 128)
ENEMY_COLOR = (255, 102, 0)
PARTICLE_COLOR = (255, 255, 102)
UI_COLOR = (255, 255, 255)


# Класс частиц (эффекты взрывов и шлейфа)
class Particle:
    def __init__(self, x, y, color, is_trail=False):
        self.x = x
        self.y = y
        self.color = color
        self.radius = random.randint(2, 5)
        if is_trail:
            self.vx = random.uniform(-0.5, 0.5)
            self.vy = random.uniform(2, 4)
            self.lifetime = random.randint(10, 20)
        else:
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 5)
            self.vx = math.cos(angle) * speed
            self.vy = math.sin(angle) * speed
            self.lifetime = random.randint(15, 30)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        if self.radius > 0.1:
            self.radius -= 0.05

    def draw(self, surface):
        if self.lifetime > 0 and self.radius > 0:
            # Эффект свечения (сглаживание за счет кругов разного радиуса)
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius))


# Класс игрока
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
        # Рисуем неоновый корабль-треугольник
        pygame.draw.polygon(self.image, PLAYER_COLOR, [(25, 0), (0, 40), (50, 40)], 3)
        pygame.draw.polygon(self.image, (0, 100, 100), [(25, 10), (10, 35), (40, 35)])
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 60))
        self.speed = 6

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < HEIGHT:
            self.rect.y += self.speed

        # Добавляем частицы двигателя
        if random.random() < 0.4:
            particles.append(Particle(self.rect.centerx, self.rect.bottom - 5, PLAYER_COLOR, is_trail=True))


# Класс лазера
class Laser(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((6, 20), pygame.SRCALPHA)
        # Эффект свечения лазера
        pygame.draw.rect(self.image, (255, 200, 220), (1, 0, 4, 20))
        pygame.draw.rect(self.image, LASER_COLOR, (0, 0, 6, 20), 1)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = -10

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()


# Класс врага
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(30, 50)
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)

        # Геометрический неоновый дизайн врага
        points = [(self.size // 2, 0), (self.size, self.size // 3),
                  (self.size * 0.8, self.size), (self.size * 0.2, self.size), (0, self.size // 3)]
        pygame.draw.polygon(self.image, ENEMY_COLOR, points, 2)
        pygame.draw.line(self.image, (150, 50, 0), (self.size // 2, 0), (self.size // 2, self.size), 1)

        self.rect = self.image.get_rect(
            x=random.randint(0, WIDTH - self.size),
            y=random.randint(-100, -40)
        )
        self.speed = random.uniform(2, 4)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


# Инициализация игровых групп
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
lasers = pygame.sprite.Group()
particles = []

player = Player()
all_sprites.add(player)

# Задний фон: звезды
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)] for _ in range(50)]

# Игровые переменные
score = 0
font = pygame.font.SysFont("Arial", 24, bold=True)
running = True

# Основной цикл игры
while running:
    clock.tick(60)

    # 1. Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                laser = Laser(player.rect.centerx, player.rect.top)
                all_sprites.add(laser)
                lasers.add(laser)

    # Spawner врагов
    if random.random() < 0.03 and len(enemies) < 8:
        enemy = Enemy()
        all_sprites.add(enemy)
        enemies.add(enemy)

    # 2. Обновление объектов
    all_sprites.update()

    # Обновление фоновых звезд
    for star in stars:
        star[1] += star[2]
        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    # Обновление частиц
    for particle in particles[:]:
        particle.update()
        if particle.lifetime <= 0 or particle.radius <= 0:
            particles.remove(particle)

    # 3. Проверка коллизий (Попадание во врагов)
    hits = pygame.sprite.groupcollide(enemies, lasers, True, True)
    for hit in hits:
        score += 10
        # Создаем эффектный взрыв частиц
        for _ in range(20):
            particles.append(Particle(hit.rect.centerx, hit.rect.centery, ENEMY_COLOR))

    # Проверка столкновения врага с игроком
    if pygame.sprite.spritecollideany(player, enemies):
        # Эффект уничтожения игрока
        for _ in range(50):
            particles.append(Particle(player.rect.centerx, player.rect.centery, PLAYER_COLOR))
        running = False  # Проигрыш

    # 4. Рендеринг (Отрисовка)
    screen.fill(BG_COLOR)

    # Рисуем звезды
    for star in stars:
        pygame.draw.circle(screen, (100, 100, 150), (int(star[0]), int(star[1])), int(star[2]))

    # Рисуем частицы
    for particle in particles:
        particle.draw(screen)

    # Рисуем спрайты
    all_sprites.draw(screen)

    # Интерфейс (UI)
    score_text = font.render(f"SCORE: {score}", True, UI_COLOR)
    screen.blit(score_text, (15, 15))

    pygame.display.flip()

# Экран завершения игры (Game Over)
screen.fill(BG_COLOR)
game_over_text = font.render("GAME OVER", True, LASER_COLOR)
final_score_text = font.render(f"FINAL SCORE: {score}", True, UI_COLOR)
screen.blit(game_over_text, (WIDTH // 2 - 60, HEIGHT // 2 - 20))
screen.blit(final_score_text, (WIDTH // 2 - 75, HEIGHT // 2 + 20))
pygame.display.flip()

# Ожидание закрытия окна в конце игры
waiting = True
while waiting:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or event.type == pygame.KEYDOWN:
            waiting = False

pygame.quit()
