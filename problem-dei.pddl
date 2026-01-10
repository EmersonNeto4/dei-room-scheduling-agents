(define (problem exam_scheduling)
  (:domain room_management_domain)
  
  (:objects
    room1 room2 room3 - ROOM
    exam1 exam2 exam3 - ACTIVITY
    course1 course2 - COURSE
    timeslot1 timeslot2 timeslot3 - TIMESLOT
    projector pc - EQUIPMENT
    booking1 booking2 booking3 - ROOM_BOOKING
  )
  
  (:init
    ; Definir salas
    (room_small room1)
    (room_medium room2)
    (room_large room3)
    
    ; Equipamento nas salas
    (room_has_equipment room2 projector)
    (room_has_equipment room3 projector)
    (room_has_equipment room3 pc)
    
    ; Exames
    (activity_small exam1)
    (activity_medium exam2)
    (activity_large exam3)
    
    ; Associar exames a cursos
    (activity_for_course exam1 course1)
    (activity_for_course exam2 course2)
    (activity_for_course exam3 course2)
    
    ; Requisitos de equipamento
    (activity_requires_equipment exam2 projector)
  )
  
  (:goal
    (and
      (activity_scheduled exam1)
      (activity_scheduled exam2)
      (activity_scheduled exam3)
    )
  )
)