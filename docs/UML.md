# UML design: DZ-MedQueue

## Design choices for the team to confirm
- The brief does not set an emergency duration: 15 min is assumed.
- Only the secretary and the doctor can declare an emergency.
- An emergency goes ahead of waiting patients, without interrupting the current consultation.
- ABSENT is only reachable from APPELE.
- "Real time" means refreshing every 10 seconds.

## 1. Use case
Mermaid has no use case diagram type, so a flowchart is used.

```mermaid
flowchart LR
    P["Patient"]
    S["Secretary"]
    M["Doctor"]
    subgraph SYS["DZ-MedQueue (MVP scope)"]
        A(["Log in"])
        T(["Take a ticket online"])
        H(["Follow estimated time"])
        J(["Create a consultation day"])
        U(["Insert an emergency"])
        N(["Call the next patient"])
        AB(["Mark a patient absent"])
        C(["Start / finish a consultation"])
        R(["Recalculate estimated times"])
    end
    P --- A & T & H
    S --- A & J & U & N & AB
    M --- A & U & N & C
    T -. include .-> R
    U -. include .-> R
    AB -. include .-> R
    C -. include .-> R
```

## 2. Class
```mermaid
classDiagram
    class User {
        +int id
        +str name
        +str email
        +str password_hash
        +Role role
    }
    class Role {
        <<enumeration>>
        PATIENT
        SECRETARY
        DOCTOR
    }
    class ConsultationDay {
        +int id
        +date date
        +time start_time
        +bool is_open
        +recalculate_estimates()
        +call_next() Ticket
    }
    class Ticket {
        +int id
        +str patient_name
        +int number
        +TicketStatus status
        +datetime estimated_time
        +datetime consultation_started_at
        +datetime created_at
        +change_status(new_status)
    }
    class TicketStatus {
        <<enumeration>>
        EN_ATTENTE
        APPELE
        EN_CONSULTATION
        TERMINE
        ABSENT
    }
    class VisitReason {
        +int id
        +str label
        +int duration_minutes
        +bool is_priority
    }
    class Specialty {
        +int id
        +str name
    }
    User "0..1" --> "0..*" Ticket : owns
    User "1" --> "0..*" ConsultationDay : doctor
    ConsultationDay "1" *-- "0..*" Ticket : contains
    VisitReason "1" --> "0..*" Ticket : describes
    Specialty "1" --> "1..*" VisitReason : offers
    User ..> Role
    Ticket ..> TicketStatus
```

## 3. Sequence: taking a ticket and recalculating
```mermaid
sequenceDiagram
    actor U as Patient or secretary
    participant F as React frontend
    participant A as FastAPI route
    participant S as tickets service
    participant B as PostgreSQL
    U->>F: Chooses day and visit reason
    F->>A: POST /days/{id}/tickets (JWT)
    alt missing or invalid JWT
        A-->>F: 401
    else authenticated
        A->>S: create_ticket()
        S->>B: SELECT day FOR UPDATE, SELECT reason
        alt day or reason missing
            S-->>F: 404
        else patient declares an emergency, or doctor of another day
            S-->>F: 403
        else day closed, or patient already has an active ticket
            S-->>F: 409
        else creation allowed
            S->>S: next number
            S->>B: INSERT ticket
            S->>S: estimate_times() puts priority tickets first
            S->>B: UPDATE estimated times, COMMIT
            S-->>A: ticket
            A-->>F: 201 (number, position, estimated time)
            F-->>U: Shows the ticket and its QR code
        end
    end
```

## 4. Ticket state machine
```mermaid
stateDiagram-v2
    [*] --> EN_ATTENTE : ticket created [day is open]
    EN_ATTENTE --> APPELE : call [today and first in queue and no patient called or in consultation]
    APPELE --> EN_CONSULTATION : start
    APPELE --> ABSENT : mark absent
    EN_CONSULTATION --> TERMINE : finish
    TERMINE --> [*]
    ABSENT --> [*]
```
Any transition not drawn is forbidden (HTTP 409 response).

## 5. Activity: cascading recalculation
```mermaid
flowchart TD
    D([Start]) --> C["cursor = max(now, day start)"]
    C --> T{"Next called or in-consultation ticket?"}
    T -- in consultation --> E["cursor = max(cursor, consultation start + duration)"]
    T -- called --> F["cursor = cursor + duration"]
    E --> T
    F --> T
    T -- none left --> L["Sort EN_ATTENTE tickets: priority first, then by number"]
    L --> B{"Any ticket left?"}
    B -- yes --> G["estimate = cursor"]
    G --> H["cursor = cursor + reason duration"]
    H --> B
    B -- no --> Z([Return estimates])
```

## 6. Deployment and components
```mermaid
flowchart LR
    subgraph NAV["Browser (patient, practice)"]
        UI["React app"]
    end
    subgraph VER["Vercel"]
        ST["Static files (Vite build)"]
    end
    subgraph REN["Render: web service"]
        RT["FastAPI routes"] --> SV["Business services"] --> RP["SQLAlchemy models"]
    end
    subgraph NEO["Neon"]
        DB[("PostgreSQL")]
    end
    ST -- "HTTPS" --> UI
    UI -- "HTTPS / REST + JWT" --> RT
    RP -- "TLS / PostgreSQL" --> DB
```
No external API: the QR code is generated locally and the seed script imports `data/motifs.csv`.
