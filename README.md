# SmartNest — Autonomous Smart Home Control System

SmartNest is a web-based smart home simulation designed to demonstrate the practical application of 12 Gang of Four (GoF) software design patterns.

The system provides centralized device management, lighting control, climate automation, security monitoring and estimated power consumption tracking.

## Academic Information

- University: International Information Technology University (IITU)
- Course: Software Design Patterns
- Course Code: SFT6212
- Project Topic: #21 — Autonomous Smart Home Control System
- Group: SIS-2414CS
- Academic Year: 2026

## Team Members

- Ayupov Bek
- Turmagambet Miras
- Temirtas Nartay

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend and business logic |
| Flask | Web application framework |
| SQLite | Persistent data storage |
| HTML5 | Page structure |
| CSS3 | Responsive interface and themes |
| JavaScript | Client-side interactions |
| Jinja2 | Dynamic HTML rendering |
| unittest | Automated testing |
| Git | Version control |

## Main Features

### Dashboard
- Smart home overview
- Interactive lighting controls
- Device status monitoring
- Recent activity history
- Light and dark themes

### Room and Device Management
- Room-based device organization
- Individual and grouped lighting control
- Adjustable brightness
- Dynamic light creation
- Smart TV and smart plug management
- Legacy device integration

### Automation
- Motion-based lighting
- Configurable automation rules
- Daily lighting schedules
- Simulation clock
- Automatic climate control
- Comfort and Eco modes

### Security
- Security system activation and deactivation
- Motion detection simulation
- Alarm state management
- Smart door lock control
- Smoke detection simulation

### Energy Monitoring
- Estimated power consumption
- Device-level power information
- Lighting and appliance load tracking

### Additional Features
- Demo account authentication
- Undo functionality
- Persistent SQLite storage
- Activity logging
- Design pattern reference page

## Design Patterns

The project implements 12 GoF design patterns across three categories.

### Creational Patterns

| Pattern | Application |
|---|---|
| Factory Method | Creation of different sensor types |
| Abstract Factory | Creation of room-specific device families |
| Builder | Step-by-step construction of automation rules |

### Structural Patterns

| Pattern | Application |
|---|---|
| Adapter | Integration of legacy lighting devices |
| Composite | Hierarchical management of lights and rooms |
| Decorator | Adding logging functionality to lighting operations |
| Facade | Simplified access to the lighting subsystem |

### Behavioral Patterns

| Pattern | Application |
|---|---|
| Command | Encapsulation and reversal of device operations |
| Observer | Event notification and automation |
| Strategy | Interchangeable climate control algorithms |
| State | Security system state transitions |
| Chain of Responsibility | Sequential validation of control requests |

## Project Structure

| Directory / File | Description |
|---|---|
| app.py | Application entry point |
| database/ | SQLite database initialization |
| models/ | Device models and abstractions |
| patterns/creational/ | Creational design patterns |
| patterns/structural/ | Structural design patterns |
| patterns/behavioral/ | Behavioral design patterns |
| nest/ | Main application logic and web interface |
| nest/static/ | CSS and JavaScript resources |
| nest/templates/ | HTML templates |
| tests/ | Automated unit and integration tests |
| requirements.txt | Python dependencies |

## Installation and Setup

### Prerequisites

- Python 3.14 (tested version)
- pip
- Git

### 1. Download the project

Clone this repository or download and extract its ZIP archive.

Open a terminal in the project directory.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows CMD:

```cmd
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open the following address in your browser:

http://127.0.0.1:5000

The SQLite database is initialized automatically.

## Demo Account

| Field | Value |
|---|---|
| Username | demo |
| Password | smartnest |

These credentials are intended exclusively for local demonstration.

## Automated Testing

Run all automated tests using the following command:

```bash
python -m unittest discover -s tests -v
```

### Test Results

| Test Category | Tests |
|---|---:|
| Device Models | 7 |
| Creational Patterns | 4 |
| Structural Patterns | 5 |
| Behavioral Patterns | 5 |
| Web Application | 1 |
| Application Integration | 6 |
| **Total** | **28** |

All 28 automated tests passed during the final local verification.

## Demonstration Scenarios

### Scenario 1 — Lighting Control

1. Open the Overview page.
2. Turn off all lights.
3. Select Undo.
4. Observe the restoration of the previous lighting state.

### Scenario 2 — Motion Automation

1. Turn off the hallway light.
2. Open the Automation page.
3. Enable the motion rule.
4. Select Simulate motion.
5. Observe the automatic activation of hallway lighting.

### Scenario 3 — Climate Control

1. Set the room temperature to 25°C.
2. Select Comfort mode and apply the settings.
3. Observe the cooling system activation.
4. Switch to Eco mode and apply the settings.
5. Observe the cooling system becoming idle.

### Scenario 4 — Security System

1. Open the Security page.
2. Select Arm away.
3. Simulate motion.
4. Observe the alarm state.
5. Disarm the system.

## System Limitations

SmartNest is an educational simulation. Physical IoT devices are represented by software models.

Sensor events and the simulation clock are controlled through the interface. Power consumption values are estimates based on simulated device states.

The application is intended for local academic demonstration.

## Project Objectives

- Demonstrate practical applications of software design patterns.
- Apply object-oriented programming principles.
- Promote modularity and maintainability.
- Reduce coupling between software components.
- Support extensibility and automated testing.

---

**SmartNest | Software Design Patterns | IITU | 2026**