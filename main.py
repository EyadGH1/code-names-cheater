import tkinter as tk
from tkinter import ttk, messagebox
from engine import SolverEngine

class CodenamesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EyadGH1 - Codenames AI Solver")
        self.root.geometry("650x800")
        
        # Initialize Engine
        try:
            self.engine = SolverEngine('patterns.json')
        except Exception as e:
            messagebox.showerror("Data Error", f"Could not load patterns.json: {e}")
            self.root.destroy()
            return

        self.my_team = 1  # 1: Red, 2: Blue
        self.colors = {
            -1: "#ffffff", # White (Unknown)
            1: "#ff4d4d",  # Red
            2: "#4d79ff",  # Blue
            3: "#e6ccb3",  # Tan (Neutral)
            4: "#333333"   # Dark Gray (Assassin)
        }

        self.setup_ui()
        self.update_display()

    def setup_ui(self):
        # Top Control Bar
        control_frame = tk.Frame(self.root, pady=15)
        control_frame.pack(fill=tk.X)

        tk.Label(control_frame, text="My Team:", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        
        self.team_var = tk.StringVar(value="Red")
        team_selector = ttk.Combobox(control_frame, textvariable=self.team_var, 
                                     values=["Red", "Blue"], state="readonly", width=8)
        team_selector.pack(side=tk.LEFT)
        team_selector.bind("<<ComboboxSelected>>", self.change_team)

        btn_reset = tk.Button(control_frame, text="Reset Board", bg="#f0f0f0",
                              command=self.reset_game, font=("Arial", 10, "bold"))
        btn_reset.pack(side=tk.RIGHT, padx=20)

        # Grid Area
        self.grid_container = tk.Frame(self.root)
        self.grid_container.pack(expand=True)

        self.buttons = [[None for _ in range(5)] for _ in range(5)]
        self.prob_labels = [[None for _ in range(5)] for _ in range(5)]

        for r in range(5):
            for c in range(5):
                # Container for each card slot
                slot = tk.Frame(self.grid_container, borderwidth=2, relief="groove", bg="#f8f8f8")
                slot.grid(row=r, column=c, padx=4, pady=4)

                btn = tk.Button(slot, width=12, height=3, font=("Arial", 9),
                                command=lambda r=r, c=c: self.on_square_click(r, c))
                btn.pack(side=tk.TOP)

                lbl = tk.Label(slot, text="", font=("Courier", 8), bg="#f8f8f8", justify=tk.LEFT)
                lbl.pack(side=tk.TOP, fill=tk.X)

                self.buttons[r][c] = btn
                self.prob_labels[r][c] = lbl

        # Footer Status
        self.status_bar = tk.Label(self.root, text="Waiting for input...", bd=1, 
                                   relief=tk.SUNKEN, anchor=tk.W, font=("Arial", 10))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def change_team(self, event):
        self.my_team = 1 if self.team_var.get() == "Red" else 2
        self.update_display()

    def on_square_click(self, r, c):
        # Small menu to choose color revealed in physical game
        menu = tk.Toplevel(self.root)
        menu.title("Reveal Card")
        menu.geometry("200x250")
        
        tk.Label(menu, text=f"Square [{r+1},{c+1}] is:", pady=10).pack()
        
        choices = [("Red", 1), ("Blue", 2), ("Neutral", 3), ("Assassin", 4)]
        for name, val in choices:
            btn = tk.Button(menu, text=name, width=15, bg=self.colors[val],
                            fg="white" if val==4 else "black",
                            command=lambda v=val: [self.set_square(r, c, v), menu.destroy()])
            btn.pack(pady=5)

    def set_square(self, r, c, val):
        self.engine.update_square(r, c, val)
        self.update_display()

    def reset_game(self):
        if messagebox.askyesno("Reset", "Clear board and start new game?"):
            self.engine.reset()
            self.update_display()

    def update_display(self):
        probs, count = self.engine.get_probabilities()
        
        if count == 0:
            self.status_bar.config(text="ERROR: No matching physical cards found!", fg="red")
            return

        self.status_bar.config(text=f"Possible Layouts: {count} | Team: {'Red' if self.my_team==1 else 'Blue'}", fg="black")

        for r in range(5):
            for c in range(5):
                val = self.engine.current_state[r, c]
                btn = self.buttons[r][c]
                lbl = self.prob_labels[r][c]

                # Update Known Squares
                if val != -1:
                    btn.config(bg=self.colors[val], text="KNOWN")
                    lbl.config(text="")
                else:
                    # Update Probabilities for Unknown Squares
                    p_red = probs[r, c, 1] * 100
                    p_blue = probs[r, c, 2] * 100
                    p_assn = probs[r, c, 4] * 100
                    
                    btn.config(bg=self.colors[-1], text="")
                    lbl.config(text=f"R:{p_red:3.0f}% B:{p_blue:3.0f}%\nASN:{p_assn:3.0f}%")

                    # Highlight Best Move / Dangerous Move
                    my_prob = p_red if self.my_team == 1 else p_blue
                    if p_assn > 60:
                        btn.config(text="⚠️DANGER", fg="red")
                    elif my_prob > 85:
                        btn.config(text="⭐TARGET", fg="green")
                    elif my_prob == 100:
                        btn.config(text="✅CONFIRMED", fg="blue")

if __name__ == "__main__":
    root = tk.Tk()
    app = CodenamesApp(root)
    root.mainloop()