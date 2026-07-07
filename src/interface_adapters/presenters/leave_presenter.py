"""LeavePresenter

CLI presenter that formats use case output DTOs into plain dictionaries.
"""

from __future__ import annotations

from typing import Any, Dict, List

from src.use_cases.interfaces.dto import (
    CancelLeaveInputDTO,
    DecideLeaveInputDTO,
    LeaveRequestOutputDTO,
)


class LeavePresenter:
    def presenter_one(self, output_dto: LeaveRequestOutputDTO) -> Dict[str, Any]:
        return {
            "id": output_dto.leave_request_id,
            "employee_id": output_dto.employee_id,
            "leave_type": output_dto.leave_type.value,
            "start_date": output_dto.start_date.isoformat(),
            "end_date": output_dto.end_date.isoformat(),
            "duration_in_days": output_dto.duration_in_days,
            "status": output_dto.status.value,
            "reason": output_dto.reason,
            "decided_by": output_dto.decided_by,
            "comment": output_dto.decision_comment,
        }

    def present_one(self, output_dto: LeaveRequestOutputDTO) -> Dict[str, Any]:
        return self.presenter_one(output_dto)

    def present_many(self, output_dtos: List[LeaveRequestOutputDTO]) -> List[Dict[str, Any]]:
        return [self.presenter_one(dto) for dto in output_dtos]

    def present_error(self, error: Exception) -> Dict[str, Any]:
        return {
            "error": error.__class__.__name__,
            "message": str(error),
        }

