# -*- coding: utf-8 -*-
"""
Workflow engine - manages production workflow steps and transitions.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
from enum import Enum


class StepStatus(str, Enum):
    """Status of a workflow step."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    BLOCKED = "blocked"


@dataclass
class WorkflowStep:
    """A single step in a workflow."""
    id: str
    name: str
    description: str = ""
    status: StepStatus = StepStatus.PENDING
    order: int = 0
    required: bool = True
    estimated_duration: Optional[int] = None  # minutes
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    completed_by: Optional[str] = None
    notes: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    
    def start(self, user: str = "") -> None:
        """Mark step as started."""
        self.status = StepStatus.IN_PROGRESS
        self.started_at = datetime.now()
    
    def complete(self, user: str = "", notes: str = "") -> None:
        """Mark step as completed."""
        self.status = StepStatus.COMPLETED
        self.completed_at = datetime.now()
        self.completed_by = user
        if notes:
            self.notes = notes
    
    def skip(self, reason: str = "") -> None:
        """Mark step as skipped."""
        self.status = StepStatus.SKIPPED
        if reason:
            self.notes = reason
    
    def reset(self) -> None:
        """Reset step to pending."""
        self.status = StepStatus.PENDING
        self.started_at = None
        self.completed_at = None
        self.completed_by = None
        self.notes = ""


class WorkflowEngine:
    """
    Production workflow engine.
    
    Manages:
    - Workflow step definitions
    - Step transitions
    - Progress tracking
    - Validation
    """
    
    def __init__(self, product_type: str):
        """
        Initialize workflow engine for a product type.
        
        Args:
            product_type: Product type constant (e.g., ProductType.TABLET)
        """
        from lab_os.core import ProductType
        self.product_type = product_type
        self.steps: List[WorkflowStep] = []
        self._build_workflow()
    
    def _build_workflow(self) -> None:
        """Build workflow steps based on product type."""
        from lab_os.core import ProductType
        
        step_definitions = ProductType.get_workflow_steps(self.product_type)
        
        for i, step_name in enumerate(step_definitions):
            step = WorkflowStep(
                id=f"step_{i}",
                name=step_name,
                description=self._get_step_description(step_name),
                order=i,
                required=True
            )
            self.steps.append(step)
    
    def _get_step_description(self, step_name: str) -> str:
        """Get description for a workflow step."""
        descriptions = {
            "Mixing": "Смесване на съставките",
            "Pressing": "Пресоване на таблетките",
            "Drying": "Сушене",
            "QC": "Качествен контрол",
            "Ready": "Готово за опаковане",
            "Preparation": "Подготовка на материалите",
            "Maturation": "Отлежаване",
            "Bottling": "Бутилиране",
            "Wax Prep": "Подготовка на восъка",
            "Pouring": "Изливане",
            "Cooling": "Охлаждане",
            "Finishing": "Довършителни работи",
            "Filling": "Пълнене",
        }
        return descriptions.get(step_name, step_name)
    
    def get_current_step(self) -> Optional[WorkflowStep]:
        """Get the current (first pending) step."""
        for step in self.steps:
            if step.status == StepStatus.IN_PROGRESS:
                return step
        for step in self.steps:
            if step.status == StepStatus.PENDING:
                return step
        return None
    
    def get_completed_steps(self) -> List[WorkflowStep]:
        """Get all completed steps."""
        return [s for s in self.steps if s.status == StepStatus.COMPLETED]
    
    def get_pending_steps(self) -> List[WorkflowStep]:
        """Get all pending steps."""
        return [s for s in self.steps if s.status == StepStatus.PENDING]
    
    def can_advance(self) -> bool:
        """Check if workflow can advance to next step."""
        current = self.get_current_step()
        if not current:
            return False
        
        # Check if current step is complete
        if current.status not in (StepStatus.COMPLETED, StepStatus.SKIPPED):
            return False
        
        # Check if there are more steps
        current_index = self.steps.index(current)
        return current_index < len(self.steps) - 1
    
    def advance(self, user: str = "", notes: str = "") -> Optional[WorkflowStep]:
        """
        Advance to next workflow step.
        
        Args:
            user: User completing the step
            notes: Optional notes
            
        Returns:
            Next step or None if at end
        """
        current = self.get_current_step()
        if not current:
            return None
        
        # Complete current step
        if current.status == StepStatus.IN_PROGRESS:
            current.complete(user, notes)
        
        # Find next step
        current_index = self.steps.index(current)
        if current_index < len(self.steps) - 1:
            next_step = self.steps[current_index + 1]
            next_step.start(user)
            return next_step
        
        return None
    
    def go_to_step(self, step_id: str, user: str = "") -> bool:
        """
        Jump to a specific step (admin override).
        
        Args:
            step_id: ID of step to go to
            user: User making the change
            
        Returns:
            True if successful
        """
        for step in self.steps:
            if step.id == step_id:
                step.start(user)
                return True
        return False
    
    def get_progress(self) -> Dict[str, Any]:
        """Get workflow progress statistics."""
        total = len(self.steps)
        completed = len(self.get_completed_steps())
        pending = len(self.get_pending_steps())
        
        return {
            "total_steps": total,
            "completed": completed,
            "pending": pending,
            "percentage": (completed / total * 100) if total > 0 else 0,
            "is_complete": completed == total,
            "current_step": self.get_current_step()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize workflow to dictionary."""
        return {
            "product_type": self.product_type,
            "steps": [
                {
                    "id": s.id,
                    "name": s.name,
                    "status": s.status.value,
                    "order": s.order,
                    "started_at": s.started_at.isoformat() if s.started_at else None,
                    "completed_at": s.completed_at.isoformat() if s.completed_at else None,
                    "completed_by": s.completed_by,
                    "notes": s.notes,
                }
                for s in self.steps
            ]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkflowEngine':
        """Deserialize workflow from dictionary."""
        engine = cls(data["product_type"])
        
        for step_data in data.get("steps", []):
            for step in engine.steps:
                if step.id == step_data["id"]:
                    step.status = StepStatus(step_data["status"])
                    if step_data.get("started_at"):
                        step.started_at = datetime.fromisoformat(step_data["started_at"])
                    if step_data.get("completed_at"):
                        step.completed_at = datetime.fromisoformat(step_data["completed_at"])
                    step.completed_by = step_data.get("completed_by", "")
                    step.notes = step_data.get("notes", "")
        
        return engine
