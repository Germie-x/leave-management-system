"""
Mapping helpers betwenn entities and DTOs
Lives in the Usecases layer since DTOs are an application concept;
the mapper keeps that conversion logic in one place instead of duplicating it across every usecase.
"""
from src.use_cases.interfaces.dto import LeaveRequestOutputDTO
from src.entities.leave_request import LeaveRequest

def leave_request_to_output_dto(leave_request: LeaveRequest) -> LeaveRequestOutputDTO:
    return LeaveRequestOutputDTO(leave_request_id = leave_request.leave_request_id,
        employee_id = leave_request.employee_id, leave_type = leave_request.leave_type, start_date = leave_request.start_date,
        end_date = leave_request.end_date, duration_in_days = leave_request.duration_in_days,
        status = leave_request.status, reason = leave_request.reason,
        decided_by = leave_request.decided_by, decision_comment = leave_request.decision_comment) 