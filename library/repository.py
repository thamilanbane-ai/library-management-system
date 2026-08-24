from .models import Book, Member, Loan

class LibraryError(Exception):
    pass

class DuplicateISBN(LibraryError):
    pass

class NotFound(LibraryError):
    pass

class Unavailable(LibraryError):
    pass

class InMemoryRepository:
    def __init__(self):
        self.books: dict[str, Book] = {}
        self.members: dict[str, Member] = {}
        self.loans: dict[str, Loan] = {}

    def add_book(self, book: Book):
        if book.isbn in self.books: raise DuplicateISBN(book.isbn)
        self.books[book.isbn] = book

    def get_book(self, isbn: str) -> Book:
        try: return self.books[isbn]
        except KeyError: raise NotFound(isbn)

    def add_member(self, member: Member):
        if member.member_id in self.members: raise LibraryError(member.member_id)
        self.members[member.member_id] = member

    def get_member(self, member_id: str) -> Member:
        try: return self.members[member_id]
        except KeyError: raise NotFound(member_id)

    def save_loan(self, loan: Loan): self.loans[loan.loan_id] = loan
    def get_loan(self, loan_id: str) -> Loan:
        try: return self.loans[loan_id]
        except KeyError: raise NotFound(loan_id)
    def active_loans_for(self, member_id): return [x for x in self.loans.values() if x.member_id == member_id and x.active]
    def active_loans_for_book(self, isbn): return [x for x in self.loans.values() if x.isbn == isbn and x.active]
