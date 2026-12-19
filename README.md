# DEI room scheduling: ontology, intelligent agents and PDDL planning

An intelligent room management system for the Department of Informatics Engineering (DEI) of the
University of Coimbra, run from the console. An **OWL ontology** (owlready2) models rooms, bookings,
people, activities, courses and equipment, and a reasoner infers new classes from them. **Two agents**
use the ontology as their knowledge base: one handles booking requests and the other resolves
conflicts. A **PDDL planner** schedules a semester's exams into suitable rooms.

Mini-Project 2 of **Knowledge, Reasoning and Planning (CRP)**, BSc in Artificial Intelligence and Data
Science (LIACD), University of Coimbra, 2025/26.

## Authors

- **Emerson Neto** ([@EmersonNeto4](https://github.com/EmersonNeto4))
- **Gonçalo Bento** ([@bentoagoncalo-lgtm](https://github.com/bentoagoncalo-lgtm))

### What I did

- **Agents architecture:** refactored the two agents to inherit from a common `BaseAgent`
  (shared room search, availability and time-overlap checks), plus later fixes to both agents.
- **Console application:** the core of `main.py` (environment setup, menu, interactive booking,
  cancellation and room-unavailability flows, consistency checks, statistics), with the reasoner run
  after each change. Gonçalo later reworked and extended it.
- **PDDL:** the first version of the domain and its later revisions, and the updated problem file.

Gonçalo wrote the ontology and the first version of both agents, the test suite used during development,
a rework of `main.py` with new features, and the planner script with the first problem file.

## How it works

```text
            dei_ontology.py (owlready2)
  base classes: Room, RoomBooking, Person (Teacher, Student),
  Activity (Lecture, Exam), Course, Equipment (Projector, PC)
  inferred:     LargeRoom, MediumRoom, SmallRoom, MultimediaRoom,
                PC_Lab, ExamBooking, TeacherBooking
                     │  knowledge base (HermiT reasoner)
          ┌──────────┴───────────┐
          ▼                      ▼
   BookingAgent           ConflictResolutionAgent
   rooms by capacity      detects and resolves conflicts,
   and equipment,         handles room unavailability,
   time conflicts,        reallocates affected bookings,
   priority substitution  checks cancellation rights, validates consistency
          └──────────┬───────────┘
                     ▼
              main.py (console menu)

  domain-dei.pddl + problem-dei.pddl ──▶ planner.py (unified-planning + Fast Downward)
  exam scheduling: each exam to a room of the right size, no room or course clashes
```

## Stack

Python 3 · owlready2 (OWL ontology and the HermiT reasoner, which needs Java) · PDDL ·
unified-planning with the Fast Downward planner.

## How to run

Requires Python 3 and a Java runtime (`java` on the `PATH`) for the reasoner.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS / Linux: source .venv/bin/activate
pip install owlready2 unified-planning up-fast-downward

python main.py      # console system: bookings, cancellations, room unavailability, statistics
python planner.py   # solve the exam scheduling problem in PDDL
```

## Files

```text
dei_ontology.py    ontology: classes, properties and inferred classes
agents.py          BaseAgent, BookingAgent, ConflictResolutionAgent
main.py            console application
domain-dei.pddl    PDDL domain (scheduling small, medium and large exams, and exams that need equipment)
problem-dei.pddl   PDDL problem (exams, rooms, courses and time slots)
planner.py         loads the PDDL files and solves them with Fast Downward
```

## Credits

The project brief is by the CRP teaching staff, University of Coimbra (not included).
