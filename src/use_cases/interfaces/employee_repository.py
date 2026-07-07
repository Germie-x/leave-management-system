"""
======================================================================================================
EmployeeRepository (interface)
Belongs to the Use Cases layer
======================================================================================================
"""
from abc import ABC, abstractmethod 
from typing import List, Optional
from src.entities.employee import Employee

class EmployeeRepository(ABC):

    @abstractmethod
    def add(self, employee: Employee) -> None:
        """Create or replace an employee."""

    @abstractmethod
    def get_by_id(self, employee_id: str) -> Optional[Employee]:
        """Retrieve an employee by id, or None if not found."""

    @abstractmethod
    def update(self, employee: Employee) -> None:
        """Persist changes made to an existing employee.""" 

    @abstractmethod
    def list(self) -> List[Employee]:
        """List all employees."""
