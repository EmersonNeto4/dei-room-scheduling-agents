from owlready2 import *
from typing import List, Optional
import random

# Configuração do caminho JAVA
owlready2.JAVA_EXE = "java"

# Criação da ontologia
onto = get_ontology("http://crp.dei.uc.pt/room_management.owl")

with onto:
    # ========================================
    # CLASSES BASE
    # ========================================

    class Person(Thing):
        """Base class for people in the department"""

    class Teacher(Person):
        """Academic staff"""

    class Student(Person):
        """Students"""

    class Equipment(Thing):
        """Equipment items like projectors, PCs, etc."""
    
    class Projector(Equipment):
        """Projector equipment"""
    
    class PC(Equipment):
        """Personal Computer equipment"""
    
    class Whiteboard(Equipment):
        """Whiteboard equipment"""

    class Room(Thing):
        """Physical rooms in the department"""
    
    class Course(Thing):
        """Academic courses"""
        
    class Activity(Thing):
        """Events that take place in rooms"""

    class Lecture(Activity):
        """Standard classes"""

    class Exam(Activity):
        """Evaluation moments"""

    class RoomBooking(Thing):
        """Represents a reservation request or confirmation"""

    class Agent(Thing):
        """Intelligent agents that manage the system"""

    # ========================================
    # DATA PROPERTIES
    # ========================================

    class has_capacity(DataProperty, FunctionalProperty):
        domain = [Room]
        range = [int]

    class expected_attendees(DataProperty, FunctionalProperty):
        domain = [Activity]
        range = [int]

    class start_time(DataProperty, FunctionalProperty):
        domain = [RoomBooking, Activity]
        range = [int] # Simplificação: Hora inteira (ex: 14)

    class end_time(DataProperty, FunctionalProperty):
        domain = [RoomBooking, Activity]
        range = [int]

    class booking_status(DataProperty, FunctionalProperty):
        domain = [RoomBooking]
        range = [str]  # "pending", "confirmed", "rejected", "cancelled"
    
    class day_of_week(DataProperty, FunctionalProperty):
        domain = [RoomBooking, Activity]
        range = [str]  # "Monday", "Tuesday", etc.

    class duration(DataProperty, FunctionalProperty):
        domain = [Activity, RoomBooking]
        range = [int]  # duração em horas
    
    # ========================================
    # OBJECT PROPERTIES
    # ========================================

    class has_equipment(ObjectProperty):
        domain = [Room]
        range = [Equipment]

    class requires_equipment(ObjectProperty):
        domain = [Activity]
        range = [Equipment]

    class booked_by(ObjectProperty, FunctionalProperty):
        domain = [RoomBooking]
        range = [Person]

    class allocated_room(ObjectProperty, FunctionalProperty):
        domain = [RoomBooking]
        range = [Room]
    
    class has_activity(ObjectProperty, FunctionalProperty):
        domain = [RoomBooking]
        range = [Activity]
    
    class taught_by(ObjectProperty):
        domain = [Course]
        range = [Teacher]

    class enrolled_in(ObjectProperty):
        domain = [Student]
        range = [Course]

    class for_course(ObjectProperty, FunctionalProperty):
        domain = [Activity]
        range = [Course]
    
    class conflicts_with(ObjectProperty, SymmetricProperty):
        domain = [RoomBooking]
        range = [RoomBooking]
    
    # ========================================
    # CLASSES INFERIDAS (Lógica de 1ª Ordem)
    # ========================================

    # 1. LargeRoom: Salas com capacidade >= 50
    # FOL: LargeRoom(x) ↔ Room(x) ∧ has_capacity(x, c) ∧ c ≥ 50
    class LargeRoom(Room):
        equivalent_to = [Room & has_capacity.some(ConstrainedDatatype(int, min_inclusive=50))]
    
    # 2. SmallRoom: Salas com capacidade < 20
    # FOL: SmallRoom(x) ↔ Room(x) ∧ has_capacity(x, c) ∧ c < 20
    class SmallRoom(Room):
        equivalent_to = [Room & has_capacity.some(ConstrainedDatatype(int, max_exclusive=20))]

    # 3. MediumRoom: Salas com capacidade entre 20 e 49
    # FOL: MediumRoom(x) ↔ Room(x) ∧ has_capacity(x, c) ∧ 20 ≤ c < 50
    class MediumRoom(Room):
        equivalent_to = [Room & has_capacity.some(ConstrainedDatatype(int, min_inclusive=20, max_exclusive=50))]

    # 4. MultimediaRoom: Salas que possuem algum Projetor
    # FOL: MultimediaRoom(x) ↔ Room(x) ∧ ∃e (has_equipment(x, e) ∧ Projector(e))
    class MultimediaRoom(Room):
        equivalent_to = [Room & has_equipment.some(Projector)]

    # 5. PC_Lab: Salas que possuem algum PC
    # FOL: PC_Lab(x) ↔ Room(x) ∧ ∃e (has_equipment(x, e) ∧ PC(e))
    class PC_Lab(Room):
        equivalent_to = [Room & has_equipment.some(PC)]

    # 6. ExamBooking: Uma reserva destinada a um Exame
    # FOL: ExamBooking(b) ↔ RoomBooking(b) ∧ ∃a (has_activity(b, a) ∧ Exam(a))
    class ExamBooking(RoomBooking):
        equivalent_to = [RoomBooking & has_activity.some(Exam)]

    # 7. TeacherBooking: Uma reserva feita por um Professor
    # FOL: TeacherBooking(b) ↔ RoomBooking(b) ∧ ∃p (booked_by(b, p) ∧ Teacher(p))
    class TeacherBooking(RoomBooking):
        equivalent_to = [RoomBooking & booked_by.some(Teacher)]

# awdawd