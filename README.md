<div align="center">

<img src="assets/banner.svg" alt="Lab Management - Laboratory Equipment Management & Reservation System" width="100%" />

<br />

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/GUI-Tkinter%20%2F%20ttk-FF8C00?style=for-the-badge" alt="Tkinter / ttk" />
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Git-GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Git and GitHub" />
  <img src="https://img.shields.io/badge/Status-Completed-success?style=for-the-badge" alt="Completed" />
</p>

<p><strong>A Python desktop application for managing laboratory equipment, reservations, and maintenance operations.</strong></p>

</div>

---

## 👥 Contributors

Developed by a team of five students at **Benha University**, Faculty of Computers and Artificial Intelligence.

| Contributor | Responsibility |
|---|---|
| Mahmoud EL Desouki | Backend Development |
| Marwan Messllam | Backend Development |
| Marwan Alsadany | GUI Development |
| Mahmoud Nader | GUI Development |
| Mahmoud Sayed | GUI Development |

---

## 📚 Table of Contents

- [Overview](#-overview)
- [Project Objectives](#-project-objectives)
- [Features and Modules](#-features-and-modules)
- [User Roles and Permissions](#-user-roles-and-permissions)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [Database Design](#-database-design)
- [Business Rules](#-business-rules)
- [Object-Oriented Design](#-object-oriented-design)
- [Project Structure](#-project-structure)
- [Team Collaboration](#-team-collaboration)
- [Getting Started](#-getting-started)
- [Testing](#-testing)
- [Project Outcomes](#-project-outcomes)
- [Documentation](#-documentation)
- [License](#-license)

---

## 📖 Overview

**Lab Management** is a Python-based desktop application designed to organize laboratory equipment, reservation requests, and maintenance operations in one centralized system.

The application supports two main types of users:

- **Administrators**, who manage equipment, review reservation requests, oversee maintenance, and generate utilization reports.
- **Researchers**, who browse equipment, submit reservation requests, and manage their own bookings.

Lab Management provides a structured workflow for laboratory resource management, helping reduce scheduling conflicts, improve equipment availability tracking, and maintain reliable operational records.

> **Project status:** Completed. Lab Management was developed as an academic software engineering project at Benha University.

---

## 🎯 Project Objectives

- Centralize laboratory equipment information and management.
- Organize equipment reservation workflows.
- Prevent overlapping reservations.
- Track equipment availability and maintenance status.
- Apply role-based access control.
- Maintain reservation history and operational records.
- Generate equipment utilization reports.
- Apply software engineering principles through a modular architecture.

---

## ✨ Features and Modules

### 1. 🔐 Authentication and Authorization

- Log in using a username and password.
- Validate user credentials and input.
- Identify user roles and permissions.
- Provide separate access levels for administrators and researchers.

### 2. 🧰 Equipment Management

- Add new equipment records.
- Update equipment information.
- Search for and display equipment.
- Manage equipment categories.
- Track equipment condition and availability.
- Retire equipment instead of permanently deleting records that may have related data.

**Equipment statuses**

| Status | Description |
|---|---|
| `Available` | The equipment is available for reservation. |
| `Under Maintenance` | The equipment is currently being maintained. |
| `Retired` | The equipment is permanently out of service. |

### 3. 📅 Reservation Management

- Create reservation requests.
- Approve or reject reservation requests.
- View reservation details.
- Cancel eligible reservations.
- Track reservation status.
- Prevent overlapping reservations for the same equipment.

**Reservation statuses**

| Status | Description |
|---|---|
| `Pending` | Waiting for approval. |
| `Approved` | The reservation has been approved. |
| `Rejected` | The reservation has been rejected. |
| `Cancelled` | The reservation has been cancelled. |
| `Completed` | The reservation has been completed. |

### 4. 🔧 Maintenance Management

- Report equipment faults.
- Create maintenance records.
- Update maintenance status.
- Track maintenance progress.
- Mark maintenance operations as completed.
- Update equipment availability according to its condition.

### 5. 📊 Reports and Analytics

The **Equipment Utilization Report** includes:

- Equipment name.
- Total number of reservations.
- Total completed reservation hours.
- Reservation statistics.

Reports can be exported to CSV format.

### 6. 📝 Reservation History

The system maintains a record of reservation status changes, including:

- Previous reservation status.
- New reservation status.
- User responsible for the change.
- Date and time of the change.
- Additional notes.

---

## 👥 User Roles and Permissions

Lab Management defines two primary user roles.

### 🛡️ Administrator

Administrators are responsible for managing the system and its operational processes.

| Area | Permissions |
|---|---|
| Authentication | Log in to the system. |
| Dashboard | View the administrative dashboard. |
| Equipment | Add, update, search, and display equipment. |
| Categories | Manage equipment categories. |
| Reservations | View all reservation requests. |
| Approval | Approve or reject reservation requests. |
| Cancellation | Cancel reservations according to system rules. |
| Maintenance | Manage maintenance operations. |
| Reports | View and export equipment utilization reports. |

### 🔬 Researcher

Researchers can browse equipment and manage their own reservation requests.

| Area | Permissions |
|---|---|
| Authentication | Log in to the system. |
| Equipment | Browse available equipment. |
| Search | Search by equipment name or category. |
| Details | View equipment information and condition. |
| Reservations | Create reservation requests. |
| My Reservations | View personal reservations. |
| Cancellation | Cancel eligible personal reservations. |

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core programming language. |
| Tkinter / ttk | Desktop graphical user interface. |
| SQLite | Relational database. |
| `sqlite3` | Python database connectivity. |
| `csv` | CSV report export. |
| Git | Version control. |
| GitHub | Collaboration and source code management. |

---

## 🏗️ System Architecture

Lab Management follows a **three-tier architecture**. Each layer has a distinct responsibility to keep the codebase modular, maintainable, and easier to test.

### 1. 🖥️ Presentation Layer

Responsible for displaying information and receiving user input.

**Main components**

- `app.py`
- `theme.py`
- `components/`
- Login, dashboard, equipment, reservation, maintenance, and reports views.

**Responsibilities**

- Display application screens.
- Receive and present user input.
- Display success and error messages.
- Call the appropriate business logic functions.
- Maintain a consistent user interface theme.
- Reuse shared UI components.
- Keep SQL queries out of the user interface.

### 2. ⚙️ Business Logic Layer

Responsible for processing data and enforcing application rules.

**Main components**

- Models
- Services
- Validators
- Custom exceptions

**Core services**

- `AuthService`
- `EquipmentService`
- `ReservationService`
- `MaintenanceService`
- `ReportService`

**Responsibilities**

- Validate user input.
- Enforce business rules.
- Verify user permissions.
- Coordinate operations involving multiple database tables.
- Handle application-level errors.

### 3. 🗄️ Data Access Layer

Responsible for database connectivity and SQL operations.

**Main components**

- `database.py`
- `schema.sql`
- Repositories

**Core repositories**

- `UserRepository`
- `CategoryRepository`
- `EquipmentRepository`
- `ReservationRepository`
- `MaintenanceRepository`
- `HistoryRepository`

**Responsibilities**

- Execute SQL queries.
- Insert, retrieve, and update records.
- Perform permitted deletion operations.
- Manage database transactions.
- Return structured data to the business logic layer.

### 🔄 Application Data Flow

```text
┌─────────────────────────┐
│    Presentation Layer   │
│       (Tkinter UI)      │
│  App / Theme /          │
│  Reusable Components    │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Business Logic Layer  │
│ Models / Services /     │
│ Validators / Exceptions │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│     Data Access Layer   │
│       Repositories      │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│      SQLite Database    │
└─────────────────────────┘
```

Results and errors return through the same layers in the opposite direction.

> **Architecture rule:** The presentation layer must not contain SQL queries, and the data access layer must not contain GUI-related code.

---

## 🗃️ Database Design

Lab Management uses a relational SQLite database organized around six interconnected tables.

| Table | Description |
|---|---|
| `Users` | Stores user information and account roles. |
| `Categories` | Stores equipment categories. |
| `Equipment` | Stores equipment details and status. |
| `Reservations` | Stores reservation requests. |
| `Maintenance` | Stores equipment maintenance records. |
| `Reservation_History` | Stores reservation status changes. |

### 🔗 Database Relationships

- One user can have multiple reservations.
- One user can report multiple maintenance issues.
- One user can make multiple reservation status changes.
- One category can contain multiple equipment items.
- One equipment item can have multiple reservations.
- One equipment item can have multiple maintenance records.
- One reservation can have multiple history records.

### 🔒 Database Constraints

The database design includes:

- **Primary keys (`PK`)** for all tables.
- **Foreign keys (`FK`)** to enforce relationships.
- **`UNIQUE` constraints** for fields that must be unique.
- **`NOT NULL` constraints** for required fields.
- **`CHECK` constraints** to validate values and statuses.
- **Foreign key enforcement** on every SQLite database connection.

Equipment with related records should not be permanently deleted. Instead, its status is changed to `Retired`.

### 📐 Entity Relationship Overview

```text
Users ─────────────< Reservations >──────────── Equipment
  │                       │                         │
  │                       ▼                         │
  │              Reservation_History                │
  │                                                 │
  └─────────────< Maintenance >─────────────────────┘

Categories ─────────────< Equipment
```

The detailed ERD and other project diagrams are maintained in the `diagrams/` directory.

---

## 📏 Business Rules

All business rules are implemented in the **business logic layer**, rather than directly in the GUI.

### 1. Reservation Conflict Prevention

A reservation cannot be created if another reservation for the same equipment overlaps with the requested time interval and has a status of `Pending` or `Approved`.

The overlap condition is:

```python
new_start < existing_end and new_end > existing_start
```

### 2. Equipment Availability

Equipment cannot be reserved if its status is:

- `Under Maintenance`
- `Retired`

### 3. Reservation Time Validation

- The reservation start time must be in the future.
- The reservation end time must be later than the start time.
- The maximum reservation duration is seven days.

### 4. Reservation Ownership

Researchers cannot view or cancel reservations belonging to other researchers.

### 5. Reservation Status Transitions

Only the following status transitions are allowed:

| Current Status | Allowed Next Status |
|---|---|
| `Pending` | `Approved` |
| `Pending` | `Rejected` |
| `Pending` | `Cancelled` |
| `Approved` | `Completed` |
| `Approved` | `Cancelled` |

`Rejected`, `Cancelled`, and `Completed` are final reservation states.

Every reservation status change is recorded in the `Reservation_History` table.

---

## 🧩 Object-Oriented Design

The project applies Object-Oriented Programming (OOP) to organize data and functionality into reusable classes.

### Model Classes

- `User`
- `Category`
- `Equipment`
- `Reservation`
- `Maintenance`
- `ReservationHistory`

### Service Classes

- `AuthService`
- `EquipmentService`
- `ReservationService`
- `MaintenanceService`
- `ReportService`

### Custom Exceptions

- `LabShareError`
- `ValidationError`
- `AuthenticationError`
- `NotFoundError`
- `PermissionError`
- `ConflictError`
- `DataAccessError`

Custom exceptions are used to provide structured error handling for validation, authentication, permission, and database operations.

---

## 📂 Project Structure

The project is organized into separate modules for the user interface, business logic, and database operations.

```text
Lab-Management/
│
├── main.py
├── config.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── banner.svg
│
├── ui/
│   ├── app.py
│   ├── theme.py
│   ├── components/
│   ├── login_view.py
│   ├── dashboard_view.py
│   ├── equipment_view.py
│   ├── reservation_view.py
│   ├── maintenance_view.py
│   └── reports_view.py
│
├── logic/
│   ├── exceptions.py
│   ├── validators.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── equipment.py
│   │   ├── category.py
│   │   ├── reservation.py
│   │   ├── maintenance.py
│   │   └── history.py
│   │
│   └── services/
│       ├── auth_service.py
│       ├── equipment_service.py
│       ├── reservation_service.py
│       ├── maintenance_service.py
│       └── report_service.py
│
├── data/
│   ├── database.py
│   ├── schema.sql
│   │
│   └── repositories/
│       ├── user_repository.py
│       ├── category_repository.py
│       ├── equipment_repository.py
│       ├── reservation_repository.py
│       ├── maintenance_repository.py
│       └── history_repository.py
│
├── reports/
│   └── csv_exporter.py
│
├── tests/
│   ├── test_auth.py
│   ├── test_equipment.py
│   └── test_reservations.py
│
└── diagrams/
```

---

## 🤝 Team Collaboration

Lab Management was developed collaboratively using Git and GitHub to organize contributions and reduce code conflicts.

### 🌿 Branching Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable project version. |
| `develop` | Integration branch for completed features. |
| `feature/*` | Individual feature branches. |

### 🔄 Development Workflow

1. Each team member creates a branch for the assigned task.
2. The required functionality is implemented.
3. The code is tested locally.
4. A Pull Request is opened targeting `develop`.
5. Another team member reviews the changes.
6. Approved changes are merged into `develop`.
7. The integrated system is tested before changes are merged into `main`.

Database design and shared function contracts were coordinated across the team to maintain consistency between the application layers.

### 👨‍💻 Shared Team Expectations

All team members contributed to the development and integration process.

- Follow the agreed architecture and naming conventions.
- Coordinate changes to shared components.
- Test functionality before integration.
- Maintain consistency between the application layers.
- Contribute to documentation and final delivery.

---

## 🚀 Getting Started

Follow these instructions to set up the project locally.

### Prerequisites

Make sure the following tools are installed:

- [Python 3.10 or later](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads/)

### 1. Clone the Repository

Replace `YOUR-USERNAME` with the repository owner's GitHub username.

```bash
git clone https://github.com/YOUR-USERNAME/Lab-Management.git
```

### 2. Navigate to the Project Directory

```bash
cd Lab-Management
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows (PowerShell / Command Prompt)**

```powershell
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Initialize the Database

Ensure the database is initialized according to the project's database setup before running the application.

### 7. Run the Application

```bash
python main.py
```

---

## 🧪 Testing

The project includes tests for essential application operations.

Testing covers:

- Authentication and authorization.
- Equipment management.
- Reservation creation and validation.
- Reservation conflict detection.
- Invalid user input.
- Database operations.
- CSV report export.

Run the test suite from the project root:

```bash
python -m unittest discover -s tests
```

---

## 🎓 Project Outcomes

Lab Management demonstrates the team's ability to:

1. Design a structured software architecture.
2. Build a relational database.
3. Apply Object-Oriented Programming.
4. Separate application responsibilities.
5. Implement business rules and validation.
6. Integrate graphical interfaces with a database.
7. Test application workflows and handle errors.
8. Collaborate effectively using Git and GitHub.

The project combines backend functionality, database design, and graphical interface development into a complete desktop application for laboratory resource management.

---

## 📄 Documentation

Additional project documentation and diagrams are maintained in the `diagrams/` directory.

The project documentation includes:

- System Architecture Diagram.
- Entity Relationship Diagram (ERD).
- Use Case Diagram.
- Activity Diagram.

---

## 📜 License

This project was developed for academic purposes.

No open-source license has been specified.

---

<div align="center">

**Lab Management**

*Organizing laboratory resources through structured management.*

</div>
