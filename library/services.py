from datetime import date
from .models import Book, Member, Loan
from .repository import InMemoryRepository, NotFound, Unavailable

LOAN_DAYS = 14
FINE_PER_DAY = 0.50

class CatalogService:
    def __init__(self, repo: InMemoryRepository): self.repo = repo
    def add_book(self, isbn, title, author, copies=1):
        if not isbn or not title or not author: raise ValueError('book fields are required')
        if copies < 1: raise ValueError('copies must be positive')
        book = Book(isbn, title, author, copies); self.repo.add_book(book); return book
    def search(self, term):
        term = term.strip().lower()
        return [b for b in self.repo.books.values() if term in b.title.lower() or term in b.author.lower() or term in b.isbn.lower()]
    def available_copies(self, isbn):
        book = self.repo.get_book(isbn)
        return book.copies - len(self.repo.active_loans_for_book(isbn))

class LoanService:
    def __init__(self, repo: InMemoryRepository): self.repo = repo
    def borrow(self, loan_id, isbn, member_id, borrowed_on: date):
        if not loan_id or not isbn or not member_id: raise ValueError('loan fields are required')
        self.repo.get_book(isbn); self.repo.get_member(member_id)
        if self.repo.active_loans_for_book(isbn) and len(self.repo.active_loans_for_book(isbn)) >= self.repo.get_book(isbn).copies: raise Unavailable(isbn)
        if self.repo.active_loans_for(member_id): raise Unavailable('member already has an active loan')
        loan = Loan(loan_id, isbn, member_id, borrowed_on, borrowed_on.fromordinal(borrowed_on.toordinal()+LOAN_DAYS))
        self.repo.save_loan(loan); return loan
    def return_book(self, loan_id, returned_on: date):
        loan = self.repo.get_loan(loan_id)
        if not loan.active: raise ValueError('loan already returned')
        if returned_on < loan.borrowed_on: raise ValueError('return date precedes borrowing date')
        updated = Loan(loan.loan_id, loan.isbn, loan.member_id, loan.borrowed_on, loan.due_on, returned_on)
        self.repo.save_loan(updated); return updated
    def overdue_days(self, loan: Loan, on: date):
        end = loan.returned_on or on
        return max(0, (end - loan.due_on).days)
    def fine(self, loan: Loan, on: date): return round(self.overdue_days(loan, on) * FINE_PER_DAY, 2)
