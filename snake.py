import pygame
import random

# Инициализация Pygame
pygame.init()

# Константы
WIDTH, HEIGHT = 600, 600
GRID_SIZE = 30  # Размер клетки
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE
FPS = 10

# Цвета (используются для еды и фона, змея будет текстурированной)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Направления (векторы)
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class Snake:
    def __init__(self, head_img, body_img, tail_img):
        # Начальная позиция змеи (3 клетки в центре)
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [(start_x, start_y), (start_x-1, start_y), (start_x-2, start_y)]
        self.direction = RIGHT  # Текущее направление
        self.next_direction = RIGHT
        self.grow_flag = False
        
        # Спрайты (загружаются из внешних файлов)
        self.original_head = head_img
        self.original_body = body_img
        self.original_tail = tail_img
        
        # Спрайты для разных направлений (будут повернуты)
        self.head_sprites = {}
        self.body_sprites = {}
        self.tail_sprites = {}
        
        # Предварительно поворачиваем все спрайты для всех направлений
        for direction, angle in [(UP, 90), (DOWN, -90), (LEFT, 180), (RIGHT, 0)]:
            self.head_sprites[direction] = pygame.transform.rotate(self.original_head, angle)
            self.body_sprites[direction] = pygame.transform.rotate(self.original_body, angle)
            self.tail_sprites[direction] = pygame.transform.rotate(self.original_tail, angle)
    
    def change_direction(self, new_dir):
        # Запрещаем разворот на 180 градусов
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir
    
    def move(self):
        # Обновляем направление
        self.direction = self.next_direction
        
        # Двигаем голову
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        
        # Вставляем новую голову
        self.body.insert(0, new_head)
        
        # Если не нужно расти - удаляем хвост
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False
    
    def grow(self):
        self.grow_flag = True
    
    def check_collision(self):
        head = self.body[0]
        
        # Столкновение со стенами
        if head[0] < 0 or head[0] >= GRID_WIDTH or head[1] < 0 or head[1] >= GRID_HEIGHT:
            return True
        
        # Столкновение с собственным телом (игнорируем голову)
        if head in self.body[1:]:
            return True
        
        return False
    
    def draw(self, screen):
        for i, segment in enumerate(self.body):
            x, y = segment
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            
            if i == 0:  # Голова
                sprite = self.head_sprites[self.direction]
            elif i == len(self.body) - 1:  # Хвост
                # Определяем направление хвоста (от предпоследнего к последнему)
                prev_segment = self.body[-2]
                tail_dir = (segment[0] - prev_segment[0], segment[1] - prev_segment[1])
                # Инвертируем направление для правильного отображения хвоста
                inv_tail_dir = (tail_dir[0] * -1, tail_dir[1] * -1)
                sprite = self.tail_sprites[inv_tail_dir]
            else:  # Тело
                # Определяем направление текущего сегмента
                prev_segment = self.body[i-1]
                next_segment = self.body[i+1]
                
                # Вектор от предыдущего к текущему
                dir_from_prev = (segment[0] - prev_segment[0], segment[1] - prev_segment[1])
                # Вектор от текущего к следующему
                dir_to_next = (next_segment[0] - segment[0], next_segment[1] - segment[1])
                
                # Определяем тип сегмента тела (прямой или поворот)
                if dir_from_prev == dir_to_next:
                    # Прямой сегмент
                    sprite = self.body_sprites[dir_from_prev]
                else:
                    # Поворот - используем специальный спрайт для поворота
                    # Для простоты используем body_sprite с правильной ориентацией
                    # В реальной игре нужны отдельные спрайты для поворотов
                    sprite = self.body_sprites[dir_from_prev]
            
            screen.blit(sprite, rect)

class Food:
    def __init__(self, snake_body):
        self.position = self.randomize_position(snake_body)
    
    def randomize_position(self, snake_body):
        while True:
            pos = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
            if pos not in snake_body:
                return pos
    
    def draw(self, screen):
        rect = pygame.Rect(self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, RED, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)

def create_dummy_sprites():
    """Создает простые спрайты, если изображения не найдены"""
    size = GRID_SIZE
    
    # Голова (зеленый круг)
    head = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(head, GREEN, (size//2, size//2), size//2 - 2)
    pygame.draw.circle(head, BLACK, (size//3, size//3), 3)  # Глаз
    pygame.draw.circle(head, BLACK, (2*size//3, size//3), 3)  # Глаз
    
    # Тело (зеленый квадрат)
    body = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(body, GREEN, (2, 2, size-4, size-4))
    pygame.draw.rect(body, (0, 100, 0), (2, 2, size-4, size-4), 2)
    
    # Хвост (зеленый треугольник)
    tail = pygame.Surface((size, size), pygame.SRCALPHA)
    points = [(size//2, 2), (2, size-2), (size-2, size-2)]
    pygame.draw.polygon(tail, GREEN, points)
    
    return head, body, tail

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Змейка со спрайтами")
    clock = pygame.time.Clock()
    
    # Пытаемся загрузить изображения, если их нет - создаем заглушки
    try:
        head_img = pygame.image.load("snake_head.png").convert_alpha()
        body_img = pygame.image.load("snake_body.png").convert_alpha()
        tail_img = pygame.image.load("snake_tail.png").convert_alpha()
        
        # Масштабируем до размера клетки
        head_img = pygame.transform.scale(head_img, (GRID_SIZE, GRID_SIZE))
        body_img = pygame.transform.scale(body_img, (GRID_SIZE, GRID_SIZE))
        tail_img = pygame.transform.scale(tail_img, (GRID_SIZE, GRID_SIZE))
    except:
        print("Изображения не найдены, используются заглушки")
        head_img, body_img, tail_img = create_dummy_sprites()
    
    snake = Snake(head_img, body_img, tail_img)
    food = Food(snake.body)
    
    running = True
    game_over = False
    score = 0
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_over:
                    # Перезапуск игры
                    snake = Snake(head_img, body_img, tail_img)
                    food = Food(snake.body)
                    game_over = False
                    score = 0
                else:
                    if event.key == pygame.K_UP:
                        snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        snake.change_direction(RIGHT)
        
        if not game_over:
            snake.move()
            
            # Проверка столкновений
            if snake.check_collision():
                game_over = True
            
            # Проверка съедания еды
            if snake.body[0] == food.position:
                snake.grow()
                food = Food(snake.body)
                score += 1
                
                # Увеличиваем скорость с каждым 5-м очком
                
            
            # Отрисовка
            screen.fill(BLACK)
            snake.draw(screen)
            food.draw(screen)
            
            # Отображение счета
            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Счет: {score}", True, WHITE)
            screen.blit(score_text, (10, 10))
            
        else:
            # Экран Game Over
            screen.fill(BLACK)
            font_big = pygame.font.Font(None, 72)
            font_small = pygame.font.Font(None, 36)
            
            game_over_text = font_big.render("GAME OVER", True, RED)
            score_text = font_small.render(f"Ваш счет: {score}", True, WHITE)
            restart_text = font_small.render("Нажмите любую клавишу для рестарта", True, WHITE)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//3))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, 2*HEIGHT//3))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()

if __name__ == "__main__":
    main()