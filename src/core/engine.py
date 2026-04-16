from src.core.database import get_connection
from src.core.models import TaskInput, UserStatus
from src.config import RANK_THRESHOLDS

def get_user_status(user_id: int) -> UserStatus:
    """Fetches the status for a specific user."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT rank, soul_shards, is_saturated FROM users WHERE id = ?', (user_id,))
        result = cursor.fetchone()
        
        if not result:
            raise ValueError("User not found.")
            
        rank, shards, is_sat = result
        
    threshold = RANK_THRESHOLDS.get(rank, 1000)
    
    return UserStatus(
        rank=rank,
        soul_shards=shards,
        is_saturated=bool(is_sat),
        threshold=threshold
    )

def add_task(user_id: int, task_data: TaskInput) -> int:
    """Adds a task assigned to a specific user."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO tasks (user_id, title, description, difficulty, base_reward) VALUES (?, ?, ?, ?, ?)',
            (user_id, task_data.title, task_data.description, task_data.difficulty, task_data.base_reward)
        )
        conn.commit()
        return cursor.lastrowid

def complete_task(user_id: int, task_id: int) -> tuple[bool, str]:
    """Completes a task for a specific user and calculates their shard absorption."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Ensure the task belongs to the user and is not completed
        cursor.execute('SELECT base_reward, is_completed FROM tasks WHERE id = ? AND user_id = ?', (task_id, user_id))
        task = cursor.fetchone()
        if not task:
            return False, "Task not found or does not belong to you."
        if task[1]:
            return False, "Task is already completed."
            
        reward = task[0]
        
        # 2. Check User State
        cursor.execute('SELECT rank, soul_shards, is_saturated FROM users WHERE id = ?', (user_id,))
        rank, shards, is_sat = cursor.fetchone()
        
        if is_sat:
            cursor.execute('UPDATE tasks SET is_completed = 1 WHERE id = ?', (task_id,))
            conn.commit()
            return True, f"Task completed. Core is saturated. 0 shards absorbed."
            
        # 3. Calculate New Shards and Saturation
        threshold = RANK_THRESHOLDS.get(rank, 1000)
        new_shards = shards + reward
        
        if new_shards >= threshold:
            new_shards = threshold
            cursor.execute('UPDATE users SET soul_shards = ?, is_saturated = 1 WHERE id = ?', (new_shards, user_id))
            message = f"Task completed. Absorbed {reward} shards. CORE SATURATED. You can challenge a Nightmare."
        else:
            cursor.execute('UPDATE users SET soul_shards = ? WHERE id = ?', (new_shards, user_id))
            message = f"Task completed. Absorbed {reward} shards."
            
        cursor.execute('UPDATE tasks SET is_completed = 1 WHERE id = ?', (task_id,))
        conn.commit()
        
        return True, message

def get_active_tasks(user_id: int) -> list[dict]:
    """Fetches all incomplete tasks for a specific user."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, title, difficulty, base_reward 
            FROM tasks 
            WHERE user_id = ? AND is_completed = 0
        ''', (user_id,))
        
        # Convert the raw tuples into a list of dictionaries for the UI
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]