(define (domain room_management_domain)
    (:requirements :strips :typing :negative-preconditions)
    
    (:types
        ROOM ROOM_BOOKING ACTIVITY COURSE EQUIPMENT TIMESLOT
    )
    
    (:predicates 
        ;; Room relations
        (room_large ?r - ROOM) 
        (room_medium ?r - ROOM) 
        (room_small ?r - ROOM) 
        (room_has_equipment ?r - ROOM ?eq - EQUIPMENT)
        
        ;; Activity relations
        (activity_large ?a - ACTIVITY) 
        (activity_medium ?a - ACTIVITY) 
        (activity_small ?a - ACTIVITY) 
        (activity_requires_equipment ?a - ACTIVITY ?eq - EQUIPMENT)
        (activity_for_course ?a - ACTIVITY ?c - COURSE)
        
        ;; State relations
        (activity_scheduled ?a - ACTIVITY) 
        (room_occupied_at ?r - ROOM ?t - TIMESLOT) 
        (course_has_activity_at ?c - COURSE ?t - TIMESLOT)

        ;; Booking relations
        (booking_for_activity ?b - ROOM_BOOKING ?a - ACTIVITY)
        (booking_at_room ?b - ROOM_BOOKING ?r - ROOM)
        (booking_at_time ?b - ROOM_BOOKING ?t - TIMESLOT)
        (booking_confirmed ?b - ROOM_BOOKING)
    )

    (:action schedule_small_exam
        :parameters (?a - ACTIVITY ?b - ROOM_BOOKING ?r - ROOM ?c - COURSE ?t - TIMESLOT)
        :precondition (and
            (activity_small ?a) 
            (room_small ?r) 
            (activity_for_course ?a ?c)
            (not (activity_scheduled ?a)) 
            (not (room_occupied_at ?r ?t)) 
            (not (course_has_activity_at ?c ?t))
        )
        :effect (and 
            (activity_scheduled ?a) 
            (booking_for_activity ?b ?a) 
            (booking_at_room ?b ?r) 
            (booking_at_time ?b ?t) 
            (booking_confirmed ?b) 
            (room_occupied_at ?r ?t) 
            (course_has_activity_at ?c ?t)
        )
    )

    (:action schedule_medium_exam
        :parameters (?a - ACTIVITY ?b - ROOM_BOOKING ?r - ROOM ?c - COURSE ?t - TIMESLOT)
        :precondition (and
            (activity_medium ?a) 
            (room_medium ?r) 
            (activity_for_course ?a ?c)
            (not (activity_scheduled ?a)) 
            (not (room_occupied_at ?r ?t)) 
            (not (course_has_activity_at ?c ?t))
        )
        :effect (and 
            (activity_scheduled ?a) 
            (booking_for_activity ?b ?a) 
            (booking_at_room ?b ?r)
            (booking_at_time ?b ?t) 
            (booking_confirmed ?b) 
            (room_occupied_at ?r ?t) 
            (course_has_activity_at ?c ?t)
        )
    )

    (:action schedule_large_exam
        :parameters (?a - ACTIVITY ?b - ROOM_BOOKING ?r - ROOM ?c - COURSE ?t - TIMESLOT)
        :precondition (and
            (activity_large ?a) 
            (room_large ?r) 
            (activity_for_course ?a ?c)
            (not (activity_scheduled ?a)) 
            (not (room_occupied_at ?r ?t)) 
            (not (course_has_activity_at ?c ?t))
        )
        :effect (and 
            (activity_scheduled ?a) 
            (booking_for_activity ?b ?a) 
            (booking_at_room ?b ?r)
            (booking_at_time ?b ?t) 
            (booking_confirmed ?b) 
            (room_occupied_at ?r ?t) 
            (course_has_activity_at ?c ?t)
        )
    )

    (:action schedule_exam_with_equipment
        :parameters (?a - ACTIVITY ?b - ROOM_BOOKING ?r - ROOM ?c - COURSE ?eq - EQUIPMENT ?t - TIMESLOT)
        :precondition (and
            (activity_requires_equipment ?a ?eq) 
            (room_has_equipment ?r ?eq) 
            (activity_for_course ?a ?c)
            (not (activity_scheduled ?a)) 
            (not (room_occupied_at ?r ?t)) 
            (not (course_has_activity_at ?c ?t))
        )
        :effect (and 
            (activity_scheduled ?a) 
            (booking_for_activity ?b ?a) 
            (booking_at_room ?b ?r)
            (booking_at_time ?b ?t) 
            (booking_confirmed ?b) 
            (room_occupied_at ?r ?t) 
            (course_has_activity_at ?c ?t)
        )
    )
)