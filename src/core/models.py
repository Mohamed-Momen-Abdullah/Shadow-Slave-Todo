from pydantic import BaseModel, Field
from typing import Optional
from typing import List


# ==========================================
# Data Schemas (Validation & Future AI)
# ==========================================

class TaskInput(BaseModel):
    """
    Schema for validating tasks before they hit the database.
    Later, an LLM will be instructed to return data matching this exact schema.
    """
    title: str = Field(..., min_length=1, description="Task title")
    description: Optional[str] = Field(default="", description="Detailed context or steps for the task")
    difficulty: str = Field(default="Medium", description="Classification: Easy, Medium, Hard, or Nightmare")
    base_reward: int = Field(default=20, gt=0, description="Calculated shards rewarded upon completion")

class UserStatus(BaseModel):
    """
    Schema for passing the current user state to the UI.
    """
    rank: str
    soul_shards: int
    is_saturated: bool
    threshold: int

# Add this below your existing models in src/core/models.py
class NightmareGeneration(BaseModel):
    """
    Future LLM schema. The AI will generate this when a user challenges a Nightmare.
    """
    theme_title: str = Field(description="A dark fantasy title for the trial")
    time_limit_hours: int = Field(description="Deadline to complete all tasks (e.g., 24, 48)")
    trial_tasks: List[TaskInput] = Field(description="A list of 3 to 5 hard tasks that must be completed")