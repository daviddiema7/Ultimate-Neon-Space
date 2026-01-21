import pygame
import math
import random


try:
    import drawsvg as draw
    DRAWSVG_AVAILABLE = True
except ImportError:
    draw = None
    DRAWSVG_AVAILABLE = False
    print(" 'drawsvg' n'est pas installé.")


WIDTH, HEIGHT = 1000, 700
FPS = 60


CYAN = (0, 255, 255)
PINK = (255, 0, 128)
LIME = (50, 255, 50)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
DARK_BG = (5, 5, 10)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
pygame.display.set_caption("ULTIMATE NEON SPACE")
clock = pygame.time.Clock()



def rotate_point(point, angle, center_point):
    angle_rad = math.radians(angle)
    x, y = point
    cx, cy = center_point
    new_x = cx + (x - cx) * math.cos(angle_rad) - (y - cy) * math.sin(angle_rad)
    new_y = cy + (x - cx) * math.sin(angle_rad) + (y - cy) * math.cos(angle_rad)
    return (new_x, new_y)

def draw_neon_polygon(surface, color, points, width=2):
    if len(points) < 3: return
    r, g, b, a = color if len(color) == 4 else (*color, 255)
    dark_color = (max(0, r-50), max(0, g-50), max(0, b-50))
    pygame.draw.polygon(surface, dark_color, points, width+4)
    pygame.draw.polygon(surface, color, points, width)
    for p in points:
        pygame.draw.circle(surface, WHITE, (int(p[0]), int(p[1])), 1)

def apply_grayscale_filter(surface):
    
    arr = pygame.surfarray.pixels3d(surface)
    avg = arr.mean(axis=2, keepdims=True)
    arr[:] = avg
    del arr 
    return surface

def export_to_svg(player, enemies, bullets, filename="capture_vectorielle.svg"):
    if not DRAWSVG_AVAILABLE: return
    
    d = draw.Drawing(WIDTH, HEIGHT, origin='top-left')
    d.append(draw.Rectangle(0, 0, WIDTH, HEIGHT, fill='#05050a'))
    
    def add_poly_to_svg(obj, hex_color):
        points = obj.get_draw_points()
        flat_points = []
        for p in points:
            flat_points.extend([p[0], p[1]])
        if len(flat_points) >= 6:
            d.append(draw.Lines(*flat_points, close=True, fill='none', stroke=hex_color, stroke_width=2))

    p_rgb = player.color[:3] if len(player.color) == 4 else player.color
    p_hex = '#{:02x}{:02x}{:02x}'.format(*p_rgb)
    add_poly_to_svg(player, p_hex)
    
    for e in enemies:
        col = '#ff0080' if e.kind == "asteroid" else '#ffff00'
        add_poly_to_svg(e, col)
        
    for b in bullets:
        add_poly_to_svg(b, '#ffff00')
        
    d.save_svg(filename)
    print(f"Export SVG terminé : {filename}")



class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.z = random.choice([1, 2, 3])
        
    def update(self, player_vx, player_vy):
        parallax_factor = self.z * 0.1
        self.x -= player_vx * parallax_factor
        self.y -= player_vy * parallax_factor
        self.x %= WIDTH
        self.y %= HEIGHT
        
    def draw(self, surface):
        brightness = self.z * 80
        color = (brightness, brightness, brightness)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.z)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 6.28)
        speed = random.uniform(2, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(15, 30)
        self.size = random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0 and self.size > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.color = CYAN
        self.angle = 0
        self.shape_local = [(0, -25), (-20, 20), (0, 10), (20, 20)]
        self.velocity_x = 0
        self.velocity_y = 0
        self.health = 100
        self.score = 0
        self.max_speed = 10

    def update_color(self):
        
        hue = (pygame.time.get_ticks() % 2000) / 2000 * 360
        c = pygame.Color(0)
        c.hsva = (hue, 100, 100, 100)
        self.color = c

    def get_draw_points(self):
        points = []
        for px, py in self.shape_local:
            world_pos = rotate_point((self.x + px, self.y + py), self.angle, (self.x, self.y))
            points.append(world_pos)
        return points

    def get_nose_position(self):
        nose_local_x = self.x + 0
        nose_local_y = self.y - 25
        return rotate_point((nose_local_x, nose_local_y), self.angle, (self.x, self.y))

    def update(self, particles_list):
        self.update_color()
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_LEFT]: self.angle -= 5
        if keys[pygame.K_RIGHT]: self.angle += 5
        
        if keys[pygame.K_UP]:
            rad = math.radians(self.angle - 90)
            thrust = 0.5
            self.velocity_x += math.cos(rad) * thrust
            self.velocity_y += math.sin(rad) * thrust
            
            back_x, back_y = rotate_point((self.x, self.y + 20), self.angle, (self.x, self.y))
            particles_list.append(Particle(back_x, back_y, self.color))

        self.velocity_x *= 0.96
        self.velocity_y *= 0.96
        
        speed = math.hypot(self.velocity_x, self.velocity_y)
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.velocity_x *= scale
            self.velocity_y *= scale

        self.x = (self.x + self.velocity_x) % WIDTH
        self.y = (self.y + self.velocity_y) % HEIGHT

    def draw(self, surface):
        pts = self.get_draw_points()
        draw_neon_polygon(surface, self.color, pts)
        
    def draw_ui(self, surface):
        pygame.draw.rect(surface, (50, 50, 50), (20, 20, 200, 20))
        ratio = max(0, self.health / 100)
        col = LIME if ratio > 0.3 else PINK
        pygame.draw.rect(surface, col, (20, 20, 200 * ratio, 20))
        font = pygame.font.SysFont("Arial", 24, bold=True)
        txt = font.render(f"SCORE: {self.score}", True, WHITE)
        surface.blit(txt, (WIDTH - 150, 20))

class Bullet:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.color = YELLOW
        self.life = 50
        self.shape_local = [(0, -10), (-3, 5), (3, 5)]
        rad = math.radians(angle - 90)
        speed = 15
        self.vx = math.cos(rad) * speed
        self.vy = math.sin(rad) * speed

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.x %= WIDTH
        self.y %= HEIGHT

    def get_draw_points(self):
        points = []
        for px, py in self.shape_local:
            points.append(rotate_point((self.x + px, self.y + py), self.angle, (self.x, self.y)))
        return points

    def draw(self, surface):
        points = self.get_draw_points()
        draw_neon_polygon(surface, self.color, points, width=1)

class Enemy:
    def __init__(self, player_x, player_y):
        while True:
            self.x = random.randint(0, WIDTH)
            self.y = random.randint(0, HEIGHT)
            if math.hypot(self.x - player_x, self.y - player_y) > 200:
                break
        self.kind = "chaser" if random.random() < 0.3 else "asteroid"
        self.color = PINK if self.kind == "asteroid" else YELLOW
        self.angle = random.randrange(360)
        self.speed = random.uniform(1, 3)
        if self.kind == "asteroid":
            self.shape_local = []
            pts = 6
            rad = 25
            for i in range(pts):
                theta = math.radians(360/pts * i)
                d = rad + random.randint(-5, 5)
                self.shape_local.append((d*math.cos(theta), d*math.sin(theta)))
            self.vx = random.uniform(-2, 2)
            self.vy = random.uniform(-2, 2)
            self.rot_speed = random.uniform(-3, 3)
        else:
            self.shape_local = [(0, -15), (-10, 15), (10, 15)]
            self.rot_speed = 0

    def update(self, player):
        if self.kind == "asteroid":
            self.x = (self.x + self.vx) % WIDTH
            self.y = (self.y + self.vy) % HEIGHT
            self.angle += self.rot_speed
        else:
            dx = player.x - self.x
            dy = player.y - self.y
            dist = math.hypot(dx, dy)
            if dist > 0:
                self.x += (dx/dist) * self.speed
                self.y += (dy/dist) * self.speed
                self.angle = math.degrees(math.atan2(dy, dx)) + 90

    def get_draw_points(self):
        points = []
        for px, py in self.shape_local:
            points.append(rotate_point((self.x + px, self.y + py), self.angle, (self.x, self.y)))
        return points

    def draw(self, surface):
        pts = self.get_draw_points()
        draw_neon_polygon(surface, self.color, pts)

def main():
    player = Player()
    enemies = []
    bullets = []
    particles = []
    stars = [Star() for _ in range(100)]
    
    spawn_timer = 0
    state = "MENU"
    pause_surface = None
    
    font_big = pygame.font.SysFont("Arial", 50, bold=True)
    font_small = pygame.font.SysFont("Arial", 20)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if state == "MENU":
                    if event.key == pygame.K_SPACE:
                        state = "PLAY"
                        player = Player()
                        enemies = []
                        bullets = []
                        particles = []
                elif state == "PLAY":
                    if event.key == pygame.K_SPACE:
                        nx, ny = player.get_nose_position()
                        bullets.append(Bullet(nx, ny, player.angle))
                    
                    if event.key == pygame.K_F12: 
                        fname = f"screen_{pygame.time.get_ticks()}.png"
                        pygame.image.save(screen, fname)
                        print(f"Capture PNG: {fname}")
                    
                    if event.key == pygame.K_F11: 
                        export_to_svg(player, enemies, bullets)
                    
                    if event.key == pygame.K_p: 
                        state = "PAUSE"
                        pause_surface = screen.copy()
                        apply_grayscale_filter(pause_surface)
                
                elif state == "PAUSE":
                    if event.key == pygame.K_p:
                        state = "PLAY"

                elif state == "GAMEOVER":
                    if event.key == pygame.K_SPACE:
                        state = "MENU"

        if state == "PLAY":
            for s in stars:
                s.update(player.velocity_x, player.velocity_y)

            player.update(particles)
            spawn_timer += 1
            if spawn_timer > 60:
                enemies.append(Enemy(player.x, player.y))
                spawn_timer = 0
            for p in particles[:]:
                p.update()
                if p.life <= 0: particles.remove(p)
            for b in bullets[:]:
                b.update()
                if b.life <= 0: bullets.remove(b)
            for e in enemies[:]:
                e.update(player)
                if math.hypot(player.x - e.x, player.y - e.y) < 30:
                    player.health -= 20
                    enemies.remove(e)
                    for _ in range(15): particles.append(Particle(e.x, e.y, e.color))
                    if player.health <= 0: state = "GAMEOVER"
                for b in bullets[:]:
                    if math.hypot(b.x - e.x, b.y - e.y) < 30:
                        if e in enemies: enemies.remove(e)
                        if b in bullets: bullets.remove(b)
                        player.score += 50
                        for _ in range(10): particles.append(Particle(e.x, e.y, e.color))
                        break

        if state == "PAUSE":
            screen.blit(pause_surface, (0, 0))
            txt = font_big.render("PAUSE", True, WHITE)
            screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2))
        else:
            screen.fill(DARK_BG)
            for s in stars: s.draw(screen)
            if state == "MENU":
                txt = font_big.render("NEON SPACE", True, CYAN)
                sub = font_small.render("Appuyez sur ESPACE", True, WHITE)
                screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
                screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))
            elif state == "PLAY" or state == "GAMEOVER":
                player.draw(screen)
                for e in enemies: e.draw(screen)
                for b in bullets: b.draw(screen)
                for p in particles: p.draw(screen)
                player.draw_ui(screen)
                if state == "GAMEOVER":
                    txt = font_big.render("GAME OVER", True, PINK)
                    sub = font_small.render("ESPACE pour Menu", True, WHITE)
                    screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
                    screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()