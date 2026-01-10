(define (problem room_management_problem)
    (:domain room_management_domain)
    
    (:objects 
        exam1 exam2 exam3 exam4 
        booking1 booking2 booking3 booking4 
        room_a room_b room_c 
        course_crp course_ia course_bd course_so 
        timeslot_morning timeslot_afternoon
    )
    
    (:init 
        ;; Declarar tipos das entidades
        (ACTIVITY exam1) (ACTIVITY exam2) (ACTIVITY exam3) (ACTIVITY exam4)
        (EXAM exam1) (EXAM exam2) (EXAM exam3) (EXAM exam4)
        
        (ROOM_BOOKING booking1) (ROOM_BOOKING booking2) (ROOM_BOOKING booking3) (ROOM_BOOKING booking4)
        
        (ROOM room_a) (ROOM room_b) (ROOM room_c)
        
        (COURSE course_crp) (COURSE course_ia) (COURSE course_bd) (COURSE course_so)
        
        (TIMESLOT timeslot_morning) (TIMESLOT timeslot_afternoon)
        
        ;; Propriedades das salas
        (room_small room_a)
        (room_medium room_b)
        (room_large room_c)
        
        ;; Propriedades dos exames (tamanho)
        (activity_small exam1)
        (activity_medium exam2)
        (activity_large exam3)
        (activity_medium exam4)
        
        ;; Exames associados a cursos
        (activity_for_course exam1 course_crp)
        (activity_for_course exam2 course_ia)
        (activity_for_course exam3 course_bd)
        (activity_for_course exam4 course_so)
    )
    
    (:goal 
        (and 
            (activity_scheduled exam1) 
            (activity_scheduled exam2) 
            (activity_scheduled exam3) 
            (activity_scheduled exam4)
        )
    )
)