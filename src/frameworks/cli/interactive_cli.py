"""
Interactive command-line application for the Frameworks & Drivers layer.

This module is the runtime entry point for the leave management system. It
builds the SQLite repositories, use cases, controller, and presenter, then
collects all user data from input() so the application can be used outside of
fixed demonstration scenarios.
"""

from __future__ import annotations

import json
import os
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from src.entities.employee import Employee
from src.entities.leave_request import LeaveStatus
from src.interface_adapters.controllers.leave_controller import LeaveController
from src.interface_adapters.repositories.sqlite_employee_repository import (
    SQLiteEmployeeRepository,
)
from src.interface_adapters.repositories.sqlite_leave_repository import (
    SQLiteLeaveRequestRepository,
)
from src.interface_adapters.presenters.leave_presenter import LeavePresenter
from src.use_cases.interfaces.approve_leave import ApproveLeaveUseCase
from src.use_cases.interfaces.cancel_leave import CancelLeaveUseCase
from src.use_cases.interfaces.list_leave_requests import ListLeaveRequestsUseCase
from src.use_cases.interfaces.reject_leave import RejectLeaveUseCase
from src.use_cases.interfaces.request_leave import RequestLeaveUseCase


DB_PATH = os.path.join(os.path.dirname(__file__), "leave_management.db")


def build_application() -> Tuple[LeaveController, SQLiteEmployeeRepository]:
    employee_repository = SQLiteEmployeeRepository(DB_PATH)
    leave_repository = SQLiteLeaveRequestRepository(DB_PATH)

    controller = LeaveController(
        request_leave_use_case=RequestLeaveUseCase(
            leave_repository, employee_repository
        ),
        approve_leave_use_case=ApproveLeaveUseCase(
            leave_repository, employee_repository
        ),
        reject_leave_use_case=RejectLeaveUseCase(
            leave_repository, employee_repository
        ),
        cancel_leave_use_case=CancelLeaveUseCase(
            leave_repository, employee_repository
        ),
        list_leave_requests_use_case=ListLeaveRequestsUseCase(leave_repository),
        presenter=LeavePresenter(),
    )
    return controller, employee_repository


def prompt_required(label: str) -> str:
    while True:
        value = input(label).strip()
        if value:
            return value
        print("Cette valeur est obligatoire.")


def prompt_optional(label: str) -> str:
    return input(label).strip()


def prompt_int(label: str, minimum: Optional[int] = None) -> int:
    while True:
        raw_value = prompt_required(label)
        try:
            value = int(raw_value)
        except ValueError:
            print("Veuillez saisir un nombre entier valide.")
            continue
        if minimum is not None and value < minimum:
            print(f"La valeur doit etre superieure ou egale a {minimum}.")
            continue
        return value


def prompt_date(label: str) -> date:
    while True:
        raw_value = prompt_required(label)
        try:
            return date.fromisoformat(raw_value)
        except ValueError:
            print("Date invalide. Utilisez le format AAAA-MM-JJ.")


def prompt_date_range() -> Tuple[date, date]:
    while True:
        start_date = prompt_date("Date de debut (AAAA-MM-JJ) : ")
        end_date = prompt_date("Date de fin (AAAA-MM-JJ) : ")
        if end_date < start_date:
            print("La date de fin ne peut pas etre avant la date de debut.")
            continue
        return start_date, end_date


def print_menu() -> None:
    print("===========================")
    print("Leave Management System")
    print("===========================")
    print("1. Ajouter un employe")
    print("2. Afficher les employes")
    print("3. Demander un conge")
    print("4. Voir toutes les demandes")
    print("5. Approuver une demande")
    print("6. Rejeter une demande")
    print("7. Annuler une demande")
    print("8. Consulter le solde d'un employe")
    print("9. Quitter")


def print_error(result: Dict[str, Any]) -> bool:
    if "error" not in result:
        return False
    print(f"Erreur [{result['error']}] : {result.get('message', '')}\n")
    return True


def print_leave_request(result: Dict[str, Any]) -> None:
    if print_error(result):
        return
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print()


def print_leave_requests(results: List[Dict[str, Any]]) -> None:
    if len(results) == 1 and print_error(results[0]):
        return
    if not results:
        print("Aucune demande trouvee.\n")
        return
    print(json.dumps(results, indent=2, ensure_ascii=False))
    print()


def add_employee(employee_repository: SQLiteEmployeeRepository) -> None:
    employee_id = prompt_required("ID employe : ")
    name = prompt_required("Nom : ")
    department = prompt_required("Departement : ")
    leave_balance = prompt_int("Solde de conge : ", minimum=0)

    employee_repository.add(
        Employee(
            employee_id=employee_id,
            full_name=name,
            department=department,
            annual_leave_balance=leave_balance,
        )
    )
    print("Employe enregistre avec succes.\n")


def list_employees(employee_repository: SQLiteEmployeeRepository) -> None:
    employees = employee_repository.list()
    if not employees:
        print("Aucun employe enregistre.\n")
        return

    for employee in employees:
        print(
            f"- {employee.employee_id} | {employee.full_name} | "
            f"{employee.department} | solde: {employee.leave_balance}"
        )
    print()


def request_leave(controller: LeaveController) -> None:
    employee_id = prompt_required("ID employe : ")
    start_date, end_date = prompt_date_range()
    reason = prompt_required("Raison : ")

    result = controller.request_leave(
        {
            "employee_id": employee_id,
            "leave_type": "ANNUAL",
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "reason": reason,
        }
    )
    print_leave_request(result)


def list_leave_requests(controller: LeaveController) -> None:
    status = prompt_optional(
        "Statut a filtrer PENDING/APPROVED/REJECTED/CANCELLED "
        "(laisser vide pour tous) : "
    ).upper()
    raw_input: Dict[str, str] = {}
    if status:
        allowed_statuses = [leave_status.value for leave_status in LeaveStatus]
        if status not in allowed_statuses:
            print(f"Statut invalide. Valeurs autorisees : {', '.join(allowed_statuses)}.\n")
            return
        raw_input["status"] = status

    print_leave_requests(controller.list_leave_requests(raw_input))


def approve_leave(controller: LeaveController) -> None:
    result = controller.approve_leave(
        {
            "leave_request_id": prompt_required("ID demande : "),
            "approver_id": prompt_required("ID approbateur : "),
            "comment": prompt_optional("Commentaire (optionnel) : "),
        }
    )
    print_leave_request(result)


def reject_leave(controller: LeaveController) -> None:
    result = controller.reject_leave(
        {
            "leave_request_id": prompt_required("ID demande : "),
            "approver_id": prompt_required("ID approbateur : "),
            "comment": prompt_optional("Commentaire (optionnel) : "),
        }
    )
    print_leave_request(result)


def cancel_leave(controller: LeaveController) -> None:
    result = controller.cancel_leave(
        {
            "leave_request_id": prompt_required("ID demande : "),
            "employee_id": prompt_required("ID employe : "),
        }
    )
    print_leave_request(result)


def show_employee_balance(employee_repository: SQLiteEmployeeRepository) -> None:
    employee_id = prompt_required("ID employe : ")
    employee = employee_repository.get_by_id(employee_id)
    if employee is None:
        print(f"Aucun employe trouve avec l'ID {employee_id}.\n")
        return
    print(f"Solde de {employee.full_name} : {employee.leave_balance} jour(s).\n")


def main() -> None:
    controller, employee_repository = build_application()
    print(f"Base SQLite : {DB_PATH}\n")

    try:
        while True:
            print_menu()
            choice = input("Votre choix : ").strip()
            print()

            if choice == "1":
                add_employee(employee_repository)
            elif choice == "2":
                list_employees(employee_repository)
            elif choice == "3":
                request_leave(controller)
            elif choice == "4":
                list_leave_requests(controller)
            elif choice == "5":
                approve_leave(controller)
            elif choice == "6":
                reject_leave(controller)
            elif choice == "7":
                cancel_leave(controller)
            elif choice == "8":
                show_employee_balance(employee_repository)
            elif choice == "9":
                print("Au revoir.")
                break
            else:
                print("Choix invalide. Veuillez saisir un nombre entre 1 et 9.\n")
    except (EOFError, KeyboardInterrupt):
        print("\nAu revoir.")


if __name__ == "__main__":
    main()
