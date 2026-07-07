"""
===============================================================================================
LAYER 2: USECASES (Application Business rule)
===============================================================================================
an empoyee requests a leave period.
"""

import uuid
from src.use_cases.interfaces.dto import LeaveRequestOutputDTO, LeaveRequestInputDTO
from src.use_cases.interfaces.mappers import leave_request_to_output_dto
from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.employee import Employee, EmployeeNotFoundError, InsufficientLeaveBalanceError
from src.entities.leave_request import LeaveRequest, LeaveType

class RequestLeaveUseCase:
    def __init__(self,leave_repository: LeaveRequestRepository, employee_repository: EmployeeRepository) -> None:
        self._leave_repository = leave_repository
        self._employee_repository = employee_repository

    def execute(self, input_dto: LeaveRequestInputDTO) -> LeaveRequestOutputDTO:
        employee = self._employee_repository.get_by_id(input_dto.employee_id)
        if employee is None:
            raise EmployeeNotFoundError(f"No employee found with id {input_dto.employee_id}.")
        
        leave_request = LeaveRequest(leave_request_id = str(uuid.uuid4()),
        employee_id = input_dto.employee_id,
        leave_type = input_dto.leave_type,
        start_date = input_dto.start_date,
        end_date = input_dto.end_date,
        reason = input_dto.reason)

        self._check_balance(employee, leave_request)
        self._leave_repository.save(leave_request)

        return leave_request_to_output_dto(leave_request)
    
    @staticmethod
    def _check_balance(employee: Employee, leave_request: LeaveRequest) -> None:
        """Fail fast if the balance is already insufficient, 
        even though the actual debit only happens on approval."""
        days = leave_request.duration_in_days
        if leave_request.leave_type == LeaveType.ANNUAL:
            available = employee.annual_leave_balance
        elif leave_request.leave_type == LeaveType.SICK:
            available = employee.sick_leave_balance
        else:
            return # UNPAID leave don't have balance
        
        if days > available:
            raise InsufficientLeaveBalanceError(f"Requested {days} day(s) but only {available} available")
        
