"""
==========================================================================================
LAYER 3: INTERFACE ADAPTERS
==========================================================================================
InMemoryLeaveRequestRepository.
Interface Adapters implements the LeaveRequestRepository 
"""

from typing import Dict, List, Optional
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.leave_request import LeaveRequest, LeaveStatus

class InMemoryLeaveRequestRepository(LeaveRequestRepository):
    def __init__(self) -> None:
        self._storage: Dict[str, LeaveRequest] = {}

    def save(self, leave_request: LeaveRequest) -> None:
        self._storage[leave_request.leave_request_id] = leave_request

    def get_by_id(self, leave_request_id: str) -> Optional[LeaveRequest]:
        return self._storage.get(leave_request_id)
    
    def update(self, leave_request: LeaveRequest) ->None:
        self._storage[leave_request.leave_request_id] = leave_request

    def list(self, employee_id: Optional[str] = None,
            status: Optional[LeaveStatus] = None) -> List[LeaveRequest]:
        results = list(self._storage.values())
        if employee_id is not None:
            results = [r for r in results if r.employee_id == employee_id]
        if status is not None:
            results = [r for r in results if r.status == status]
        return results