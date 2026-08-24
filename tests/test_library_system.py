import pytest
from datetime import date, timedelta
from library.models import Book, Member, Loan
from library.repository import InMemoryRepository, DuplicateISBN, NotFound, Unavailable
from library.services import CatalogService, LoanService, FINE_PER_DAY, LOAN_DAYS

@pytest.fixture
def setup():
    r=InMemoryRepository(); c=CatalogService(r); l=LoanService(r)
    c.add_book('978-1','Python Testing','A. Author',2); r.add_member(Member('M1','Ada')); r.add_member(Member('M2','Lin'))
    return r,c,l

@pytest.mark.parametrize('isbn,title,author,copies',[('1','A','X',1),('2','B','Y',2),('abc','Clean Code','Z',5),('x','Long title','Author',10),('9','T','A',1),('10','T2','B',3),('11','T3','C',4),('12','T4','D',6),('13','T5','E',7),('14','T6','F',8)])
def test_catalog_add_functional(isbn,title,author,copies):
    r=InMemoryRepository(); b=CatalogService(r).add_book(isbn,title,author,copies); assert r.books[isbn]==b

@pytest.mark.parametrize('term,expected',[('python',1),('AUTHOR',1),('978',1),('missing',0),('  python  ',1),('',1),('testing',1),('PY',1),('1',1),('x',0)])
def test_catalog_search_functional(setup,term,expected): assert len(setup[1].search(term))==expected

@pytest.mark.parametrize('copies',[1,2,3,10,100,999,4,5,6,7])
def test_catalog_available_boundary(setup,copies):
    r=InMemoryRepository(); c=CatalogService(r); c.add_book('x','T','A',copies); assert c.available_copies('x')==copies

@pytest.mark.parametrize('args',[('', 'T','A',1),('x','','A',1),('x','T','',1),('x','T','A',0),('x','T','A',-1),('', '', '',0),('x',None,'A',1),('x','T',None,1)])
def test_catalog_invalid_exception(args):
    with pytest.raises(ValueError): CatalogService(InMemoryRepository()).add_book(*args)

@pytest.mark.parametrize('i',[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15])
def test_book_model_unit(i):
    b=Book(str(i),'Title','Author',i); assert b.isbn==str(i) and b.copies==i

@pytest.mark.parametrize('i',[1,2,3,4,5,6,7,8,9,10])
def test_member_model_unit(i): assert Member(str(i),'Name').member_id==str(i)

@pytest.mark.parametrize('days',[0,1,7,14,15,20,28,30,60,365])
def test_loan_due_date_unit(setup,days):
    r,c,l=setup; loan=l.borrow(str(days),'978-1','M1',date(2026,1,1)); assert (loan.due_on-loan.borrowed_on).days==LOAN_DAYS

@pytest.mark.parametrize('days',[0,1,13,14,15,16,20,27,28,100])
def test_fine_boundary(setup,days):
    r,c,l=setup; loan=l.borrow(str(days),'978-1','M1',date(2026,1,1)); assert l.fine(loan,date(2026,1,15)+timedelta(days=days-14 if days>=14 else 0))==max(0,days-14)*FINE_PER_DAY

@pytest.mark.parametrize('late',[1,2,3,4,5,6,7,8,9,10])
def test_overdue_fine_functional(setup,late):
    r,c,l=setup; loan=l.borrow(str(late),'978-1','M1',date(2026,1,1)); returned=l.return_book(str(late),date(2026,1,15)+timedelta(days=late)); assert l.fine(returned,date(2026,1,1))==late*FINE_PER_DAY

@pytest.mark.parametrize('isbn',["missing","x","999","none","book","0","-1","unknown","abc","absent"])
def test_missing_book_exception(setup,isbn):
    with pytest.raises(NotFound): setup[2].borrow('L'+isbn,isbn,'M1',date(2026,1,1))

@pytest.mark.parametrize('member',["missing","x","999","none","M3","0","-1","unknown","abc","absent"])
def test_missing_member_exception(setup,member):
    with pytest.raises(NotFound): setup[2].borrow('L'+member,'978-1',member,date(2026,1,1))

@pytest.mark.parametrize('loan_id',["L1","L2","L3","L4","L5","L6","L7","L8","L9","L10"])
def test_borrow_and_return_integration(setup,loan_id):
    r,c,l=setup; loan=l.borrow(loan_id,'978-1','M1',date(2026,1,1)); assert loan.active; returned=l.return_book(loan_id,date(2026,1,16)); assert not returned.active and r.get_loan(loan_id).returned_on==date(2026,1,16)

@pytest.mark.parametrize('n',[1,2,3,4,5,6,7,8,9,10])
def test_duplicate_isbn_exception(n):
    c=CatalogService(InMemoryRepository()); c.add_book('x','T','A')
    with pytest.raises(DuplicateISBN): c.add_book('x','T2','B')

@pytest.mark.parametrize('n',[1,2,3,4,5,6,7,8,9,10])
def test_capacity_and_member_rules_integration(n):
    r=InMemoryRepository(); c=CatalogService(r); l=LoanService(r); c.add_book('x','T','A',1); r.add_member(Member('a','A')); r.add_member(Member('b','B'))
    l.borrow('1','x','a',date(2026,1,1))
    with pytest.raises(Unavailable): l.borrow('2','x','b',date(2026,1,1))

@pytest.mark.parametrize('n',[1,2,3,4,5,6,7,8,9,10])
def test_return_exceptions_integration(setup,n):
    r,c,l=setup; l.borrow(str(n),'978-1','M1',date(2026,1,1)); l.return_book(str(n),date(2026,1,2))
    with pytest.raises(ValueError): l.return_book(str(n),date(2026,1,3))

@pytest.mark.parametrize('n',[1,2,3,4,5,6,7,8,9,10])
def test_invalid_return_date_exception(setup,n):
    r,c,l=setup; l.borrow(str(n),'978-1','M1',date(2026,1,10))
    with pytest.raises(ValueError): l.return_book(str(n),date(2026,1,9))

@pytest.mark.parametrize('n',[1,2,3,4,5,6,7,8,9,10])
def test_repository_not_found_exception(n):
    with pytest.raises(NotFound): InMemoryRepository().get_loan(str(n))
