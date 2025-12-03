import tkinter as tk
from tkinter import messagebox, font, ttk
import random
import time
import json
import os

# ==========================================
# 1. Model 层 
# ==========================================
class SudokuBoard:
    def __init__(self):
        self.clear()

    def clear(self):
        self.board = [[0]*9 for _ in range(9)]
        self.solution = [[0]*9 for _ in range(9)]
        self.fixed_cells = set()
        self.notes_grid = [[set() for _ in range(9)] for _ in range(9)]
        self.history = []

    def generate(self, clue_count):
        self.board = [[0]*9 for _ in range(9)]
        self.notes_grid = [[set() for _ in range(9)] for _ in range(9)]
        self.history = []
        self._fill_board_backtrack()
        self.solution = [row[:] for row in self.board]
        remove_count = 81 - clue_count
        self._remove_digits(remove_count)
        self.fixed_cells = set()
        for r in range(9):
            for c in range(9):
                if self.board[r][c] != 0:
                    self.fixed_cells.add((r, c))

    def get_value(self, r, c): return self.board[r][c]
    def get_solution(self, r, c): return self.solution[r][c]
    def get_notes(self, r, c): return self.notes_grid[r][c]
    def is_fixed(self, r, c): return (r, c) in self.fixed_cells

    def get_number_count(self, num):
        count = 0
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == num:
                    count += 1
        return count

    def push_history(self, r, c):
        self.history.append((r, c, self.board[r][c], self.notes_grid[r][c].copy()))

    def undo(self):
        if not self.history: return None
        r, c, old_val, old_notes = self.history.pop()
        self.board[r][c] = old_val
        self.notes_grid[r][c] = old_notes
        return (r, c)

    def set_value(self, r, c, val, record_history=True):
        if (r, c) in self.fixed_cells: return False, []
        if record_history: self.push_history(r, c)
        self.board[r][c] = val
        self.notes_grid[r][c].clear()
        affected = []
        if val != 0:
            for j in range(9):
                if val in self.notes_grid[r][j]:
                    self.notes_grid[r][j].remove(val)
                    affected.append((r, j))
            for i in range(9):
                if val in self.notes_grid[i][c]:
                    self.notes_grid[i][c].remove(val)
                    affected.append((i, c))
            sr, sc = (r // 3) * 3, (c // 3) * 3
            for i in range(3):
                for j in range(3):
                    nr, nc = sr + i, sc + j
                    if val in self.notes_grid[nr][nc]:
                        self.notes_grid[nr][nc].remove(val)
                        affected.append((nr, nc))
        return True, affected

    def toggle_note(self, r, c, num):
        if self.board[r][c] != 0: return False
        self.push_history(r, c)
        notes = self.notes_grid[r][c]
        if num in notes: notes.remove(num)
        else: notes.add(num)
        return True

    def check_valid(self, r, c, val, board_ref):
        for i in range(9):
            if board_ref[r][i] == val: return False
            if board_ref[i][c] == val: return False
        sr, sc = (r // 3) * 3, (c // 3) * 3
        for i in range(3):
            for j in range(3):
                if board_ref[sr+i][sc+j] == val: return False
        return True

    def _count_solutions_backtrack(self, board_to_solve, limit=2):
        solution_count = 0
        empty_cell = None
        for r in range(9):
            for c in range(9):
                if board_to_solve[r][c] == 0:
                    empty_cell = (r, c)
                    break
            if empty_cell: break
        if not empty_cell: return 1
        r, c = empty_cell
        for num in range(1, 10):
            if self.check_valid(r, c, num, board_to_solve):
                board_to_solve[r][c] = num
                solution_count += self._count_solutions_backtrack(board_to_solve, limit)
                if solution_count >= limit:
                    board_to_solve[r][c] = 0
                    return solution_count
                board_to_solve[r][c] = 0
        return solution_count
    
    def _fill_board_backtrack(self):
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    nums = list(range(1, 10))
                    random.shuffle(nums)
                    for n in nums:
                        if self.check_valid(r, c, n, self.board):
                            self.board[r][c] = n
                            if self._fill_board_backtrack(): return True
                            self.board[r][c] = 0
                    return False
        return True

    def _remove_digits(self, count):
        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)
        cells_to_keep = 81
        for r, c in cells:
            if cells_to_keep <= (81 - count): break
            original_val = self.board[r][c]
            if original_val == 0: continue
            self.board[r][c] = 0
            test_board = [row[:] for row in self.board]
            if self._count_solutions_backtrack(test_board, limit=2) == 1:
                cells_to_keep -= 1
            else:
                self.board[r][c] = original_val

# ==========================================
# 2. View 层 
# ==========================================
class CellWidget(tk.Frame):
    def __init__(self, master, row, col, cb_left, cb_right):
        super().__init__(master, bg="white", highlightthickness=1, highlightbackground="#ccc")
        self.row = row
        self.col = col
        self.cb_left = cb_left
        self.cb_right = cb_right
        
        self.grid_propagate(True) 

        self.bind("<Button-1>", self._evt_click)
        self.bind("<Button-3>", self._evt_rclick)

        self.font_val = font.Font(family="Helvetica", size=28, weight="bold")
        self.font_note = font.Font(family="Arial", size=11)

        self.lbl_val = tk.Label(self, text="", bg="white", font=self.font_val)
        self.lbl_val.place(relx=0.5, rely=0.5, anchor="center")
        self.lbl_val.bind("<Button-1>", self._evt_click)
        self.lbl_val.bind("<Button-3>", self._evt_rclick)

        self.frm_notes = tk.Frame(self, bg="white")
        self.frm_notes.place(relx=0.5, rely=0.5, anchor="center")
        self.frm_notes.bind("<Button-1>", self._evt_click)
        self.frm_notes.bind("<Button-3>", self._evt_rclick)
        
        self.note_lbls = {}
        for i in range(1, 10):
            l = tk.Label(self.frm_notes, text=str(i), bg="white", fg="#777", font=self.font_note, width=2)
            l.grid(row=(i-1)//3, column=(i-1)%3)
            l.grid_remove()
            l.bind("<Button-1>", self._evt_click)
            l.bind("<Button-3>", self._evt_rclick)
            self.note_lbls[i] = l
        self.frm_notes.place_forget()

    def _evt_click(self, e): self.cb_left(self.row, self.col)
    def _evt_rclick(self, e): self.cb_right(e)

    def update_view(self, val, notes, is_fixed, is_selected, is_related, is_matched, is_error):
        bg_color = "white"
        if is_selected: bg_color = "#B3E5FC" 
        elif is_related: bg_color = "#E1F5FE"

        self.configure(bg=bg_color)
        self.lbl_val.configure(bg=bg_color)
        self.frm_notes.configure(bg=bg_color)
        for l in self.note_lbls.values(): l.configure(bg=bg_color)

        if val != 0:
            self.frm_notes.place_forget()
            fg_color = "#1565C0"
            if is_fixed: fg_color = "#000000"
            if is_error: fg_color = "#D32F2F"
            elif is_matched and not is_selected: fg_color = "#0097A7" 

            self.lbl_val.config(text=str(val), fg=fg_color)
            self.lbl_val.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.lbl_val.place_forget()
            self.frm_notes.place(relx=0.5, rely=0.5, anchor="center")
            for i in range(1, 10):
                if i in notes: self.note_lbls[i].grid()
                else: self.note_lbls[i].grid_remove()

# ==========================================
# 3. Leaderboard Manager
# ==========================================
class LeaderboardManager:
    def __init__(self, filename="sudoku_leaderboard.json"):
        self.filename = filename
        self.data = self._load_data()

    def _load_data(self):
        if not os.path.exists(self.filename):
            return {"简单 (Easy)": [], "中等 (Medium)": [], "困难 (Hard)": [], "专家 (Expert)": []}
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"简单 (Easy)": [], "中等 (Medium)": [], "困难 (Hard)": [], "专家 (Expert)": []}

    def add_score(self, difficulty, seconds):
        if difficulty not in self.data: self.data[difficulty] = []
        timestamp = time.strftime("%Y-%m-%d %H:%M")
        self.data[difficulty].append({"time": seconds, "date": timestamp})
        self.data[difficulty].sort(key=lambda x: x["time"])
        self.data[difficulty] = self.data[difficulty][:5]
        self._save_data()

    def _save_data(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def get_top_scores(self, difficulty):
        return self.data.get(difficulty, [])

# ==========================================
# 4. Controller 层
# ==========================================
class SudokuGameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku v14.0 - 终极高清版")
        self.root.geometry("900x1100") 
        self.root.configure(bg="#f5f5f5")

        # -----------------------------------------------
        # 强制修改下拉菜单和系统菜单的字体
        # -----------------------------------------------
        self.root.option_add('*Menu.font', ('Arial', 14))

        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('.', font=('Arial', 12)) 
        style.configure('TButton', font=('Arial', 14, 'bold'), padding=10)
        style.configure('Info.TButton', background='#cfd8dc', font=('Arial', 14, 'bold'))
        style.configure('TMenubutton', font=('Arial', 14)) 
        
        style.configure("Treeview", font=('Arial', 15), rowheight=38) # 行高加到 38 以适应 15号字
        style.configure("Treeview.Heading", font=('Arial', 16, 'bold')) 
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        self.logic = SudokuBoard()
        self.lb_manager = LeaderboardManager()
        self.cells = {}
        self.count_widgets = {} 
        self.selected_pos = None
        self.mode = "FILL"
        
        self.start_time = None
        self.timer_running = False
        self.is_paused = False
        self.is_game_over = False
        
        self.diff_map = {
            "简单 (Easy)": 45,
            "中等 (Medium)": 35,
            "困难 (Hard)": 28,
            "专家 (Expert)": 22
        }
        self.current_diff_var = tk.StringVar(value="中等 (Medium)")

        self._build_ui()
        self._bind_events()
        self.start_new_game()

    def _build_ui(self):
        # Top Frame
        top_frame = ttk.Frame(self.root, padding="15") 
        top_frame.grid(row=0, column=0, sticky="ew")

        # Info Bar (Timer)
        info_bar = ttk.Frame(top_frame)
        info_bar.pack(fill=tk.X, pady=(0, 15))
        self.lbl_timer = ttk.Label(info_bar, text="00:00", font=("Arial", 36, "bold"), foreground="#333")
        self.lbl_timer.pack(side=tk.LEFT)
        ttk.Button(info_bar, text="🏆 排行榜", command=self.show_leaderboard, style='TButton').pack(side=tk.RIGHT)

        # Controls Row 1
        row1 = ttk.Frame(top_frame)
        row1.pack(fill=tk.X, pady=8)
        ttk.Label(row1, text="难度:", font=('Arial', 14)).pack(side=tk.LEFT, padx=(0,5))
        
        self.diff_menu = ttk.OptionMenu(row1, self.current_diff_var, "中等 (Medium)", *self.diff_map.keys(), command=self.on_diff_change_attempt)
        self.diff_menu.config(width=15)
        self.diff_menu.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(row1, text="新游戏", command=self.start_new_game).pack(side=tk.LEFT, padx=10)
        self.pause_btn = ttk.Button(row1, text="⏸️ 暂停", command=self.action_pause, style='TButton')
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        ttk.Button(row1, text="指南", command=self.show_help).pack(side=tk.LEFT, padx=5)

        # Controls Row 2
        row2 = ttk.Frame(top_frame)
        row2.pack(fill=tk.X, pady=8)
        self.btn_mode = ttk.Button(row2, text="模式: 填数", command=self.toggle_mode, width=12)
        self.btn_mode.pack(side=tk.LEFT, padx=(0,5))
        ttk.Button(row2, text="撤销", command=self.action_undo, width=6).pack(side=tk.LEFT, padx=5)
        ttk.Button(row2, text="提示", command=self.action_hint, width=6, style='Info.TButton').pack(side=tk.LEFT, padx=5) 
        ttk.Button(row2, text="清空", command=self.action_clear, width=6).pack(side=tk.LEFT, padx=5)
        ttk.Button(row2, text="检查", command=self.check_game_manual, width=6).pack(side=tk.LEFT, padx=5)

        # --- Board Area ---
        board_container = tk.Frame(self.root, bg="#555", padx=4, pady=4)
        board_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        self.board_frame = tk.Frame(board_container, bg="#aaa") 
        self.board_frame.pack(fill=tk.BOTH, expand=True)

        for i in range(9):
            self.board_frame.columnconfigure(i, weight=1)
            self.board_frame.rowconfigure(i, weight=1)

        for r in range(9):
            for c in range(9):
                pt = 2 if r%3==0 and r>0 else 0
                pl = 2 if c%3==0 and c>0 else 0
                cell = CellWidget(self.board_frame, r, c, self.on_click, self.on_rclick)
                self.cells[(r, c)] = cell
                cell.grid(row=r, column=c, padx=(pl, 1), pady=(pt, 1), sticky="nsew")

        # --- Bottom Dashboard ---
        dashboard = ttk.Frame(self.root, padding="15")
        dashboard.grid(row=2, column=0, sticky="ew")
        
        self.status_lbl = ttk.Label(dashboard, text="欢迎", font=('Arial', 12), foreground="#666")
        self.status_lbl.pack(anchor="w", pady=(0, 10))

        counts_frame = tk.Frame(dashboard, bg="#f5f5f5")
        counts_frame.pack(fill=tk.X)
        
        for i in range(1, 10):
            f = tk.Frame(counts_frame, bg="white", bd=1, relief="solid", padx=5, pady=5)
            f.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
            
            lbl_num = tk.Label(f, text=str(i), font=("Arial", 20, "bold"), bg="white", fg="#333")
            lbl_num.pack()
            
            lbl_rem = tk.Label(f, text="剩:9", font=("Arial", 11), bg="white", fg="#666")
            lbl_rem.pack()
            
            self.count_widgets[i] = {'frame': f, 'num': lbl_num, 'rem': lbl_rem}

    def _bind_events(self):
        self.root.bind("<Key>", self.on_key)

    # --- Logic ---
    def reset_timer(self):
        self.start_time = time.time()
        self.timer_running = True
        self.is_paused = False
        self.update_timer()

    def update_timer(self):
        if self.timer_running and not self.is_paused:
            elapsed = int(time.time() - self.start_time)
            mins, secs = divmod(elapsed, 60)
            self.lbl_timer.config(text=f"{mins:02d}:{secs:02d}")
            self.root.after(1000, self.update_timer)

    def stop_timer(self):
        self.timer_running = False

    def get_elapsed_seconds(self):
        time_str = self.lbl_timer.cget("text")
        if ":" in time_str:
            mins, secs = map(int, time_str.split(':'))
            return mins * 60 + secs
        return 0

    def on_diff_change_attempt(self, new_value):
        if messagebox.askyesno("确认", f"切换难度到 '{new_value}' 将开始新游戏。\n当前进度将丢失，确定吗？"):
            self.current_diff_var.set(new_value)
            self.start_new_game()

    def start_new_game(self):
        diff_name = self.current_diff_var.get()
        clues = self.diff_map.get(diff_name, 35)
        self.logic.generate(clue_count=clues)
        self.selected_pos = None
        self.is_game_over = False
        self.is_paused = False
        
        self.pause_btn.config(text="⏸️ 暂停", style='TButton')
        self.status_lbl.config(text=f"当前难度: {diff_name} | 开始挑战！")
        self.refresh_all()
        self.reset_timer()

    def action_pause(self):
        if self.is_game_over: return
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.stop_timer()
            self.pause_btn.config(text="▶️ 继续", style='Info.TButton')
            self.status_lbl.config(text="游戏已暂停...")
        else:
            self.timer_running = True
            self.pause_btn.config(text="⏸️ 暂停", style='TButton')
            self.status_lbl.config(text="游戏进行中...")
            self.update_timer()

    def check_win_condition(self):
        for r in range(9):
            for c in range(9):
                if self.logic.get_value(r, c) == 0 or self.logic.get_value(r, c) != self.logic.solution[r][c]:
                    return
        self.stop_timer()
        self.is_game_over = True
        elapsed = self.get_elapsed_seconds()
        diff = self.current_diff_var.get()
        self.lb_manager.add_score(diff, elapsed)
        self.handle_win_animation_and_restart(elapsed)

    def handle_win_animation_and_restart(self, elapsed_seconds):
        mins, secs = divmod(elapsed_seconds, 60)
        self.status_lbl.config(text="🎉 游戏结束，恭喜获胜！")
        win_win = tk.Toplevel(self.root)
        win_win.title("🎉 挑战成功!")
        win_win.geometry("400x300")
        win_win.transient(self.root) 
        win_win.grab_set() 
        win_win.resizable(False, False)
        ttk.Label(win_win, text="🏆 恭喜您！", font=("Arial", 26, "bold"), foreground="#FF9800").pack(pady=30)
        ttk.Label(win_win, text=f"最终耗时: {mins:02d}分{secs:02d}秒", font=("Arial", 16)).pack(pady=10)
        def restart_and_destroy():
            win_win.grab_release()
            win_win.destroy()
            self.start_new_game()
        ttk.Button(win_win, text="▶️ 开始新游戏", command=restart_and_destroy, style='TButton').pack(pady=30)
        self.root.wait_window(win_win)

    def show_leaderboard(self):
        win = tk.Toplevel(self.root)
        win.title("排行榜 (Top 5)")
        # 加大排行榜窗口
        win.geometry("600x700") 
        notebook = ttk.Notebook(win)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        for diff in self.diff_map.keys():
            frame = tk.Frame(notebook)
            notebook.add(frame, text=diff.split(" ")[0])
            scores = self.lb_manager.get_top_scores(diff)
            if not scores:
                tk.Label(frame, text="暂无数据", pady=20, font=('Arial', 14)).pack()
            else:
                tree = ttk.Treeview(frame, columns=("Rank", "Time", "Date"), show="headings", height=12)
                tree.heading("Rank", text="排名")
                tree.heading("Time", text="耗时")
                tree.heading("Date", text="日期")
                
                # 再次加大列宽
                tree.column("Rank", width=80, anchor="center")
                tree.column("Time", width=140, anchor="center")
                tree.column("Date", width=200, anchor="center")
                tree.pack(fill=tk.BOTH, expand=True)
                for idx, item in enumerate(scores):
                    m, s = divmod(item['time'], 60)
                    tree.insert("", "end", values=(idx+1, f"{m:02d}:{s:02d}", item['date']))

    def show_help(self):
        messagebox.showinfo("指南", "左键选中，右键切换模式。\n红色数字表示错误。\n底部仪表盘显示剩余数字数量。")

    def update_dashboard(self, selected_val):
        for i in range(1, 10):
            widgets = self.count_widgets[i]
            count = self.logic.get_number_count(i)
            remaining = 9 - count
            
            if remaining <= 0:
                widgets['rem'].config(text="✅", fg="green")
            else:
                widgets['rem'].config(text=f"剩:{remaining}", fg="#666")

            if i == selected_val:
                widgets['frame'].config(bg="#B3E5FC", bd=2, relief="solid")
                widgets['num'].config(bg="#B3E5FC", fg="#000")
                widgets['rem'].config(bg="#B3E5FC")
            else:
                bg = "white"
                if remaining <= 0: bg = "#E8F5E9"
                widgets['frame'].config(bg=bg, bd=1, relief="solid")
                widgets['num'].config(bg=bg, fg="#333")
                widgets['rem'].config(bg=bg)

    def toggle_mode(self, e=None):
        if self.is_paused or self.is_game_over: return
        self.mode = "NOTE" if self.mode == "FILL" else "FILL"
        txt = "模式: 标记" if self.mode == "NOTE" else "模式: 填数"
        if self.mode == "NOTE": self.btn_mode.config(text=txt, style='Info.TButton')
        else: self.btn_mode.config(text=txt, style='TButton')

    def action_undo(self):
        if self.is_paused or self.is_game_over: return
        res = self.logic.undo()
        if res:
            self.selected_pos = res
            self.refresh_all()

    def action_clear(self):
        if self.is_paused or self.is_game_over: return
        if self.selected_pos and not self.logic.is_fixed(*self.selected_pos):
            self.logic.set_value(self.selected_pos[0], self.selected_pos[1], 0)
            self.refresh_all()

    def action_hint(self):
        if self.is_paused or self.is_game_over: return
        if not self.selected_pos: return
        r, c = self.selected_pos
        if self.logic.is_fixed(r, c): return
        ans = self.logic.get_solution(r, c)
        self.logic.set_value(r, c, ans)
        self.refresh_all()
        self.check_win_condition()

    def check_game_manual(self):
        if self.is_paused or self.is_game_over: return
        err = 0; empty = 0
        for r in range(9):
            for c in range(9):
                v = self.logic.get_value(r, c)
                if v == 0: empty += 1
                elif v != self.logic.solution[r][c]: err += 1
        if empty == 0 and err == 0: self.check_win_condition()
        else: messagebox.showinfo("进度", f"空格: {empty}, 错误: {err}")

    def on_click(self, r, c):
        if self.is_paused or self.is_game_over: return
        self.selected_pos = (r, c)
        self.refresh_all()
        self.root.focus_set()

    def on_rclick(self, event):
        if self.is_game_over: return
        w = event.widget
        while w and not isinstance(w, CellWidget):
            w = w.master
            if w == self.root: break
        if isinstance(w, CellWidget):
            self.selected_pos = (w.row, w.col)
            self.toggle_mode()
            self.refresh_all()

    def on_key(self, e):
        if self.is_paused or self.is_game_over: return
        if not self.selected_pos: return
        r, c = self.selected_pos
        if self.logic.is_fixed(r, c): return
        char = e.char; keysym = e.keysym
        if keysym in ("BackSpace", "Delete"):
            self.logic.set_value(r, c, 0)
            self.refresh_all()
        elif char.lower() == 'm': self.toggle_mode()
        elif (keysym.lower() == 'z' and (e.state & 4)): self.action_undo()
        elif char in "123456789" and len(char)==1:
            val = int(char)
            if self.mode == "FILL":
                self.logic.set_value(r, c, val)
                self.check_win_condition()
            else:
                self.logic.toggle_note(r, c, val)
            self.refresh_all()

    def refresh_all(self):
        sr, sc, s_val = -1, -1, 0
        if self.selected_pos:
            sr, sc = self.selected_pos
            s_val = self.logic.get_value(sr, sc)
            br, bc = (sr // 3) * 3, (sc // 3) * 3
        self.update_dashboard(s_val)
        for r in range(9):
            for c in range(9):
                val = self.logic.get_value(r, c)
                notes = self.logic.get_notes(r, c)
                is_fixed = self.logic.is_fixed(r, c)
                is_selected = (r == sr and c == sc)
                is_related = False
                if s_val != 0 and not is_selected:
                    if r == sr or c == sc or ((r//3)*3 == br and (c//3)*3 == bc):
                        is_related = True
                is_matched = (s_val != 0 and val == s_val and not is_selected)
                is_error = False
                if val != 0 and not is_fixed:
                    if val != self.logic.get_solution(r, c):
                        is_error = True
                self.cells[(r, c)].update_view(val, notes, is_fixed, is_selected, is_related, is_matched, is_error)

if __name__ == "__main__":
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = SudokuGameApp(root)
    root.mainloop()