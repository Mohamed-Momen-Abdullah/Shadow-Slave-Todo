import customtkinter as ctk
from src.core.auth import login_user, register_user

class AuthUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("The Nightmare Spell - Gateway")
        self.geometry("500x600")
        self.minsize(400, 500)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue") # More modern than standard blue
        
        self.authenticated_user_id = None

        # This centers the "Card" in the middle of the screen
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.build_ui()

    def build_ui(self):
        # --- The Modern Card Layout ---
        # fg_color is slightly lighter than the pure black background
        self.card = ctk.CTkFrame(self, corner_radius=15, fg_color=("gray85", "gray13"))
        self.card.grid(row=0, column=0, padx=40, pady=40, sticky="nsew")
        
        # Center elements inside the card
        self.card.grid_columnconfigure(0, weight=1)
        self.card.grid_rowconfigure(5, weight=1) # Pushes everything to center

        # Title
        ctk.CTkLabel(self.card, text="The Nightmare Spell", font=("Arial", 28, "bold")).grid(row=0, column=0, pady=(40, 5))
        ctk.CTkLabel(self.card, text="Enter your True Name to awaken.", font=("Arial", 14), text_color="gray").grid(row=1, column=0, pady=(0, 30))

        # Inputs
        self.user_entry = ctk.CTkEntry(self.card, placeholder_text="Username", width=250, height=40, font=("Arial", 14))
        self.user_entry.grid(row=2, column=0, pady=10)

        self.pass_entry = ctk.CTkEntry(self.card, placeholder_text="Password", show="*", width=250, height=40, font=("Arial", 14))
        self.pass_entry.grid(row=3, column=0, pady=10)

        # Status Message Label (Hidden by default)
        self.msg_label = ctk.CTkLabel(self.card, text="", font=("Arial", 12))
        self.msg_label.grid(row=4, column=0, pady=5)

        # Buttons Frame (Side by side)
        self.btn_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.btn_frame.grid(row=5, column=0, pady=(20, 40))

        self.login_btn = ctk.CTkButton(self.btn_frame, text="Awaken (Login)", width=120, height=40, font=("Arial", 14, "bold"), command=self.handle_login)
        self.login_btn.pack(side="left", padx=10)

        self.reg_btn = ctk.CTkButton(self.btn_frame, text="Forge (Register)", width=120, height=40, fg_color="transparent", border_width=2, font=("Arial", 14, "bold"), command=self.handle_register)
        self.reg_btn.pack(side="right", padx=10)

    def handle_login(self):
        user = self.user_entry.get().strip()
        pwd = self.pass_entry.get()
        
        success, result = login_user(user, pwd)
        if success:
            self.authenticated_user_id = result
            self.destroy() # Closes this window and continues the main script
        else:
            self.msg_label.configure(text="Invalid credentials.", text_color="red")

    def handle_register(self):
        user = self.user_entry.get().strip()
        pwd = self.pass_entry.get()
        
        if len(user) < 3 or len(pwd) < 4:
            self.msg_label.configure(text="Username > 2 and Password > 3 chars.", text_color="red")
            return
            
        success, msg = register_user(user, pwd)
        if success:
            self.msg_label.configure(text=msg, text_color="green")
            self.user_entry.delete(0, 'end')
            self.pass_entry.delete(0, 'end')
        else:
            self.msg_label.configure(text=msg, text_color="red")