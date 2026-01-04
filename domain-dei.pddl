(define (domain room_management_domain)
     (:requirements :negative-preconditions)
(:predicates 
    ;; Classes Bases
    (ROOM ?r) (ROOM_BOOKING ?b) (PERSON ?p) (ACTIVITY ?a) (COURSE ?c) (EQUIPMENT ?e)

    ;; Subclasses de Person
    (STUDENT ?p) (TEACHER ?p)

    ;; Subclasses de Activity
    (LECTURE ?l) (EXAM ?e)

    ;; Propriedade das Salas
    (room_large ?x) (room_medium ?x) (room_small ?x) (room_has_equipment ?x ?e)

    ;; Propriedade das Atividades
    (activity_large ?a) (activity_medium ?a) (activity_small ?a) (activity_requires_equipment ?a ?e)
    (activity_for_course ?a ?c) (activity_at_time ?a ?time)

    ;; Propriedade dos Bookings
    (booking_for_activity ?b ?a) (booking_at_room ?b ?r) (booking_at_time ?b ?time) (booking_confirmed ?b)

    ;; Estado do Sistema
    (activity_scheduled ?a) (room_occupied_at ?r ?time) (course_has_activity_at ?c ?time)

    ;; Relações temporais (para evitar conflitos)
    (same_time ?time1 ?time2)
)
;; Agendar exame pequeno
(:action schedule_small_exam
    :parameters (?a ?b ?r ?c ?time)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM ?r) (ROOM_BOOKING ?b) (COURSE ?c)
        (activity_small ?a) (room_small ?r) (activity_for_course ?a ?c) (activity_at_time ?a ?time)  
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?time)) (not (course_has_activity_at ?c ?time))
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r)
      (booking_at_time ?b ?time) (booking_confirmed ?b) (room_occupied_at ?r ?time) (course_has_activity_at ?c ?time)
    ))

;; Agendar exame médio
(:action schedule_medium_exam
    :parameters (?a ?b ?r ?c ?time)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c) 
        (activity_medium ?a) (room_medium ?r) (activity_for_course ?a ?c) (activity_at_time ?a ?time) 
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?time)) (not (course_has_activity_at ?c ?time))
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r)
        (booking_at_time ?b ?time) (booking_confirmed ?b) (room_occupied_at ?r ?time) (course_has_activity_at ?c ?time)
    )
  )
  
  ;; Agendar exame grande
  (:action schedule_large_exam
    :parameters (?a ?b ?r ?c ?time)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c)
        (activity_large ?a) (room_large ?r) (activity_for_course ?a ?c) (activity_at_time ?a ?time)
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?time)) (not (course_has_activity_at ?c ?time))
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r) 
        (booking_at_time ?b ?time) (booking_confirmed ?b) (room_occupied_at ?r ?time) (course_has_activity_at ?c ?time)
    )
  )
  
  ;; Agendar exame com equipamento específico
  (:action schedule_exam_with_equipment
    :parameters (?a ?b ?r ?c ?eq ?time)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c) (EQUIPMENT ?eq)
        (activity_requires_equipment ?a ?eq) (room_has_equipment ?r ?eq) (activity_for_course ?a ?c) (activity_at_time ?a ?time)
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?time)) (not (course_has_activity_at ?c ?time))
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r)
        (booking_at_time ?b ?time) (booking_confirmed ?b) (room_occupied_at ?r ?time) (course_has_activity_at ?c ?time)
    )
  )
)
