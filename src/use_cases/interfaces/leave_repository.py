"""
=====================================================================================================
LAYER: 2 Use Cases (the leave repository interface)
=====================================================================================================
Belongs to the Use Cases layer. Defines what the use cases need from persistence without knowing 
or where leave requests are actually stored. Concrete implamentations live in Interface Adapters. 
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from src.entities.leave_request import LeaveRequest, LeaveStatus

class LeaveRequestRepository(ABC):
    @abstractmethod
    def save(self, leave_request: LeaveRequest) -> None:
        """Persist a leave request to the repository."""
    
    @abstractmethod
    def get_by_id(self, leave_request_id: str) -> Optional[LeaveRequest]:
        """Retrieve a leave request by id, or None if not found."""

    @abstractmethod
    def update(self, leave_request: LeaveRequest ) -> None:
        """Persist changes to an existing leave request."""
    
    @abstractmethod
    def list(self, employee_id: Optional[str] = None, status: Optional[LeaveStatus] = None) -> List[LeaveRequest]:
        """List leave requests, optionally filtered by employee/status."""
