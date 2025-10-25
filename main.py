# maze_29/main.py
import random
import pygame

# ----------------
# 迷路サイズと描画設定
# ----------------
ROWS, COLS = 31, 31
CELL = 20
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FPS = 60

# ----------------
# 淡く白っぽい水色トーン（全体を柔らかく）
# ----------------
PATH_BG = (250, 252, 255)     # ほぼ白に近い淡い水色（背景・道）
WALL    = (215, 225, 255)     # やわらかいパステルブルー（壁）
WALL_HI = (230, 238, 255)     # 壁のハイライト
SHADOW  = (0, 0, 0, 25)       # ごく淡い影
PLAYER  = (150, 205, 255)     # 水色（プレイヤー）
PLAYER_OUTLINE = (255, 255, 255)
GOALC   = (255, 190, 200)     # 淡い赤（ピンク寄り、ゴール）
TEXT    = (40, 45, 60)

SPEED  = 3.0
RADIUS = CELL // 2.3          # プレイヤー少し大きめ

# ----------------
# 日本語フォント（文字化け防止）
# ----------------
def jp_font(size):
    path = pygame.font.match_font('meiryo,ms gothic,yu gothic,arial unicode ms')
    return pygame.font.Font(path, size)

# ----------------
# 迷路生成（深さ優先法）
# ----------------
def generate_maze(rows, cols):
    maze = [[1 for _ in range(cols)] for _ in range(rows)]
    sr, sc = 1, 1
    maze[sr][sc] = 0
    stack = [(sr, sc)]
    dirs = [(-2,0),(2,0),(0,-2),(0,2)]
    while stack:
        r, c = stack[-1]
        random.shuffle(dirs)
        carved = False
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows-1 and 1 <= nc < cols-1 and maze[nr][nc] == 1:
                maze[nr][nc] = 0
                maze[r + dr//2][c + dc//2] = 0
                stack.append((nr, nc))
                carved = True
                break
        if not carved:
            stack.pop()
    maze[1][1] = 0
    maze[rows-2][cols-2] = 0
    return maze

# ----------------
# 壁リスト（当たり判定用）
# ----------------
def walls_from_maze(maze):
    walls = []
    for r, row in enumerate(maze):
        for c, v in enumerate(row):
            if v == 1:
                walls.append(pygame.Rect(c*CELL-1, r*CELL-1, CELL+2, CELL+2))
    return walls

# ----------------
# 衝突つき移動
# ----------------
def move_with_collision(px, py, vx, vy, walls):
    new_x = px + vx
    prect = pygame.Rect(new_x - RADIUS, py - RADIUS, RADIUS*2, RADIUS*2)
    for w in walls:
        if prect.colliderect(w):
            if vx > 0: new_x = w.left - RADIUS
            elif vx < 0: new_x = w.right + RADIUS
            break

    new_y = py + vy
    prect = pygame.Rect(new_x - RADIUS, new_y - RADIUS, RADIUS*2, RADIUS*2)
    for w in walls:
        if prect.colliderect(w):
            if vy > 0: new_y = w.top - RADIUS
            elif vy < 0: new_y = w.bottom + RADIUS
            break
    return new_x, new_y

# ----------------
# 描画
# ----------------
def draw_maze(screen, walls):
    screen.fill(PATH_BG)
    shadow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    wall_surf   = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    br = max(6, CELL // 3)
    for w in walls:
        # 壁の影と本体を淡く描画
        sh = w.move(2, 2)
        pygame.draw.rect(shadow_surf, SHADOW, sh, border_radius=br)
        pygame.draw.rect(wall_surf, WALL, w, border_radius=br)
        top = pygame.Rect(w.left, w.top, w.width, max(4, w.height//8))
        pygame.draw.rect(wall_surf, WALL_HI, top, border_radius=min(br, 4))
    screen.blit(shadow_surf, (0, 0))
    screen.blit(wall_surf, (0, 0))

def draw_goal(screen):
    gr, gc = ROWS-2, COLS-2
    rect = pygame.Rect(gc*CELL+5, gr*CELL+5, CELL-10, CELL-10)
    pygame.draw.rect(screen, GOALC, rect, border_radius=10)
    return rect

def draw_player(screen, px, py):
    pygame.draw.circle(screen, PLAYER, (int(px), int(py)), int(RADIUS))
    pygame.draw.circle(screen, PLAYER_OUTLINE, (int(px), int(py)), int(RADIUS), 2)

# ----------------
# メインループ
# ----------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("White Pastel Maze")
    clock = pygame.time.Clock()
    font  = jp_font(40)
    small = jp_font(20)

    maze = generate_maze(ROWS, COLS)
    walls = walls_from_maze(maze)

    start_r, start_c = 1, 1
    px = start_c*CELL + CELL//2
    py = start_r*CELL + CELL//2
    cleared = False

    while True:
        clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return

        keys = pygame.key.get_pressed()
        vx = vy = 0.0
        if not cleared:
            if keys[pygame.K_LEFT]:  vx -= SPEED
            if keys[pygame.K_RIGHT]: vx += SPEED
            if keys[pygame.K_UP]:    vy -= SPEED
            if keys[pygame.K_DOWN]:  vy += SPEED

        px, py = move_with_collision(px, py, vx, vy, walls)

        draw_maze(screen, walls)
        goal_rect = draw_goal(screen)
        draw_player(screen, px, py)

        if not cleared and goal_rect.collidepoint(px, py):
            cleared = True

        if cleared:
            msg = font.render("CLEAR!", True, TEXT)
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2,
                              HEIGHT//2 - msg.get_height()//2))
            tip = small.render("矢印キーで移動 / × で終了", True, TEXT)
            screen.blit(tip, (WIDTH//2 - tip.get_width()//2,
                              HEIGHT//2 + msg.get_height()//2 + 8))

        pygame.display.flip()

if __name__ == "__main__":
    main()
