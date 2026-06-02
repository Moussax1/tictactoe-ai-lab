import pygame
import sys
import time
import random
import copy

# --- CONFIGURATION ---
DIFFICULTY_EASY = 0
DIFFICULTY_HARD = 1
DIFFICULTY_LEVELS = {DIFFICULTY_EASY: "Easy", DIFFICULTY_HARD: "Hard"}

THEME_DARK = 0
THEME_LIGHT = 1
THEME_NAMES = {THEME_DARK: "Dark", THEME_LIGHT: "Light"}

# --- CORE LOGIC ---

def make_list_of_free_fields(board):
    return [(r, c) for r in range(3) for c in range(3) if board[r][c] not in ["O", "X"]]

def victory_for(board, sign):
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] == sign: return True
        if board[0][i] == board[1][i] == board[2][i] == sign: return True
    if board[0][0] == board[1][1] == board[2][2] == sign: return True
    if board[0][2] == board[1][1] == board[2][0] == sign: return True
    return False

def get_winning_line(board, sign):
    for row in range(3):
        if board[row][0] == board[row][1] == board[row][2] == sign:
            return ((0, row * SQUARE_SIZE + SQUARE_SIZE // 2), (BOARD_WIDTH, row * SQUARE_SIZE + SQUARE_SIZE // 2))
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] == sign:
            return ((col * SQUARE_SIZE + SQUARE_SIZE // 2, 0), (col * SQUARE_SIZE + SQUARE_SIZE // 2, BOARD_HEIGHT))
    if board[0][0] == board[1][1] == board[2][2] == sign:
        return ((0, 0), (BOARD_WIDTH, BOARD_HEIGHT))
    if board[0][2] == board[1][1] == board[2][0] == sign:
        return ((0, BOARD_HEIGHT), (BOARD_WIDTH, 0))
    return None

# --- OPENING BOOK (Hard-coded optimal first moves) ---
def get_book_move(board, free_count, ai_sign, player_sign):
    if ai_sign != 'X' or player_sign != 'O':
        return None
    if free_count == 9 and board[1][1] == '5':
        return (1, 1)
    if free_count == 7 and board[1][1] == 'X' and board[0][0] == '1':
        return (2, 2)
    return None

# --- MOVE ORDERING HEURISTIC ---
CENTER_PRIORITY = [(1, 1), (0, 1), (1, 0), (1, 2), (2, 1), (0, 0), (0, 2), (2, 0), (2, 2)]

def get_ordered_moves(board):
    free = make_list_of_free_fields(board)
    return sorted(free, key=lambda pos: CENTER_PRIORITY.index(pos) if pos in CENTER_PRIORITY else 9)

def minimax(board, depth, is_maximizing):
    count = 1

    if victory_for(board, AI_SIGN):
        return 10 - depth, count
    if victory_for(board, PLAYER_SIGN):
        return depth - 10, count
    if not make_list_of_free_fields(board):
        return 0, count

    if is_maximizing:
        best_score = -float('inf')
        for (r, c) in get_ordered_moves(board):
            b = copy.deepcopy(board)
            b[r][c] = AI_SIGN
            score, c2 = minimax(b, depth + 1, False)
            count += c2
            best_score = max(score, best_score)
    else:
        best_score = float('inf')
        for (r, c) in get_ordered_moves(board):
            b = copy.deepcopy(board)
            b[r][c] = PLAYER_SIGN
            score, c2 = minimax(b, depth + 1, True)
            count += c2
            best_score = min(score, best_score)

    return best_score, count

def alphabeta(board, depth, alpha, beta, is_maximizing):
    count = 1

    if victory_for(board, AI_SIGN):
        return 10 - depth, count
    if victory_for(board, PLAYER_SIGN):
        return depth - 10, count
    if not make_list_of_free_fields(board):
        return 0, count

    if is_maximizing:
        best_score = -float('inf')
        for (r, c) in get_ordered_moves(board):
            b = copy.deepcopy(board)
            b[r][c] = AI_SIGN
            score, c2 = alphabeta(b, depth + 1, alpha, beta, False)
            count += c2
            best_score = max(score, best_score)
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
    else:
        best_score = float('inf')
        for (r, c) in get_ordered_moves(board):
            b = copy.deepcopy(board)
            b[r][c] = PLAYER_SIGN
            score, c2 = alphabeta(b, depth + 1, alpha, beta, True)
            count += c2
            best_score = min(score, best_score)
            beta = min(beta, best_score)
            if beta <= alpha:
                break

    return best_score, count

def random_move(board):
    free = make_list_of_free_fields(board)
    return random.choice(free) if free else None

# --- PYGAME SETTINGS ---

BOARD_WIDTH = 600
BOARD_HEIGHT = 600
SIDEBAR_WIDTH = 260
UI_HEIGHT = 160

WINDOW_WIDTH = BOARD_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT + UI_HEIGHT 

LINE_WIDTH = 10
BOARD_ROWS, BOARD_COLS = 3, 3
SQUARE_SIZE = BOARD_WIDTH // BOARD_COLS
CIRCLE_RADIUS = SQUARE_SIZE // 3
CIRCLE_WIDTH = 15
CROSS_WIDTH = 25
SPACE = SQUARE_SIZE // 4

KEY_TO_CELL = {
    pygame.K_1: (2, 0), pygame.K_2: (2, 1), pygame.K_3: (2, 2),
    pygame.K_4: (1, 0), pygame.K_5: (1, 1), pygame.K_6: (1, 2),
    pygame.K_7: (0, 0), pygame.K_8: (0, 1), pygame.K_9: (0, 2),
}

THEMES = {
    THEME_DARK: {
        'BG': (28, 30, 38),
        'UI_BG': (20, 22, 28),
        'LINE': (43, 45, 53),
        'CIRCLE': (0, 210, 203),
        'CROSS': (235, 84, 116),
        'SHADOW': (15, 15, 20),
        'HOVER': (20, 90, 95),
        'TEXT': (200, 200, 200),
        'EVAL': (140, 140, 160),
    },
    THEME_LIGHT: {
        'BG': (240, 240, 245),
        'UI_BG': (220, 220, 230),
        'LINE': (150, 150, 160),
        'CIRCLE': (0, 150, 180),
        'CROSS': (200, 50, 80),
        'SHADOW': (200, 200, 200),
        'HOVER': (180, 220, 230),
        'TEXT': (50, 50, 50),
        'EVAL': (100, 100, 120),
    }
}

current_theme = THEME_DARK
colors = THEMES[current_theme]

def create_game_font(candidates, size, bold=False):
    for name in candidates:
        matched = pygame.font.match_font(name, bold=bold)
        if matched:
            return pygame.font.Font(matched, size)
    return pygame.font.Font(None, size)


def main():
    global screen, current_theme, colors
    global GAME_OVER_FONT, UI_FONT, SCORE_FONT, SMALL_FONT, LABEL_FONT
    global board, scores, last_evaluation_count, last_eval_time
    global use_alpha_beta, difficulty, ai_goes_first, PLAYER_SIGN, AI_SIGN
    global target_eval, current_eval, game_history, thinking_animation
    global player_turn, game_over, winner, status_msg, clock

    pygame.init()

    GAME_OVER_FONT = create_game_font(['impact', 'showcardgothic', 'arialblack'], 58, bold=True)
    UI_FONT = create_game_font(['impact', 'bahnschrift', 'trebuchetms'], 30, bold=True)
    SCORE_FONT = create_game_font(['bahnschrift', 'segoeui', 'trebuchetms'], 22, bold=True)
    SMALL_FONT = create_game_font(['consolas', 'couriernew', 'segoeui'], 18)
    LABEL_FONT = create_game_font(['bahnschrift', 'verdana', 'arial'], 16, bold=True)

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('Advanced Tic-Tac-Toe AI')

    board = [[str(3 * i + j + 1) for j in range(3)] for i in range(3)]
    scores = {'Human': 0, 'AI': 0, 'Ties': 0}
    last_evaluation_count = 0
    last_eval_time = 0.0
    use_alpha_beta = True
    difficulty = DIFFICULTY_HARD
    ai_goes_first = False
    PLAYER_SIGN = 'O'
    AI_SIGN = 'X'
    target_eval = 0.0
    current_eval = 0.0
    game_history = []
    thinking_animation = 0

    player_turn = not ai_goes_first
    game_over = False
    winner = None
    status_msg = "Your Turn!"
    clock = pygame.time.Clock()

    def update_colors():
        global colors
        colors = THEMES[current_theme]

    def blit_text_with_shadow(text, font, color, x, y, shadow_offset=2):
        shadow = font.render(text, True, (0, 0, 0))
        screen.blit(shadow, (x + shadow_offset, y + shadow_offset))
        surface = font.render(text, True, color)
        screen.blit(surface, (x, y))
        return surface

    def fit_text_to_width(text, font, max_width):
        if font.size(text)[0] <= max_width:
            return text
        trimmed = text
        while trimmed and font.size(trimmed + "...")[0] > max_width:
            trimmed = trimmed[:-1]
        return (trimmed + "...") if trimmed else ""

    def draw_board_backdrop():
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                x = col * SQUARE_SIZE
                y = row * SQUARE_SIZE
                tone = 10 if (row + col) % 2 == 0 else 0
                cell_color = (
                    min(255, colors['BG'][0] + tone),
                    min(255, colors['BG'][1] + tone),
                    min(255, colors['BG'][2] + tone),
                )
                pygame.draw.rect(screen, cell_color, (x, y, SQUARE_SIZE, SQUARE_SIZE))
        pygame.draw.rect(screen, colors['LINE'], (0, 0, BOARD_WIDTH, BOARD_HEIGHT), 3)

    def draw_lines():
        pygame.draw.line(screen, colors['LINE'], (0, SQUARE_SIZE), (BOARD_WIDTH, SQUARE_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, colors['LINE'], (0, 2 * SQUARE_SIZE), (BOARD_WIDTH, 2 * SQUARE_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, colors['LINE'], (SQUARE_SIZE, 0), (SQUARE_SIZE, BOARD_HEIGHT), LINE_WIDTH)
        pygame.draw.line(screen, colors['LINE'], (2 * SQUARE_SIZE, 0), (2 * SQUARE_SIZE, BOARD_HEIGHT), LINE_WIDTH)

    def draw_figures():
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                center_x = int(col * SQUARE_SIZE + SQUARE_SIZE // 2)
                center_y = int(row * SQUARE_SIZE + SQUARE_SIZE // 2)
                if board[row][col] == 'O':
                    pygame.draw.circle(screen, colors['SHADOW'], (center_x + 5, center_y + 5), CIRCLE_RADIUS, CIRCLE_WIDTH)
                    pygame.draw.circle(screen, colors['CIRCLE'], (center_x, center_y), CIRCLE_RADIUS, CIRCLE_WIDTH)
                elif board[row][col] == 'X':
                    start_desc = (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SPACE)
                    end_desc = (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE)
                    start_asc = (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE)
                    end_asc = (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SPACE)
                    pygame.draw.line(screen, colors['SHADOW'], (start_desc[0]+5, start_desc[1]+5), (end_desc[0]+5, end_desc[1]+5), CROSS_WIDTH)
                    pygame.draw.line(screen, colors['SHADOW'], (start_asc[0]+5, start_asc[1]+5), (end_asc[0]+5, end_asc[1]+5), CROSS_WIDTH)
                    pygame.draw.line(screen, colors['CROSS'], start_desc, end_desc, CROSS_WIDTH)
                    pygame.draw.line(screen, colors['CROSS'], start_asc, end_asc, CROSS_WIDTH)

    def draw_hover():
        if not game_over and player_turn:
            mouseX, mouseY = pygame.mouse.get_pos()
            if mouseY < BOARD_HEIGHT and mouseX < BOARD_WIDTH:
                hover_row = mouseY // SQUARE_SIZE
                hover_col = mouseX // SQUARE_SIZE
                if (hover_row, hover_col) in make_list_of_free_fields(board):
                    center_x = int(hover_col * SQUARE_SIZE + SQUARE_SIZE // 2)
                    center_y = int(hover_row * SQUARE_SIZE + SQUARE_SIZE // 2)
                    if PLAYER_SIGN == 'O':
                        pygame.draw.circle(screen, colors['HOVER'], (center_x, center_y), CIRCLE_RADIUS, CIRCLE_WIDTH)
                    else:
                        start_desc = (hover_col * SQUARE_SIZE + SPACE, hover_row * SQUARE_SIZE + SPACE)
                        end_desc = (hover_col * SQUARE_SIZE + SQUARE_SIZE - SPACE, hover_row * SQUARE_SIZE + SQUARE_SIZE - SPACE)
                        start_asc = (hover_col * SQUARE_SIZE + SPACE, hover_row * SQUARE_SIZE + SQUARE_SIZE - SPACE)
                        end_asc = (hover_col * SQUARE_SIZE + SQUARE_SIZE - SPACE, hover_row * SQUARE_SIZE + SPACE)
                        pygame.draw.line(screen, colors['HOVER'], start_desc, end_desc, CROSS_WIDTH)
                        pygame.draw.line(screen, colors['HOVER'], start_asc, end_asc, CROSS_WIDTH)

    def draw_eval_bar():
        card_x = BOARD_WIDTH + 10
        card_y = 10
        card_w = SIDEBAR_WIDTH - 20
        card_h = 180
        pygame.draw.rect(screen, colors['BG'], (card_x, card_y, card_w, card_h), border_radius=10)
        pygame.draw.rect(screen, colors['LINE'], (card_x, card_y, card_w, card_h), 2, border_radius=10)
        blit_text_with_shadow("POSITION EVAL", LABEL_FONT, colors['TEXT'], card_x + 10, card_y + 8)

        bar_x = BOARD_WIDTH + 30
        bar_y = 36
        bar_w = 40
        bar_h = 140

        percentage = (current_eval + 10) / 20.0
        percentage = max(0.0, min(1.0, percentage))
        ai_height = int(bar_h * percentage)

        pygame.draw.rect(screen, colors['CROSS'], (bar_x, bar_y, bar_w, ai_height))
        pygame.draw.rect(screen, colors['CIRCLE'], (bar_x, bar_y + ai_height, bar_w, bar_h - ai_height))

        center_y = bar_y + (bar_h // 2)
        pygame.draw.line(screen, (255, 255, 255), (bar_x - 5, center_y), (bar_x + bar_w + 5, center_y), 3)
        blit_text_with_shadow("AI +10", SMALL_FONT, colors['CROSS'], card_x + 78, bar_y - 4)
        blit_text_with_shadow("0", SMALL_FONT, colors['TEXT'], card_x + 78, center_y - 9)
        blit_text_with_shadow("YOU -10", SMALL_FONT, colors['CIRCLE'], card_x + 78, bar_y + bar_h - 18)

    def draw_sidebar():
        pygame.draw.rect(screen, colors['UI_BG'], (BOARD_WIDTH, 0, SIDEBAR_WIDTH, BOARD_HEIGHT))

        panel_x = BOARD_WIDTH + 12
        panel_w = SIDEBAR_WIDTH - 24
        y = 200

        pygame.draw.rect(screen, colors['BG'], (panel_x, y, panel_w, 150), border_radius=10)
        pygame.draw.rect(screen, colors['LINE'], (panel_x, y, panel_w, 150), 2, border_radius=10)
        blit_text_with_shadow("SETTINGS", LABEL_FONT, colors['EVAL'], panel_x + 10, y + 8)
        blit_text_with_shadow(f"Diff: {DIFFICULTY_LEVELS[difficulty]}", SCORE_FONT, colors['CIRCLE'], panel_x + 10, y + 32)
        blit_text_with_shadow(f"Algo: {'ALPHA-BETA' if use_alpha_beta else 'MINIMAX'}", SMALL_FONT, colors['EVAL'], panel_x + 10, y + 62)
        blit_text_with_shadow(f"Theme: {THEME_NAMES[current_theme]}", SMALL_FONT, colors['TEXT'], panel_x + 10, y + 84)
        blit_text_with_shadow(f"First: {'AI' if ai_goes_first else 'You'}", SMALL_FONT, colors['EVAL'], panel_x + 10, y + 106)
        blit_text_with_shadow(f"You: {PLAYER_SIGN}  AI: {AI_SIGN}", SMALL_FONT, colors['CROSS'], panel_x + 10, y + 128)

        y = 390
        pygame.draw.rect(screen, colors['BG'], (panel_x, y, panel_w, 110), border_radius=10)
        pygame.draw.rect(screen, colors['LINE'], (panel_x, y, panel_w, 110), 2, border_radius=10)
        blit_text_with_shadow("PERFORMANCE", LABEL_FONT, colors['EVAL'], panel_x + 10, y + 8)
        blit_text_with_shadow(f"Evals: {last_evaluation_count:,}", SCORE_FONT, colors['CROSS'], panel_x + 10, y + 34)
        blit_text_with_shadow(f"Time: {last_eval_time:.2f}s", SMALL_FONT, colors['TEXT'], panel_x + 10, y + 66)

        y = 510
        pygame.draw.rect(screen, colors['BG'], (panel_x, y, panel_w, 84), border_radius=10)
        pygame.draw.rect(screen, colors['LINE'], (panel_x, y, panel_w, 84), 2, border_radius=10)
        blit_text_with_shadow("SCORES", LABEL_FONT, colors['EVAL'], panel_x + 10, y + 8)
        score_line = f"W: {scores['Human']}   L: {scores['AI']}   D: {scores['Ties']}"
        score_line = fit_text_to_width(score_line, SMALL_FONT, panel_w - 20)
        blit_text_with_shadow(score_line, SMALL_FONT, colors['TEXT'], panel_x + 10, y + 34)

        last_move = game_history[-1] if game_history else "Recent: -"
        last_move = fit_text_to_width(f"Recent: {last_move}", SMALL_FONT, panel_w - 20)
        blit_text_with_shadow(last_move, SMALL_FONT, colors['EVAL'], panel_x + 10, BOARD_HEIGHT - 26)

    def draw_ui_panel(status_text):
        pygame.draw.rect(screen, colors['UI_BG'], (0, BOARD_HEIGHT, WINDOW_WIDTH, UI_HEIGHT))
        pygame.draw.line(screen, colors['LINE'], (0, BOARD_HEIGHT), (WINDOW_WIDTH, BOARD_HEIGHT), 3)
        pygame.draw.rect(screen, colors['BG'], (8, BOARD_HEIGHT + 8, WINDOW_WIDTH - 16, UI_HEIGHT - 16), border_radius=10)

        y = BOARD_HEIGHT + 18
        left_width = BOARD_WIDTH - 28
        line1 = fit_text_to_width("R Reset   A Algo   D Diff   T Theme   F First   S Symbol", SMALL_FONT, left_width)
        line2 = fit_text_to_width("Play with mouse or keyboard keys 1-9", SMALL_FONT, left_width)
        blit_text_with_shadow(line1, SMALL_FONT, colors['TEXT'], 14, y)
        blit_text_with_shadow(line2, SMALL_FONT, colors['EVAL'], 14, y + 24)

        status_color = colors['TEXT']
        if "AI" in status_text:
            status_color = colors['CROSS']
        elif "Your" in status_text or "You" in status_text:
            status_color = colors['CIRCLE']

        status_box_x = 14
        status_box_y = BOARD_HEIGHT + 68
        status_box_w = BOARD_WIDTH - 28
        status_box_h = 40
        pygame.draw.rect(screen, colors['UI_BG'], (status_box_x, status_box_y, status_box_w, status_box_h), border_radius=8)
        pygame.draw.rect(screen, colors['LINE'], (status_box_x, status_box_y, status_box_w, status_box_h), 2, border_radius=8)
        fitted_status = fit_text_to_width(status_text, SCORE_FONT, status_box_w - 24)
        blit_text_with_shadow(fitted_status, SCORE_FONT, status_color, status_box_x + 12, status_box_y + 8)

        # Moves box
        moves_box_x = BOARD_WIDTH + 14
        moves_box_y = BOARD_HEIGHT + 58
        moves_box_w = SIDEBAR_WIDTH - 28
        moves_box_h = 40
        pygame.draw.rect(screen, colors['UI_BG'], (moves_box_x, moves_box_y, moves_box_w, moves_box_h), border_radius=8)
        pygame.draw.rect(screen, colors['LINE'], (moves_box_x, moves_box_y, moves_box_w, moves_box_h), 2, border_radius=8)
        moves_text = f"Moves: {9 - len(make_list_of_free_fields(board))}/9"
        blit_text_with_shadow(moves_text, SMALL_FONT, colors['TEXT'], moves_box_x + 12, moves_box_y + 10)

    def push_history(entry):
        game_history.append(entry)
        if len(game_history) > 10:
            game_history.pop(0)

    def draw_game_over():
        if game_over and winner:
            if winner == 'Tie':
                text = "It's a Tie!"
            elif winner == AI_SIGN:
                text = "AI Wins!"
            else:
                text = "You Win!"
            text_surface = GAME_OVER_FONT.render(text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2))
            overlay = pygame.Surface((BOARD_WIDTH, 120))
            overlay.set_alpha(180)
            overlay.fill(colors['UI_BG'])
            screen.blit(overlay, (0, BOARD_HEIGHT // 2 - 60))
            screen.blit(text_surface, text_rect)

    def set_tie():
        global game_over, winner, target_eval, current_eval, status_msg
        game_over = True
        winner = 'Tie'
        target_eval = 0.0
        current_eval = 0.0
        scores['Ties'] += 1
        status_msg = "Game Over"

    def place_human_move(row, col):
        global board, game_over, winner, scores, target_eval, current_eval, status_msg, player_turn
        board[row][col] = PLAYER_SIGN
        push_history(f"You: ({row},{col})")
        if victory_for(board, PLAYER_SIGN):
            game_over = True
            winner = PLAYER_SIGN
            target_eval = -10.0
            current_eval = -10.0
            scores['Human'] += 1
            status_msg = "Game Over"
        elif not make_list_of_free_fields(board):
            set_tie()
        else:
            player_turn = False
            status_msg = "AI is calculating best move..."

    def best_move():
        global last_evaluation_count, target_eval, last_eval_time

        last_eval_time = 0.0
        free_count = len(make_list_of_free_fields(board))

        book_move = get_book_move(board, free_count, AI_SIGN, PLAYER_SIGN)
        if book_move and book_move in make_list_of_free_fields(board):
            last_evaluation_count = 0
            push_history(f"Book: {book_move}")
            return book_move

        if difficulty == DIFFICULTY_EASY:
            move = random_move(board)
            last_evaluation_count = 0
            push_history(f"Random: {move}")
            return move

        start_time = time.time()
        total_states = 0
        best_score = -float('inf')
        move = None

        for (r, c) in get_ordered_moves(board):
            b = copy.deepcopy(board)
            b[r][c] = AI_SIGN
            if use_alpha_beta:
                score, c2 = alphabeta(b, 0, -float('inf'), float('inf'), False)
            else:
                score, c2 = minimax(b, 0, False)
            total_states += c2
            if score > best_score:
                best_score = score
                move = (r, c)

        last_evaluation_count = total_states
        last_eval_time = time.time() - start_time
        target_eval = best_score
        push_history(f"Move: {move}")
        return move

    def reset_round():
        global board, game_over, player_turn, winner, game_history, last_evaluation_count, target_eval, status_msg
        board = [[str(3 * i + j + 1) for j in range(3)] for i in range(3)]
        game_over = False
        player_turn = not ai_goes_first
        winner = None
        game_history = []
        last_evaluation_count = 0
        target_eval = 0.0
        status_msg = "Your Turn!" if not ai_goes_first else "AI is calculating..."

    while True:
        current_eval += (target_eval - current_eval) * 0.05
        thinking_animation += 1

        if not player_turn and not game_over:
            dots = "." * ((thinking_animation % 30) // 10 + 1)
            display_status = f"AI Thinking{dots}"
        else:
            display_status = status_msg

        screen.fill(colors['BG'])
        draw_board_backdrop()
        draw_lines()
        draw_sidebar()
        draw_eval_bar()
        draw_hover()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_round()
                elif event.key == pygame.K_a:
                    use_alpha_beta = not use_alpha_beta
                elif event.key == pygame.K_d:
                    difficulty = 1 - difficulty
                elif event.key == pygame.K_t:
                    current_theme = 1 - current_theme
                    update_colors()
                elif event.key == pygame.K_f:
                    ai_goes_first = not ai_goes_first
                    reset_round()
                elif event.key == pygame.K_s:
                    if PLAYER_SIGN == 'O':
                        PLAYER_SIGN = 'X'
                        AI_SIGN = 'O'
                    else:
                        PLAYER_SIGN = 'O'
                        AI_SIGN = 'X'
                    reset_round()
                elif event.key in KEY_TO_CELL and player_turn and not game_over:
                    row, col = KEY_TO_CELL[event.key]
                    if (row, col) in make_list_of_free_fields(board):
                        place_human_move(row, col)

            if event.type == pygame.MOUSEBUTTONDOWN and not game_over and player_turn:
                mouseX, mouseY = event.pos
                if mouseY < BOARD_HEIGHT and mouseX < BOARD_WIDTH:
                    clicked_row = mouseY // SQUARE_SIZE
                    clicked_col = mouseX // SQUARE_SIZE
                    if (clicked_row, clicked_col) in make_list_of_free_fields(board):
                        place_human_move(clicked_row, clicked_col)

        if not player_turn and not game_over:
            screen.fill(colors['BG'])
            draw_board_backdrop()
            draw_lines()
            draw_eval_bar()
            draw_sidebar()
            draw_figures()
            draw_ui_panel(display_status)
            pygame.display.update()
            pygame.time.delay(300)

            if make_list_of_free_fields(board):
                move = best_move()
                if move:
                    board[move[0]][move[1]] = AI_SIGN
                    if victory_for(board, AI_SIGN):
                        game_over = True
                        winner = AI_SIGN
                        target_eval = 10.0
                        current_eval = 10.0
                        scores['AI'] += 1
                        status_msg = "Game Over"
                    else:
                        player_turn = True
                        status_msg = "Your Turn!"
                else:
                    set_tie()
            else:
                set_tie()

        if not game_over and not make_list_of_free_fields(board):
            set_tie()

        draw_figures()
        draw_ui_panel(display_status)

        if game_over:
            if winner in ['X', 'O']:
                win_line = get_winning_line(board, winner)
                if win_line:
                    line_color = colors['CIRCLE'] if winner == 'O' else colors['CROSS']
                    screen.set_clip(pygame.Rect(0, 0, BOARD_WIDTH, BOARD_HEIGHT))
                    pygame.draw.line(screen, line_color, win_line[0], win_line[1], 15)
                    screen.set_clip(None)
            draw_game_over()

        pygame.display.update()
        clock.tick(60)


if __name__ == '__main__':
    main()
