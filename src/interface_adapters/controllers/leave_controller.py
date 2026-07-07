"""
LeaveController

The entry point used by Frameworks & Drivers(CLI or Web). 
The controller depends only on use case classes and DTOs.
"""
from datetime import date
from typing import Any, Dict, List, Optional
from src.use_cases.interfaces.dto import CancelLeaveInputDTO, DecideLeaveInputDTO, ListLeaveRequestsInputDTO, RequestLeaveInputDTO
from src.use_cases.interfaces.approve_leave import ApproveLeaveUseCase
from src.use_cases.interfaces.cancel_leave import CancelLeaveUseCase
from src.use_cases.interfaces.list_leave_requests import ListLeaveRequestsUseCase
from src.use_cases.interfaces.reject_leave import RejectLeaveUseCase
from src.use_cases.interfaces.request_leave import RequestLeaveUseCase
from src.entities.leave_request import LeaveStatus, LeaveType
from src.interface_adapters.presenters.leave_presenter import LeavePresenter

class LeaveController:
    def __init__(self,
            request_leave_use_case: RequestLeaveUseCase,
            approve_leave_use_case: ApproveLeaveUseCase,
            reject_leave_use_case: RejectLeaveUseCase,
            cancel_leave_use_case: CancelLeaveUseCase,
            list_leave_requests_use_case: ListLeaveRequestsUseCase,
            presenter: LeavePresenter) -> None:
        self._request_leave_use_case = request_leave_use_case
        self._approve_leave_use_case = approve_leave_use_case
        self._reject_leave_use_case = reject_leave_use_case
        self._cancel_leave_use_case = cancel_leave_use_case
        self._list_leave_use_case = list_leave_requests_use_case
        self._presenter = presenter

    def request_leave(self, raw_input: Dict[str, Any]) -> Dict[str, Any]:
        try:
            input_dto = RequestLeaveInputDTO(
                employee_id = raw_input["employee_id"],
                leave_type = LeaveType(raw_input["leave_type"]),
                start_date = date.fromisoformat(raw_input["start_date"]),
                end_date = date.fromisoformat(raw_input["end_date"]),
                reason = raw_input.get("reason", ""),
            ) 
            output_dto = self._request_leave_use_case.execute(input_dto)
            return self._presenter.presenter_one(output_dto)
        except Exception as error:
            return self._presenter.present_error(error) 
        
    def approve_leave(self, raw_input: Dict[str, Any]) -> Dict[str, Any]:
        try:
            input_dto = DecideLeaveInputDTO(
                leave_request_id = raw_input["leave_request_id"],
                approver_id = raw_input["approver_id"],
                comment = raw_input.get("comment", ""),
            )
            output_dto = self._approve_leave_use_case.execute(input_dto)
            return self._presenter.presenter_one(output_dto)
        except Exception as error:
            return self._presenter.present_error(error)
        
    def reject_leave(self, raw_input: Dict[str, Any]) -> Dict[str, Any]:
        try:
            input_dto = DecideLeaveInputDTO(
                leave_request_id = raw_input["leave_request_id"],
                approver_id = raw_input["approver_id"],
                comment = raw_input.get("comment", ""),
            )
            output_dto = self._reject_leave_use_case.execute(input_dto)
            return self._presenter.presenter_one(output_dto)
        except Exception as error:
            return self._presenter.present_error(error)
        
    def cancel_leave(self, raw_input: Dict[str, Any]) -> Dict[str, Any]:
        try:
            input_dto = CancelLeaveInputDTO(
                leave_request_id = raw_input["leave_request_id"],
                employee_id = raw_input["employee_id"],
            )
            output_dto = self._cancel_leave_use_case.execute(input_dto)
            return self._presenter.presenter_one(output_dto)
        except Exception as error:
            return self._presenter.present_error(error)
        
    def list_leave_requests(self, raw_input: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        try:
            raw_input = raw_input or {}
            status_raw = raw_input.get("status")
            input_dto = ListLeaveRequestsInputDTO(
                employee_id = raw_input.get("employee_id"),
                status = LeaveStatus(status_raw) if status_raw else None,
            )
            output_dtos = self._list_leave_use_case.execute(input_dto)

            return self._presenter.present_many(output_dtos)
        except Exception as error:
            return [self._presenter.present_error(error)]
    
