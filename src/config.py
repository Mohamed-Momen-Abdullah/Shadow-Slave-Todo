import os
# ==========================================
# Database Configuration
# ==========================================
# This ensures the database is created in the root folder (shadow_spell) 
# no matter where you run the script from.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "shadow_spell.db")

# ==========================================
# Progression Logic (The Nightmare Spell)
# ==========================================
# Maps each rank to the soul shards required to achieve "Core Saturation"
RANK_THRESHOLDS = {
    "Dormant": 1000,
    "Awakened": 5000,
    "Ascended": 15000,
    "Transcendent": 40000,
    "Supreme": 100000,
    "Sacred": 250000,
    "Divine": 999999  # Pinnacle
}

RANKS = list(RANK_THRESHOLDS.keys())