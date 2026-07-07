"""
ApproveLeaveUseCase.

An approver accepts a pending leave request, which debits the employee's leave balance.
"""

from src.use_cases.interfaces.dto import DecideLeaveInputDTO, LeaveRequestOutputDTO
from src.use_cases.interfaces.mappers import leave_request_to_output_dto
from src.use_cases.interfaces.employee_repository import EmployeeRepository
from src.use_cases.interfaces.leave_repository import LeaveRequestRepository
from src.entities.employee import EmployeeNotFoundError
from src.entities.leave_request import LeaveRequestNotFoundError, LeaveType 

class ApproveLeaveUseCase:
    def __init__(self, leave_repository: LeaveRequestRepository, employee_repository: EmployeeRepository) -> None:
        self._leave_repository = leave_repository
        self._employee_repository = employee_repository

    def execute(self, input_dto: DecideLeaveInputDTO) -> LeaveRequestOutputDTO:
        # Retrieve the leave request by ID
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
        self._ensure_balance_is_available(employee, leave_request)
        # The entity itself enforces the PENDING -> APPROVED rule.
        leave_request.approve(approver_id = input_dto.approver_id, comment = input_dto.comment)
        if leave_request.leave_type == LeaveType.ANNUAL:
            employee.debit_annual_leave(leave_request.duration_in_days)
        elif leave_request.leave_type == LeaveType.SICK:
            employee.debit_sick_leave(leave_request.duration_in_days)
        self._leave_repository.update(leave_request)
        self._employee_repository.update(employee)
        return leave_request_to_output_dto(leave_request)

    @staticmethod
    def _ensure_balance_is_available(employee, leave_request) -> None:
        days = leave_request.duration_in_days
        if leave_request.leave_type == LeaveType.ANNUAL:
            employee.debit_annual_leave(days)
            employee.credit_annual_leave(days)
        elif leave_request.leave_type == LeaveType.SICK:
            employee.debit_sick_leave(days)
            employee.credit_sick_leave(days)
