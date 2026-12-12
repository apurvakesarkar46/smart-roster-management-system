# Approach Note — Smart Roster Management System

I approached roster planning as a constraint and resource-allocation problem rather than a calendar UI. The central model separates people, pods, brands and processes, then uses an Assignment entity to connect an employee to a specific brand-process pair. Operating calendars and minimum staffing are stored at that assignment level so two processes under the same brand can follow different rules.

The monthly generator works date by date. It first applies the brand-process calendar, then removes employees unavailable due to approved leave or their configured weekly off. It selects eligible assigned staff and writes a roster entry for each assignment. It also writes employee-level OFF/LEAVE/HOLIDAY markers. The validation endpoint independently checks the generated roster against every active assignment's daily minimum staffing requirement.

I chose FastAPI and SQLAlchemy because they provide a clear API/data layer and keep scheduling logic in Python, where it can be extended to an optimization solver. React provides a responsive operations console with company-level metrics, roster tables, master data and conflict views. SQLite keeps local setup simple; PostgreSQL is supported for deployment.

The deliberate trade-off is reliability and explainability over pretending every roster is feasible. When a single-resource employee is unavailable on a required day, the system reports the coverage gap instead of silently breaking a weekly-off or leave rule. Managers can add backup assignments, adjust approved availability and regenerate. The current engine is a deterministic greedy baseline; a production-scale version should use OR-Tools CP-SAT for global optimization, fairness and cross-brand shift constraints.
