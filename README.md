
# Smart Roster Management System

### A Full-Stack Workforce Planning, Scheduling and Resource Management Application

## Project Overview

The **Smart Roster Management System** is a full-stack web application developed to simplify workforce planning, employee allocation and monthly roster management for multi-brand customer experience and operations teams.

The application provides a centralized platform to manage employees, brands, processes, pods, resource assignments, leave records and monthly work schedules.

It automates roster generation based on employee availability, operational calendars, weekly offs and minimum staffing requirements, helping reduce manual scheduling efforts and improve resource utilization.

---

## Key Features

- **Dashboard:** Centralized workforce overview with employee, brand, process, pod, assignment and leave statistics.
- **Employee Management:** Employee directory, employee registration and availability management.
- **Brand Management:** Management of multiple brands and their resource requirements.
- **Process Management:** Process-wise resource allocation and staffing configuration.
- **Pod Management:** Employee grouping and workforce organization.
- **Resource Assignments:** Employee-to-brand and process mapping with minimum staffing requirements.
- **Leave Management:** Leave, comp-off and public holiday management.
- **Automated Roster Generation:** Monthly roster generation based on availability and scheduling rules.
- **Roster Management:** View, search, filter and manually edit generated schedules.
- **Conflict Validation:** Identification of staffing shortages and coverage gaps.
- **CSV Export:** Export roster information for reporting and operational review.
- **Authentication:** JWT-based login and protected API access.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React 18, Vite, Axios |
| UI & Visualization | CSS, Recharts, Lucide Icons |
| Backend | Python 3.11, FastAPI |
| Database | SQLite, PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT, bcrypt |
| Version Control | Git, GitHub |
| Deployment | Render |

---

## Work Completed

### 1. Frontend Development
- Developed the application interface using React and Vite.
- Integrated dashboard metrics and data visualization.
- Created interfaces for employee, brand, process and pod management.
- Implemented monthly roster viewing and editing.
- Integrated API communication using Axios.

### 2. Backend Development
- Developed REST APIs using FastAPI.
- Implemented authentication and protected endpoints.
- Integrated SQLAlchemy for database operations.
- Implemented employee, brand, process, pod and assignment management.
- Developed leave and availability management functionality.

### 3. Automated Scheduling
- Implemented monthly roster generation.
- Incorporated operating calendars and public holidays.
- Considered employee assignments, approved leaves and weekly offs.
- Applied minimum staffing requirements during resource allocation.
- Generated WORK, OFF, WEEKLY_OFF, LEAVE and HOLIDAY statuses.

### 4. Roster Validation
- Developed coverage validation functionality.
- Identified staffing shortages and resource conflicts.
- Displayed required and available employee counts.
- Supported manual schedule modifications and revalidation.

### 5. Sample Data Implementation
The application includes sample data for demonstrating workforce allocation scenarios:

| Resource | Sample Data |
|---|---:|
| Employees | 32 |
| Brands | 22 |
| Processes | 5 |
| Pods | 4 |

The sample dataset includes single-resource and multi-resource brand allocation scenarios, along with backup resources.

---

## Scheduling Logic

The roster generation process follows these steps:

1. Select the required year and month.
2. Retrieve active employees and their assignments.
3. Check brand and process operating calendars.
4. Consider approved leave, comp-offs and weekly offs.
5. Identify eligible employees for each process.
6. Allocate employees according to minimum staffing requirements.
7. Generate monthly roster entries.
8. Identify and report any staffing coverage gaps.
9. Validate the generated roster.
10. Allow managers to make manual changes and validate again.

The system uses a rule-based scheduling approach to generate rosters while maintaining employee availability and operational requirements.

---

## Application Architecture

The application follows a frontend-backend architecture.

- **Frontend:** Handles user interaction, dashboard visualization, employee management and roster operations.
- **Backend:** Processes business logic, authentication, resource allocation, roster generation and validation.
- **Database:** Stores employee information, assignments, leave records, operational configurations and roster entries.
- **REST APIs:** Enable communication between the frontend and backend.

---

## Project Structure

```text
smart-roster-management-system/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   └── style.css
│   ├── package.json
│   └── index.html
│
├── README.md
├── APPROACH_NOTE.md
├── START_HERE.txt
├── render.yaml
└── .gitignore
```

---

## Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Git
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/apurvakesarkar46/smart-roster-management-system.git
cd smart-roster-management-system
```

### 2. Backend Setup

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Backend URL: http://localhost:8000

API Documentation: http://localhost:8000/docs

Health Check: http://localhost:8000/api/health

### 3. Frontend Setup

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local Vite URL displayed in the terminal.

---

## API Documentation

The backend provides REST API endpoints for application operations.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | User authentication |
| GET | `/api/auth/me` | Current user details |
| GET | `/api/health` | Backend health check |
| GET | `/api/dashboard` | Dashboard information |
| GET | `/api/master-data` | Retrieve application data |
| POST | `/api/employees` | Add employee |
| POST | `/api/assignments` | Create resource assignment |
| POST | `/api/leaves` | Add leave record |
| POST | `/api/rosters/generate` | Generate monthly roster |
| GET | `/api/rosters/YYYY-MM` | Retrieve monthly roster |
| GET | `/api/rosters/YYYY-MM/validate` | Validate roster |
| PATCH | `/api/roster-entries/{id}` | Update roster entry |

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

---

## Database Management

The application uses a relational database structure to manage:

- Employees
- Pods
- Brands
- Processes
- Resource Assignments
- Leave Records
- Public Holidays
- Roster Entries

SQLite is used for local development, with PostgreSQL support through the `DATABASE_URL` configuration.

---

## Deployment

The application is structured for deployment using **Render**.

The planned deployment architecture includes:

- Render Web Service for the FastAPI backend.
- Render Static Site for the React frontend.
- Render PostgreSQL for persistent database storage.

Production deployment requires appropriate environment variables, database configuration and frontend-backend API connectivity.

---
# Smart Roster Management System

A Full-Stack Workforce Planning and Employee Roster Management Application.

## 🌐 Live Project Links

**Frontend – Live Application:**  
https://smart-roster-management-system-cxuh.onrender.com

**Backend – Live API:**  
https://smart-roster-backend-nogd.onrender.com

**Backend – Interactive API Documentation:**  
https://smart-roster-backend-nogd.onrender.com/docs

**Backend – Health Check:**  
https://smart-roster-backend-nogd.onrender.com/api/health


---

# Design Decisions, Implementation Approach & Trade-offs

This section explains the key design decisions, implementation choices, constraints, and potential improvements considered while developing the Smart Roster Management System.

## 1. Data Modelling and Relationships

The system is designed around core entities such as Employees, Pods, Brands, Processes, Assignments, Leave, Holidays, and Roster Entries.

The Assignment entity connects employees with the brands and processes they are responsible for. This supports both single-resource and multi-resource operations while avoiding unnecessary data duplication.

This relational approach keeps workforce responsibilities flexible and allows the system to accommodate changing operational requirements.

## 2. Roster Generation and Constraint Handling

The roster generation process considers employee availability, approved leave, comp-off, weekly offs, public holidays, brand operating rules, and minimum staffing requirements.

The scheduler prioritises available assigned employees while avoiding unnecessary allocation of the same employee across multiple processes on the same day.

I chose a deterministic, rule-based scheduling approach because it is predictable, easier to understand, and simpler to validate. However, it does not guarantee a globally optimal allocation.

## 3. Single-Resource and Multi-Resource Brands

Staffing requirements are modelled at the brand-process assignment level rather than applying a single staffing rule to every brand.

This allows single-resource brands to operate with one assigned employee, while multi-resource brands can require multiple employees or processes.

This approach makes the system adaptable to different operational structures without requiring separate scheduling mechanisms for each brand type.

## 4. Handling Employee Unavailability

When an employee is unavailable, the scheduler excludes them from allocation based on approved leave, comp-off, or their designated weekly off.

It then checks whether other assigned employees can satisfy the staffing requirement. If no suitable replacement is available, the system identifies a coverage gap rather than assigning an unavailable employee.

This prioritises scheduling accuracy and operational transparency over artificially generating a complete roster.

## 5. Conflicting Requirements and Insufficient Staffing

The system identifies situations where available staffing falls below the required minimum and records them as critical coverage conflicts.

Instead of silently accepting an incomplete schedule, it provides information about the affected date, brand, process, required staffing, and available staffing.

Managers can review these conflicts and make appropriate changes before treating the roster as valid. This helps ensure that operational risks remain visible.

## 6. Automation and Human Decision-Making

Automation is used for repetitive activities such as roster generation, employee availability checks, and conflict detection.

However, important operational decisions remain under manager control, including assignment changes, leave approvals, manual roster adjustments, and conflict resolution.

This balance improves efficiency while allowing managers to account for business priorities and exceptional situations that automated rules may not fully understand.

## 7. Scalability and Future Architecture

The system uses a structured relational data model and separates frontend, backend, and database responsibilities.

This provides a foundation for supporting additional employees, brands, processes, and scheduling rules.

For larger workloads, I would consider the following improvements:

- Database indexing and query optimisation.
- Background scheduling jobs for larger roster-generation tasks.
- Stronger role-based access control.
- Audit history and roster version tracking.
- An optimisation-based scheduling engine such as Google OR-Tools.
- Automated testing and improved monitoring.

These improvements would help the system handle more complex workforce requirements reliably.

## 8. Improvements with an Additional Week

With another week of development, I would prioritise improving scheduling intelligence, validation, and reliability.

My main improvements would include:

1. **Scheduling Optimisation:** Introduce an optimisation-based scheduler to balance staffing requirements, employee workload, and weekly-off fairness.
2. **Shift Conflict Validation:** Strengthen validation to identify overlapping shifts across employee assignments.
3. **Automated Testing:** Add tests for employee availability, leave scenarios, minimum staffing, and conflict detection.
4. **Audit Tracking:** Maintain roster change history to improve accountability and traceability.
5. **Conflict Resolution:** Improve the workflow for identifying coverage gaps and suggesting suitable replacement employees.

These improvements would focus on operational reliability and usefulness rather than adding features purely for visual appeal.

## Overall Design Philosophy

My primary focus was to build a practical workforce planning system that generates understandable schedules, identifies staffing risks, and keeps managers informed.

I chose a transparent, rule-based approach for the initial implementation because predictable behaviour and explainable decisions are important in operational scheduling.

I have also considered the limitations of this approach and identified improvements that would help the system support more complex and large-scale workforce operations.

## Future Enhancements

- Advanced roster optimization using constraint-solving algorithms.
- Weekly-off fairness and employee preference management.
- Automated backup resource recommendations.
- Pod-lead approval workflows.
- Detailed audit logs and roster version history.
- Advanced shift-overlap validation.
- Automated notifications and reporting.
- Enhanced role-based access control.

---

## Project Outcome

The Smart Roster Management System brings workforce planning, resource allocation, leave management, automated scheduling and roster validation together in a centralized application.

The project demonstrates practical implementation of full-stack development, REST API integration, relational database management, authentication, business-rule implementation and automated scheduling.

---

## Author

**Apurva Kesarkar**

Computer Science & Engineering Student

- **LinkedIn:** [Apurva Kesarkar](https://linkedin.com/in/apurva-kesarkar-8004a5422)

---

