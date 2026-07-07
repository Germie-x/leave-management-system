"""
Data Transfer Object at the boundaries of the use Cases layer.

Input DTOs (Request models) carry data into a use case.
Output DTOs (Response models) carry data out of a use case in a framework-agnostic shape
that a presenter later formats for a specific mechanism (CLI, HTTP/JSON, etc.)
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from src.entities.leave_request import LeaveStatus, LeaveType


@dataclass
class LeaveRequestInputDTO:

    """Input DTO for creating a leave request."""

    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str


@dataclass
class RequestLeaveInputDTO(LeaveRequestInputDTO):
    """Backward-compatible alias."""
    """Input DTO for creating a leave request."""

    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str


@dataclass
class LeaveRequestOutputDTO:
    leave_request_id: str
    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    duration_in_days: int
    status: LeaveStatus
    reason: str
    decided_by: Optional[str] = None
    decision_comment: Optional[str] = None


@dataclass
class DecideLeaveInputDTO:
    leave_request_id: str
    approver_id: str
    comment: str = ""


@dataclass
class ListLeaveRequestsInputDTO:
    employee_id: Optional[str] = None
    status: Optional[LeaveStatus] = None


@dataclass
class CancelLeaveInputDTO:
    leave_request_id: str
    employee_id: str  # the requester; must own the leave request

