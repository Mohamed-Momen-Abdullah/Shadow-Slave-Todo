import customtkinter as ctk
# Added complete_task to the imports
from src.core.engine import get_user_status, add_task, get_active_tasks, complete_task
from src.core.models import TaskInput
from src.config import RANKS

class ShadowSpellUI(ctk.CTk):
    def __init__(self, user_id: int):
        super().__init__()
        self.user_id = user_id
        
        self.title("The Nightmare Spell")
        self.geometry("700x650")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.refresh_data()
        
        self.build_header()
        self.build_task_list()
        self.build_action_area()

    def refresh_data(self):
        """Pulls the latest status and tasks from the DB."""
        self.status = get_user_status(self.user_id)
        self.active_tasks = get_active_tasks(self.user_id)

    def redraw_ui(self):
        """Wipes the current layout and rebuilds it with fresh data."""
        self.header_frame.destroy()
        self.task_frame.destroy()
        self.action_frame.destroy()
        
        self.build_header()
        self.build_task_list()
        self.build_action_area()

    def build_header(self):
        self.header_frame = ctk.CTkFrame(self, corner_radius=10)
        self.header_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        color = "red" if self.status.is_saturated else "white"
        rank_text = f"Rank: {self.status.rank}" + (" [CORE SATURATED]" if self.status.is_saturated else "")
        self.rank_label = ctk.CTkLabel(self.header_frame, text=rank_text, font=("Arial", 24, "bold"), text_color=color)
        self.rank_label.pack(pady=(15, 5))
        
        progress = self.status.soul_shards / self.status.threshold
        self.progress_bar = ctk.CTkProgressBar(self.header_frame, width=500, progress_color=color)
        self.progress_bar.set(progress)
        self.progress_bar.pack(pady=(5, 5))
        
        self.shards_label = ctk.CTkLabel(self.header_frame, text=f"Soul Shards: {self.status.soul_shards} / {self.status.threshold}", font=("Arial", 14))
        self.shards_label.pack(pady=(0, 15))

    def build_task_list(self):
        self.task_frame = ctk.CTkScrollableFrame(self, label_text="Active Anchors (Tasks)", corner_radius=10)
        self.task_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        self.render_tasks()

    def render_tasks(self):
        """Clears the current list and renders tasks from the database."""
        for widget in self.task_frame.winfo_children():
            widget.destroy()
            
        if not self.active_tasks:
            ctk.CTkLabel(self.task_frame, text="Your anchor list is empty. Add a task below.", text_color="gray").pack(pady=20)
            return

        for task in self.active_tasks:
            task_row = ctk.CTkFrame(self.task_frame, fg_color=("gray75", "gray20"))
            task_row.pack(fill="x", pady=5, padx=5)
            
            details = f"{task['title']} ({task['difficulty']}) - {task['base_reward']} Shards"
            ctk.CTkLabel(task_row, text=details, font=("Arial", 14)).pack(side="left", padx=15, pady=10)
            
            # Wired up Complete Button
            # We use lambda t_id=task['id']: to capture the specific task ID for each row
            ctk.CTkButton(
                task_row, 
                text="Complete", 
                width=80, 
                fg_color="darkgreen", 
                hover_color="green",
                command=lambda t_id=task['id']: self.handle_complete_task(t_id)
            ).pack(side="right", padx=15, pady=10)

    def build_action_area(self):
        self.action_frame = ctk.CTkFrame(self, corner_radius=10)
        self.action_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        self.add_task_btn = ctk.CTkButton(self.action_frame, text="+ Add New Task", height=40, command=self.open_add_task_modal)
        
        if self.status.is_saturated:
            next_rank = RANKS[RANKS.index(self.status.rank) + 1] if self.status.rank != "Divine" else "None"
            self.warning_label = ctk.CTkLabel(self.action_frame, text="Your core is saturated. Tasks will yield 0 shards until you Ascend.", text_color="gray")
            self.warning_label.pack(pady=(15, 5))
            
            self.nightmare_btn = ctk.CTkButton(self.action_frame, text=f"CHALLENGE NIGHTMARE (Ascend to {next_rank})", fg_color="darkred", hover_color="red", font=("Arial", 16, "bold"), height=50, command=self.trigger_nightmare_placeholder)
            self.nightmare_btn.pack(pady=(5, 10), padx=20, fill="x")
            self.add_task_btn.pack(pady=(0, 15), padx=20, fill="x")
        else:
            self.add_task_btn.pack(pady=15, padx=20, fill="x")

    # --- Actions & Modals ---

    def handle_complete_task(self, task_id):
        """Processes task completion and updates the UI."""
        success, message = complete_task(self.user_id, task_id)
        
        # Show what the Spell whispers to the user
        self.show_spell_message(message)
        
        # Sync with DB and redraw
        self.refresh_data()
        self.redraw_ui()

    def show_spell_message(self, message):
        """A quick popup to show shard gains or saturation alerts."""
        modal = ctk.CTkToplevel(self)
        modal.title("The Spell Whispers")
        modal.geometry("350x150")
        
        ctk.CTkLabel(modal, text=message, font=("Arial", 14), wraplength=300).pack(pady=(30, 20), padx=20)
        ctk.CTkButton(modal, text="Acknowledge", width=120, command=modal.destroy).pack()

    def open_add_task_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Forge a New Anchor")
        modal.geometry("400x500")
        
        ctk.CTkLabel(modal, text="Task Title:").pack(pady=(20, 5), padx=20, anchor="w")
        title_entry = ctk.CTkEntry(modal, width=360)
        title_entry.pack(padx=20)
        
        ctk.CTkLabel(modal, text="Description:").pack(pady=(10, 5), padx=20, anchor="w")
        desc_entry = ctk.CTkTextbox(modal, width=360, height=80)
        desc_entry.pack(padx=20)
        
        ctk.CTkLabel(modal, text="Difficulty:").pack(pady=(10, 5), padx=20, anchor="w")
        difficulty_var = ctk.StringVar(value="Medium")
        difficulty_menu = ctk.CTkOptionMenu(modal, values=["Easy", "Medium", "Hard", "Nightmare"], variable=difficulty_var, width=360)
        difficulty_menu.pack(padx=20)
        
        ctk.CTkLabel(modal, text="Soul Shard Reward:").pack(pady=(10, 5), padx=20, anchor="w")
        reward_entry = ctk.CTkEntry(modal, width=360)
        reward_entry.insert(0, "20")
        reward_entry.pack(padx=20)
        
        error_label = ctk.CTkLabel(modal, text="", text_color="red")
        error_label.pack(pady=5)

        def save_task():
            title = title_entry.get().strip()
            desc = desc_entry.get("1.0", "end-1c").strip()
            diff = difficulty_var.get()
            
            if not title:
                error_label.configure(text="Title cannot be empty.")
                return
                
            try:
                reward = int(reward_entry.get())
            except ValueError:
                error_label.configure(text="Reward must be a valid number.")
                return

            task_data = TaskInput(title=title, description=desc, difficulty=diff, base_reward=reward)
            add_task(self.user_id, task_data)
            
            modal.destroy()
            self.refresh_data()
            self.redraw_ui()

        ctk.CTkButton(modal, text="Save Task", command=save_task, fg_color="darkgreen", hover_color="green", height=40).pack(pady=(10, 20), padx=20, fill="x")

    def trigger_nightmare_placeholder(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Nightmare Seed Processing...")
        modal.geometry("400x300")
        
        ctk.CTkLabel(modal, text="[Spell Integration Pending]", font=("Arial", 18, "bold"), text_color="red").pack(pady=(40, 10))
        ctk.CTkLabel(modal, text="1. Spell evaluates your recent tasks.", wraplength=350).pack(pady=5)
        ctk.CTkLabel(modal, text="2. Spell generates 3-5 punishing tasks.", wraplength=350).pack(pady=5)
        ctk.CTkLabel(modal, text="3. A countdown timer begins.", wraplength=350).pack(pady=5)
        
        ctk.CTkButton(modal, text="Close Placeholder", command=modal.destroy).pack(pady=30)

if __name__ == "__main__":
    app = ShadowSpellUI(user_id=1) 
    app.mainloop()