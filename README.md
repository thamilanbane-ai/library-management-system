# Library Management System

A small, layered Python system for catalog management, borrowing, returns, due-date calculation, and overdue fines. The project is intentionally compact so that business rules can be tested at unit, boundary, exception, and integration levels.

## Run

```bash
python -m pytest -q
```

The test suite is organized into functional, boundary, and exception-handling categories and includes service-level integration tests using the in-memory repository.

## Core rule

The standard loan period is 14 days. An overdue item incurs a fine of $0.50 per late day.
