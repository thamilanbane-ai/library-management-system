from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    author: str
    copies: int = 1


@dataclass(frozen=True)
class Member:
    member_id: str
    name: str


@dataclass(frozen=True)
class Loan:
    loan_id: str
    isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: Optional[date] = None

    @property
    def active(self) -> bool:
        return self.returned_on is None