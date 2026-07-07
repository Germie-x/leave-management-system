"""
CancelLeaveUseCase.

The owning employee cancels their own leave request. Cancellation is only
allowed while the request is PENDING; approved, rejected, and already cancelled
requests are protected by the entity state machine.
"""

from src.use_cases.interfaces.dto import CancelLeaveInputDTO, LeaveRequestOutputDTO
from src.use_cases.interfaces.mappers import leave_request_to_output_dto
from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.employee import EmployeeNotFoundError
from src.entities.leave_request import LeaveRequestAccessDeniedError, LeaveRequestNotFoundError

class CancelLeaveUseCase:
    def __init__(self, leave_repository: LeaveRequestRepository, employee_repository: EmployeeRepository) -> None:
        self._leave_repository = leave_repository
        self._employee_repository = employee_repository

    def execute(self, input_dto: CancelLeaveInputDTO) -> LeaveRequestOutputDTO:
        leave_request = self._leave_repository.get_by_id(input_dto.leave_request_id)

        if leave_request is None:
            raise LeaveRequestNotFoundError(
                f"No leave request found with id {input_dto.leave_request_id}"
            )
        
        if leave_request.employee_id != input_dto.employee_id:
            raise LeaveRequestAccessDeniedError(
                f"Employee {input_dto.employee_id} can nont cancel a leave"
                f"request that belongsto{leave_request.employee_id}"
            )
        employee = self._employee_repository.get_by_id(leave_request.employee_id)
        
        if employee is None:
            raise EmployeeNotFoundError(
                f"No employee found with id {leave_request.employee_id}"
            )
        # The entity itself enforces that only PENDING requests can be cancelled.
        leave_request.cancel()
        self._leave_repository.update(leave_request)
        return leave_request_to_output_dto(leave_request)
    

