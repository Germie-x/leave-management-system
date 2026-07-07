"""
RejectLeaveUseCase

an approver rejects a pending leave request. The employee's balance is left untouched
"""

from src.use_cases.interfaces.dto import DecideLeaveInputDTO, LeaveRequestOutputDTO
from src.use_cases.interfaces.mappers import leave_request_to_output_dto
from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.employee import EmployeeNotFoundError
from src.entities.leave_request import LeaveRequestNotFoundError

class RejectLeaveUseCase:
    def __init__(self, leave_repository: LeaveRequestRepository, employee_repository: EmployeeRepository) ->None:
        self._leave_repository = leave_repository
        self._employee_repository = employee_repository

    def execute(self, input_dto: DecideLeaveInputDTO) -> LeaveRequestOutputDTO:
        leave_request = self._leave_repository.get_by_id(input_dto.leave_request_id)
        if leave_request is None:
            raise LeaveRequestNotFoundError(
                f"No leave request found with id {input_dto.leave_request_id}"
            )
        employee = self._employee_repository.get_by_id(leave_request.employee_id)
        
        if employee is None:
            raise EmployeeNotFoundError(
                f"No employee found with id {leave_request.employee_id}"
            )
        leave_request.reject(approver_id = input_dto.approver_id, comment = input_dto.comment)
        self._leave_repository.update(leave_request)
        return leave_request_to_output_dto(leave_request) 