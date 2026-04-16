from src.core.database import init_db
from src.ui.auth import AuthUI
from src.ui.dashboard import ShadowSpellUI

def launch_spell():
    # 1. Ensure database and tables exist
    init_db()
    
    # 2. Launch the Authentication UI
    auth_window = AuthUI()
    auth_window.mainloop() # Pauses script here until window is closed
    
    # 3. If login was successful, authenticated_user_id will be set
    if auth_window.authenticated_user_id:
        print(f"Awakened User ID: {auth_window.authenticated_user_id}")
        
        # Launch the main dashboard
        dashboard = ShadowSpellUI(user_id=auth_window.authenticated_user_id)
        dashboard.mainloop()
    else:
        print("The Spell slumbers. (App closed without login)")

if __name__ == "__main__":
    launch_spell()