# Factory Machine Maintenance & Breakdown Management

An Odoo 19 module for managing factory machines, preventive/corrective/emergency maintenance, breakdown reporting, technician assignment, spare parts usage, and maintenance costs — built for **Textile / Spinning Mills**.

## Overview

This module gives a factory a single place to track its machines, plan recurring maintenance, log breakdowns, and manage the full repair lifecycle — from a machine going down to a technician being assigned, repair being carried out, and spare parts/cost being recorded.

**Workflow:**
```
Machine → Maintenance Schedule → Maintenance Request → Technician
Assigned → Repair Started → Completed
```

## Features

### Factory Machines
- Track machine name, unique code, department (via `hr.department`), manufacturer, purchase date, and image
- Live status: **Running / Under Maintenance / Breakdown / Inactive**, with quick action buttons to change status
- Auto-computed **total downtime hours** (from linked breakdowns) and **next maintenance date** (from linked schedules)
- Smart buttons to jump into a machine's Maintenance Requests and Breakdowns
- Full chatter/log support (`mail.thread`, `mail.activity.mixin`)

### Maintenance Schedules
- Define recurring **Preventive / Corrective / Emergency** schedules per machine with a frequency (in days)
- Auto-computed **next maintenance date** from last date + frequency
- Optional **auto-create request** flag
- Daily scheduled action (`ir.cron`) that checks due schedules and automatically raises Maintenance Requests

### Maintenance Requests
- Auto-numbered reference (`MR/<year>/0001`)
- Linked to a Machine, an optional Breakdown, and an optional Schedule
- Maintenance type (Preventive/Corrective/Emergency) and Priority (Low/Normal/High/Urgent)
- Technician assignment (`hr.employee`)
- Repair start/end datetime with auto-computed **duration**
- **Spare Parts** usage lines with quantity, unit cost, and auto-computed subtotal
- Auto-computed **spare part cost** and **total cost** (labor + spare parts)
- State flow: `Draft → Assigned → In Progress → Completed` (with Cancel / Reset to Draft)
- Completing a request automatically sets the machine back to Running and resolves the linked breakdown, if any

### Machine Breakdowns
- Auto-numbered reference (`BD/<year>/0001`)
- Severity levels: Low / Medium / High / Critical
- State flow: `Reported → Under Repair → Resolved`
- One click creates a linked emergency Maintenance Request (and flips the machine to Breakdown status)
- Auto-computed **downtime hours** from report time to resolution time
- Smart button to view all related Maintenance Requests

### Spare Parts Usage
- Line-item tracking of parts consumed per Maintenance Request (name, code, quantity, unit cost, subtotal)

### Security
- Dedicated **Machine Maintenance** module category with two access groups:
  - **User** — read/write/create on all models
  - **Manager** — full access including delete, plus implied User access

### Menus
```
Machine Maintenance
├── Machines
├── Operations
│   ├── Maintenance Requests
│   ├── Breakdowns
│   └── Schedules
└── Configuration
    └── Spare Parts
```

## Technical Details

- **Models**
  - `factory.machine`
  - `maintenance.schedule`
  - `maintenance.request`
  - `machine.breakdown`
  - `maintenance.spare.part`
- **Dependencies**: `base`, `mail`, `hr`
- **Sequences**
  - `maintenance.request` → prefix `MR/%(year)s/`, 4-digit padding
  - `machine.breakdown` → prefix `BD/%(year)s/`, 4-digit padding
- **Scheduled Action**: runs daily, auto-creates Maintenance Requests for schedules that are due

## Installation

1. Copy this module into your Odoo `addons` directory.
2. Update the apps list (Settings → Update Apps List).
3. Search for **Factory Machine Maintenance & Breakdown Management** and click Install.

## Screenshots

<img src="module screenshots/1.png" width="700"/>

<img src="module screenshots/2.png" width="700"/>

<img src="module screenshots/3.png" width="700"/>

## Author

**Tanvir**

## License

LGPL-3
