(define (domain room_management_domain)
     (:requirements :negative-preconditions)
(:predicates (ROOM ?r) (ROOM_BOOKING ?b) (ACTIVITY ?a)  (COURSE ?c) (EQUIPMENT ?eq)(TIMESLOT ?t)(EXAM ?a) 
    
    ;; Room relations
    (room_large ?r) (room_medium ?r) (room_small ?r) (room_has_equipment ?r ?eq)
    
    ;; Activity relations
    (activity_large ?a) (activity_medium ?a) (activity_small ?a) (activity_requires_equipment ?a ?eq)(activity_for_course ?a ?c)
    
    ;; State relations
    (activity_scheduled ?a) (room_occupied_at ?r ?t) (course_has_activity_at ?c ?t)

    ;; Booking relations
    (booking_for_activity ?b ?a)(booking_at_room ?b ?r)(booking_at_time ?b ?t)(booking_confirmed ?b)
)

;; Agendar exame pequeno
(:action schedule_small_exam
    :parameters (?a ?b ?r ?c ?t)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c)(TIMESLOT ?t) ;; Definir os parametros
        (activity_small ?a) (room_small ?r) (activity_for_course ?a ?c) ;; Verificar se a atividade e pequena e a sala e pequena
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?t)) (not (course_has_activity_at ?c ?t)) ;; Verificar se a sala e o curso estao livres naquele horario
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r) 
        (booking_at_time ?b ?t) (booking_confirmed ?b) (room_occupied_at ?r ?t) (course_has_activity_at ?c ?t) ;; Marcar a atividade como agendada, reservar a sala e o horario
    )
)

;; Agendar exame médio
(:action schedule_medium_exam
    :parameters (?a ?b ?r ?c ?t)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c)(TIMESLOT ?t) ;; Definir os parametros
        (activity_medium ?a) (room_medium ?r) (activity_for_course ?a ?c) ;; Verificar se a atividade e media e a sala e media
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?t)) (not (course_has_activity_at ?c ?t)) ;; Verificar se a sala e o curso estao livres naquele horario
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r) ;; Marcar a atividade como agendada, reservar a sala e o horario
        (booking_at_time ?b ?t) (booking_confirmed ?b) (room_occupied_at ?r ?t) (course_has_activity_at ?c ?t)
    )
)

;; Agendar exame grande
(:action schedule_large_exam
    :parameters (?a ?b ?r ?c ?t)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c)(TIMESLOT ?t) ;; Definir os parametros
        (activity_large ?a) (room_large ?r) (activity_for_course ?a ?c) ;; Verificar se a atividade e grande e a sala e grande
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?t)) (not (course_has_activity_at ?c ?t)) ;; Verificar se a sala e o curso estao livres naquele horario
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r) ;; Marcar a atividade como agendada, reservar a sala e o horario
        (booking_at_time ?b ?t) (booking_confirmed ?b) (room_occupied_at ?r ?t) (course_has_activity_at ?c ?t)
    )
)

;; Agendar exame com equipamento específico
(:action schedule_exam_with_equipment
    :parameters (?a ?b ?r ?c ?eq ?t)
    :precondition (and (ACTIVITY ?a) (EXAM ?a) (ROOM_BOOKING ?b) (ROOM ?r) (COURSE ?c) (EQUIPMENT ?eq)(TIMESLOT ?t) ;; Definir os parametros
        (activity_requires_equipment ?a ?eq) (room_has_equipment ?r ?eq) (activity_for_course ?a ?c) ;; Verificar se a atividade requer o equipamento e a sala tem o equipamento
        (not (activity_scheduled ?a)) (not (room_occupied_at ?r ?t)) (not (course_has_activity_at ?c ?t)) ;; Verificar se a sala e o curso estao livres naquele horario
    )
    :effect (and (activity_scheduled ?a) (booking_for_activity ?b ?a) (booking_at_room ?b ?r) ;; Marcar a atividade como agendada, reservar a sala e o horario
        (booking_at_time ?b ?t) (booking_confirmed ?b) (room_occupied_at ?r ?t) (course_has_activity_at ?c ?t)
    )
)
)