import random
import tkinter as tk
from tkinter import messagebox

N, CELL = 8, 64

BLACK, WHITE, EMPTY = 1, -1, 0
DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

WEIGHTS = [
    [100, -25, 10, 5, 5, 10, -25, 100],
    [-25, -50, -2, -2, -2, -2, -50, -25],
    [10, -2, -1, -1, -1, -1, -2, 10],
    [5, -2, -1, -1, -1, -1, -2, 5],
    [5, -2, -1, -1, -1, -1, -2, 5],
    [10, -2, -1, -1, -1, -1, -2, 10],
    [-25, -50, -2, -2, -2, -2, -50, -25],
    [100, -25, 10, 5, 5, 10, -25, 100],
]


# --- 1. Game Rules ---
#get_flips function doesn't flip any piece it just returns a list of the pieces that will be flipped
# r is the row number , c is the collum number ,player is black if 1 else white
def get_flips(board, r, c, player):
    #checks if the row and collum number is in the board boarder
    if not (0 <= r < N and 0 <= c < N) or board[r][c] != EMPTY:
        return []
    flips = []
    #checks the pieces in each direction of DIRS if they will flip
    for dr, dc in DIRS:
        line, nr, nc = [], r + dr, c + dc
        #the check of the flipped pieces and adding them to the line list and initialize the next one to be checked
        while 0 <= nr < N and 0 <= nc < N and board[nr][nc] == -player:
            line.append((nr, nc))
            nr, nc = nr + dr, nc + dc
            #checks if the next place is still in the board and the line isn't empty
        if line and 0 <= nr < N and 0 <= nc < N and board[nr][nc] == player:
            flips.extend(line)
    return flips


def valid_moves(board, player):
    result = {}
    #go to every cell on the board and call get_flips if it returns a list so the move if valid and adds it to the result
    for r in range(N):
        for c in range(N):
            f = get_flips(board, r, c, player)
            if f:
                result[(r, c)] = f
    return result


def apply_move(board, r, c, player, flips):
    #create a new board and append every row to it and add the new piece then make the flips
    nb = []
    for row in board:
        nb.append(row[:])
    nb[r][c] = player
    # fr is the row flip ,fc is the collum flip
    for fr, fc in flips:
        nb[fr][fc] = player
    return nb

# --- 2. AI (Evaluation + Minimax with Alpha-Beta Pruning) ---
def evaluate(board):
    #calculate the number of black piece in b , white piece in w ,black moves in bm , white move in wm
    b = sum(row.count(BLACK) for row in board)
    w = sum(row.count(WHITE) for row in board)
    bm, wm = len(valid_moves(board, BLACK)), len(valid_moves(board, WHITE))
    #if there is no move at all return evaluation
    if bm == 0 and wm == 0:
        #Multiplying by 10000 inflates this into a huge score — far bigger than anything the mid-game formula below could ever produce.
        return (w - b) * 10000
    #evaluate which piece has stronger position
    pos = sum(WEIGHTS[r][c] * -board[r][c] for r in range(N) for c in range(N))
    #how favorably the pieces are positioned, purely based on static square values — ignoring piece count or mobility.
    return pos + 8 * (wm - bm) + (2 if b + w > 50 else 0.5) * (w - b)


def minimax(board, depth, maximizing, alpha=-1e9, beta=1e9):
    #check whose turn it actually is (WHITE or BLACK) based on the maximizing flag, then finds every legal move for that player.
    player = WHITE if maximizing else BLACK
    moves = valid_moves(board, player)

    if depth == 0 or (not moves and not valid_moves(board, -player)):
        return evaluate(board), None
    if not moves:
        return minimax(board, depth - 1, not maximizing, alpha, beta)[0], None

    ordered = sorted(moves, key=lambda m: WEIGHTS[m[0]][m[1]], reverse=True)
    best, val = ordered[0], (-1e9 if maximizing else 1e9)
    for m in ordered:
        score, _ = minimax(apply_move(board, m[0], m[1], player, moves[m]),depth - 1, not maximizing, alpha, beta)
        if (maximizing and score > val) or (not maximizing and score < val):
            val, best = score, m
        if maximizing:
            alpha = max(alpha, val)
        else:
            beta = min(beta, val)
        if beta <= alpha: break
    return val, best


# --- 3. GUI ---
class Othello:
    def __init__(self, root):
        # self.root: The main Tkinter window. self.job: Stores a scheduled task. self.last: Stores the position of the last move.
        self.root, self.job, self.last = root, None, None
        #window title & cancel the window resize
        root.title("Othello")
        root.resizable(False, False)
        #create a frame around the bar key and the key itself
        bar = tk.Frame(root)
        bar.pack(pady=6)
        #saves the last button pressed
        self.btns = {}
        #create the key itself with the name of every on and the space between them
        for key, name in [("pvp", "2 Players"), ("beginner", "Beginner"),
                          ("medium", "Medium"), ("advanced", "Advanced")]:
            #call the button function that is activated k
            b = tk.Button(bar, text=name, width=9, command=lambda k=key: self.start(k))
            b.pack(side=tk.LEFT, padx=4)
            self.btns[key] = b
        #create the game board and set the color and cell size
        self.canvas = tk.Canvas(root, width=N * CELL, height=N * CELL, bg="#143328")
        self.canvas.pack(padx=10)
        #every click the player make send to the function click as coordinate
        self.canvas.bind("<Button-1>", self.click)
        #adds the label under the board
        self.status = tk.Label(root, font=("Arial", 11, "bold"))
        self.status.pack(pady=6)
        #the default value of the game
        self.start("medium")

    def start(self, mode):
        #if there is a previous game this cancel it then he restarts the values of job,mode, last,turn
        if self.job:
            self.root.after_cancel(self.job)
        self.mode, self.turn, self.job, self.last = mode, BLACK, None, None
        #change the color of the active button
        for k, b in self.btns.items():
            b.config(bg="#10b981" if k == mode else "#e2e8f0")
        #initialize the board
        self.board = [[EMPTY] * N for _ in range(N)]
        self.board[3][3] = self.board[4][4] = WHITE
        self.board[3][4] = self.board[4][3] = BLACK
        self.update()

    def click(self, e):
        #in waiting of the AI to play it makes the player unable to click the board
        if self.job:return
        #set the row and collum coordinate
        r, c = e.y // CELL, e.x // CELL
        # then it play this move and see what will be flipped and update the board and make it the other player turn
        flips = get_flips(self.board, r, c, self.turn)
        if flips:
            self.board = apply_move(self.board, r, c, self.turn, flips)
            self.last = (r, c)
            self.turn = -self.turn
            self.update()

    def update(self):
        self.job = None
        self.draw()
        #calculate the black move and white move ,black pieces and white pieces and set the score
        bm, wm = valid_moves(self.board, BLACK), valid_moves(self.board, WHITE)
        b, w = sum(r.count(BLACK) for r in self.board), sum(r.count(WHITE) for r in self.board)
        score = f"Black: {b} | White: {w}"
        #there is no black or white move -> calculate the winer ->update the result and the winner name  at the button
        if not bm and not wm:
            res = "Black Wins!" if b > w else "White Wins!" if w > b else "Draw!"
            self.status.config(text=f"{score} — {res}")
            messagebox.showinfo("Game Over", f"{res} ({b}-{w})")
        #see how is turn now and if it has no moves it turns to the other player
        elif not (bm if self.turn == BLACK else wm):
            self.status.config(text=f"{score} — No moves, passing...")
            self.turn = -self.turn
            self.job = self.root.after(800, self.update)
        elif self.mode != "pvp" and self.turn == WHITE:
            self.status.config(text=f"{score} — AI thinking...")
            self.job = self.root.after(500, self.ai_move)
        #it updates the label at the button
        else:
            who = "Black" if self.turn == BLACK else "White"
            self.status.config(text=f"{score} — {who}'s Turn")

    def ai_move(self):

        self.job = None
        #get the valid moves in the board
        moves = valid_moves(self.board, WHITE)
        #it makes the AI chooses the worst move 50 % of the times
        if self.mode == "beginner":  # ~90% human win
            m = min(moves, key=lambda m: WEIGHTS[m[0]][m[1]]) if random.random() < 0.5 else random.choice(list(moves))
        #it makes the AI chooses the worst move 40% of the times, and it makes the minmax funtion think in 2 depth
        elif self.mode == "medium":  # ~50% human win
            m = minimax(self.board, 2, True)[1] if random.random() < 0.6 else random.choice(list(moves))
        #it makes the AI chooses the worst move 5% of the times, and it makes the minmax funtion think in 8 depth
        else:  # ~5% human win (depth 4 + exact endgame)
            empty = sum(row.count(EMPTY) for row in self.board)
            m = minimax(self.board, 8 if empty <= 8 else 4, True)[1]
        #then it update the board and makes black play next
        self.board = apply_move(self.board, m[0], m[1], WHITE, moves[m])
        self.last = m
        self.turn = BLACK
        self.update()

    def draw(self):
        #delete all the previous shapes on the board
        self.canvas.delete("all")
        #draw the hint on the board
        legal = valid_moves(self.board, self.turn) if (self.mode == "pvp" or self.turn == BLACK) else {}
        #draw the boarder and fill the cell color
        for r in range(N):
            for c in range(N):
                x1, y1, x2, y2 = c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL
                self.canvas.create_rectangle(x1, y1, x2, y2, fill="#146c43", outline="#0a3622")
                #any occupied cell it draws the disk as an oval away from the boarder by 6 px
                p = self.board[r][c]
                if p != EMPTY:
                    self.canvas.create_oval(x1 + 6, y1 + 6, x2 - 6, y2 - 6, fill="black" if p == BLACK else "white")
                    #if this piece is the last one make a red dot on it
                    if (r, c) == self.last:
                        self.canvas.create_oval(x1 + 27, y1 + 27, x2 - 27, y2 - 27, fill="#ef4444", outline="")
                # if it's empty and legal move then draw a green dot on it
                elif (r, c) in legal:
                    self.canvas.create_oval(x1 + 27, y1 + 27, x2 - 27, y2 - 27, fill="#86efac", outline="")


if __name__ == "__main__":
    root = tk.Tk()
    Othello(root)
    root.mainloop()