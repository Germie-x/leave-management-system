"""In-memory repository for Employee entities."""

from __future__ import annotations

from typing import Dict, List, Optional

from src.entities.employee import Employee
from src.use_cases.interfaces.employee_repository import EmployeeRepository


class InMemoryEmployeeRepository(EmployeeRepository):
    def __init__(self) -> None:
        self._storage: Dict[str, Employee] = {}

    def add(self, employee: Employee) -> None:
        self._storage[employee.employee_id] = employee

    def get_by_id(self, employee_id: str) -> Optional[Employee]:
        return self._storage.get(employee_id)

    def update(self, employee: Employee) -> None:
        self._storage[employee.employee_id] = employee

    def list(self) -> List[Employee]:
        return list(self._storage.values())

