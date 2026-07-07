"""ListLeaveRequestsUseCase

An employee (optionally filtered by status) can list leave requests.
"""

from typing import List

from src.entities.leave_request import LeaveStatus
from src.use_cases.interfaces.dto import ListLeaveRequestsInputDTO, LeaveRequestOutputDTO
from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.use_cases.interfaces.mappers import leave_request_to_output_dto


class ListLeaveRequestsUseCase:
    def __init__(self, leave_repository: LeaveRequestRepository) -> None:
        self._leave_repository = leave_repository

    def execute(self, input_dto: ListLeaveRequestsInputDTO) -> List[LeaveRequestOutputDTO]:
        results = self._leave_repository.list(
            employee_id=input_dto.employee_id,
            status=input_dto.status,
        )
        return [leave_request_to_output_dto(r) for r in results]

