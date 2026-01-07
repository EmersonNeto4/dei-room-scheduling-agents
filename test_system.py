from owlready2 import *
from dei_ontology import onto
from agents import BookingAgent, ConflictResolutionAgent
from datetime import datetime

# test_system.py (adicionar no início após imports)

def sync_and_report(ontology, context=""):
    """
    Sincroniza o reasoner e reporta classes inferidas
    """
    print(f"\n[DEBUG] {'='*60}")
    print(f"[DEBUG] SINCRONIZANDO REASONER {context}")
    print(f"[DEBUG] {'='*60}")
    
    # Sincronizar com os mesmos parâmetros do professor
    sync_reasoner(ontology, infer_property_values=True, debug=False)
    
    print(f"[DEBUG] Reasoner sincronizado com sucesso")
    
    # Reportar classes inferidas de salas
    large_rooms = list(ontology.LargeRoom.instances())
    medium_rooms = list(ontology.MediumRoom.instances())
    small_rooms = list(ontology.SmallRoom.instances())
    multimedia_rooms = list(ontology.MultimediaRoom.instances())
    pc_labs = list(ontology.PC_Lab.instances())
    
    print(f"[DEBUG] Classes inferidas de salas:")
    print(f"[DEBUG]   - LargeRoom: {len(large_rooms)} salas")
    for room in large_rooms:
        cap = room.has_capacity if hasattr(room, 'has_capacity') else '?'
        print(f"[DEBUG]       {room.name} (cap: {cap})")
    
    print(f"[DEBUG]   - MediumRoom: {len(medium_rooms)} salas")
    for room in medium_rooms:
        cap = room.has_capacity if hasattr(room, 'has_capacity') else '?'
        print(f"[DEBUG]       {room.name} (cap: {cap})")
    
    print(f"[DEBUG]   - SmallRoom: {len(small_rooms)} salas")
    for room in small_rooms:
        cap = room.has_capacity if hasattr(room, 'has_capacity') else '?'
        print(f"[DEBUG]       {room.name} (cap: {cap})")
    
    print(f"[DEBUG]   - MultimediaRoom: {len(multimedia_rooms)} salas")
    print(f"[DEBUG]   - PC_Lab: {len(pc_labs)} salas")
    
    # Reportar classes inferidas de bookings
    exam_bookings = list(ontology.ExamBooking.instances())
    teacher_bookings = list(ontology.TeacherBooking.instances())
    
    print(f"[DEBUG] Classes inferidas de bookings:")
    print(f"[DEBUG]   - ExamBooking: {len(exam_bookings)} reservas")
    for booking in exam_bookings:
        status = booking.booking_status if hasattr(booking, 'booking_status') else '?'
        activity = booking.has_activity.name if hasattr(booking, 'has_activity') else '?'
        print(f"[DEBUG]       {booking.name} [{status}] - {activity}")
    
    print(f"[DEBUG]   - TeacherBooking: {len(teacher_bookings)} reservas")
    
    print(f"[DEBUG] {'='*60}\n")

print("\n" + "="*70)
print("SISTEMA DE GESTAO DE SALAS - DEI")
print("Teste Completo dos Agentes")
print("="*70)

print("\n[SETUP] Criando dados de teste na ontologia...")

with onto:
    # ========================================
    # EQUIPAMENTO
    # ========================================
    print("  - Criando equipamento...")
    projector_1 = onto.Projector("projector_1")
    projector_2 = onto.Projector("projector_2")
    pc_1 = onto.PC("pc_1")
    pc_2 = onto.PC("pc_2")
    whiteboard_1 = onto.Whiteboard("whiteboard_1")
    whiteboard_2 = onto.Whiteboard("whiteboard_2")
    
    # ========================================
    # SALAS
    # ========================================
    print("  - Criando salas...")
    
    # Sala pequena (15 pessoas)
    room_small_1 = onto.Room("room_small_1")
    room_small_1.has_capacity = 15
    room_small_1.has_equipment = [whiteboard_1]
    
    # Sala media (30 pessoas)
    room_medium_1 = onto.Room("room_medium_1")
    room_medium_1.has_capacity = 30
    room_medium_1.has_equipment = [projector_1, whiteboard_1]
    
    room_medium_2 = onto.Room("room_medium_2")
    room_medium_2.has_capacity = 35
    room_medium_2.has_equipment = [projector_2, whiteboard_2]
    
    # Sala grande (60 pessoas)
    room_large_1 = onto.Room("room_large_1")
    room_large_1.has_capacity = 60
    room_large_1.has_equipment = [projector_1, pc_1, whiteboard_1]
    
    # Laboratorio (25 pessoas com PCs)
    room_lab_1 = onto.Room("room_lab_1")
    room_lab_1.has_capacity = 25
    room_lab_1.has_equipment = [projector_2, pc_2, whiteboard_2]
    
    # ========================================
    # PROFESSORES
    # ========================================
    print("  - Criando professores...")
    prof_pedro = onto.Teacher("prof_pedro")
    prof_ricardo = onto.Teacher("prof_ricardo")
    prof_ana = onto.Teacher("prof_ana")
    prof_joao = onto.Teacher("prof_joao")
    
    # ========================================
    # ESTUDANTES (para testes de validacao)
    # ========================================
    print("  - Criando estudantes...")
    student_alice = onto.Student("student_alice")
    student_bob = onto.Student("student_bob")
    
    # ========================================
    # CURSOS
    # ========================================
    print("  - Criando cursos...")
    course_crp = onto.Course("CRP")
    course_crp.taught_by = [prof_pedro]
    
    course_ia = onto.Course("IA")
    course_ia.taught_by = [prof_ricardo]
    
    course_bd = onto.Course("BD")
    course_bd.taught_by = [prof_ana]
    
    course_so = onto.Course("SO")
    course_so.taught_by = [prof_joao]
    
    # ========================================
    # ATIVIDADES - AULAS
    # ========================================
    print("  - Criando atividades (aulas e exames)...")
    
    lecture_crp_1 = onto.Lecture("lecture_crp_week1")
    lecture_crp_1.expected_attendees = 28
    lecture_crp_1.for_course = course_crp
    lecture_crp_1.requires_equipment = [projector_1]
    
    lecture_ia_1 = onto.Lecture("lecture_ia_week1")
    lecture_ia_1.expected_attendees = 25
    lecture_ia_1.for_course = course_ia
    lecture_ia_1.requires_equipment = [projector_1]
    
    lecture_bd_1 = onto.Lecture("lecture_bd_week1")
    lecture_bd_1.expected_attendees = 20
    lecture_bd_1.for_course = course_bd
    lecture_bd_1.requires_equipment = [projector_1]
    
    lecture_so_1 = onto.Lecture("lecture_so_week1")
    lecture_so_1.expected_attendees = 12
    lecture_so_1.for_course = course_so
    lecture_so_1.requires_equipment = []
    
    # ========================================
    # ATIVIDADES - EXAMES
    # ========================================
    exam_crp_final = onto.Exam("exam_crp_final")
    exam_crp_final.expected_attendees = 55
    exam_crp_final.for_course = course_crp
    exam_crp_final.requires_equipment = []
    
    exam_ia_final = onto.Exam("exam_ia_final")
    exam_ia_final.expected_attendees = 30
    exam_ia_final.for_course = course_ia
    exam_ia_final.requires_equipment = []

print("[SETUP] Dados criados com sucesso!")
print(f"  Total de salas: {len(list(onto.Room.instances()))}")
print(f"  Total de professores: {len(list(onto.Teacher.instances()))}")
print(f"  Total de cursos: {len(list(onto.Course.instances()))}")
print(f"  Total de atividades: {len(list(onto.Activity.instances()))}")

# SYNC 1: Após criar todos os dados
sync_and_report(onto, "- Após criação de dados")

# Inicializar agentes
print("\n" + "="*70)
print("[INIT] Inicializando agentes...")
print("="*70)

booking_agent = BookingAgent(onto)
conflict_agent = ConflictResolutionAgent(onto)

# CENARIO 1: Bookings Normais
print("\n" + "="*70)
print("CENARIO 1: BOOKINGS NORMAIS (sem conflitos)")
print("="*70)

booking_1 = booking_agent.process_booking_request(
    activity=lecture_crp_1,
    person=prof_pedro,
    start=14,
    end=16,
    day="Monday"
)

booking_2 = booking_agent.process_booking_request(
    activity=lecture_ia_1,
    person=prof_ricardo,
    start=10,
    end=12,
    day="Monday"
)

booking_3 = booking_agent.process_booking_request(
    activity=lecture_bd_1,
    person=prof_ana,
    start=14,
    end=16,
    day="Tuesday"
)

# SYNC 2: Após cenário 1
sync_and_report(onto, "- Após CENARIO 1 (bookings normais)")

# CENARIO 2: Substituição por prioridade
print("\n" + "="*70)
print("CENARIO 2: SUBSTITUICAO POR PRIORIDADE (Exam > Lecture)")
print("="*70)

print("\n[DEBUG] Estado ANTES da substituicao:")
if booking_1:
    print(f"[DEBUG]   Booking 1: {booking_1.name}")
    print(f"[DEBUG]   Status: {booking_1.booking_status}")
    print(f"[DEBUG]   Sala: {booking_1.allocated_room.name}")
    print(f"[DEBUG]   Horario: {booking_1.day_of_week} {booking_1.start_time}:00-{booking_1.end_time}:00")

booking_4 = booking_agent.process_booking_request(
    activity=exam_crp_final,
    person=prof_pedro,
    start=14,
    end=17,
    day="Monday"
)

print("\n[DEBUG] Estado APOS a tentativa de substituicao:")
if booking_1:
    print(f"[DEBUG]   Booking 1 (aula CRP):")
    print(f"[DEBUG]   Status: {booking_1.booking_status}")
    if booking_1.booking_status == "cancelled":
        print(f"[DEBUG]   >>> AULA FOI CANCELADA <<<")

if booking_4:
    print(f"[DEBUG]   Booking 4 (exame CRP):")
    print(f"[DEBUG]   Status: {booking_4.booking_status}")
    print(f"[DEBUG]   Sala: {booking_4.allocated_room.name}")
    print(f"[DEBUG]   >>> EXAME FOI APROVADO E SUBSTITUI AULA <<<")

# SYNC 3: Após substituição
sync_and_report(onto, "- Após CENARIO 2 (substituição Exam > Lecture)")

# CENARIO 3: Rejeição
print("\n" + "="*70)
print("CENARIO 3: REJEICAO POR FALTA DE PRIORIDADE")
print("="*70)

booking_5 = booking_agent.process_booking_request(
    activity=lecture_so_1,
    person=prof_joao,
    start=15,
    end=17,
    day="Monday"
)

print("\n[DEBUG] Resultado:")
if booking_5:
    print(f"[DEBUG]   ERRO: Aula foi aprovada (esperava rejeicao)")
else:
    print(f"[DEBUG]   Aula corretamente rejeitada")
    print(f"[DEBUG]   Exame CRP mantem sua reserva")

# CENARIO 4: Prioridade explícita
print("\n" + "="*70)
print("CENARIO 4: PRIORIDADE EXPLICITA ")
print("="*70)

booking_6 = booking_agent.process_booking_request(
    activity=lecture_ia_1,
    person=prof_ricardo,
    start=10,
    end=12,
    day="Tuesday"
)

print("\n[DEBUG] Booking 6 criada (aula normal):")
if booking_6:
    print(f"[DEBUG]   {booking_6.name} - {booking_6.allocated_room.name}")
    print(f"[DEBUG]   Status: {booking_6.booking_status}")

booking_7 = booking_agent.process_booking_request(
    activity=lecture_bd_1,
    person=prof_ana,
    start=10,
    end=12,
    day="Tuesday"
)

print("\n[DEBUG] Estado apos tentativa com prioridade:")
if booking_6:
    print(f"[DEBUG]   Booking 6 (sem prioridade): {booking_6.booking_status}")
if booking_7:
    print(f"[DEBUG]   Booking 7 (com prioridade): {booking_7.booking_status}")
    print(f"[DEBUG]   Sala: {booking_7.allocated_room.name}")

# SYNC 4: Após prioridades
sync_and_report(onto, "- Após CENARIO 4 (prioridade explicita)")

# CENARIO 5: Validação de permissões
print("\n" + "="*70)
print("CENARIO 5: VALIDACAO DE PERMISSOES")
print("="*70)

booking_8 = booking_agent.process_booking_request(
    activity=lecture_crp_1,
    person=student_alice,
    start=16,
    end=18,
    day="Wednesday"
)

# CENARIO 6: Detecção de conflitos
print("\n" + "="*70)
print("CENARIO 6: AGENTE 2 - DETECAO DE CONFLITOS")
print("="*70)

conflicts = conflict_agent.detect_all_conflicts()

# CENARIO 7: Sala indisponível
print("\n" + "="*70)
print("CENARIO 7: AGENTE 2 - SALA INDISPONIVEL")
print("="*70)

# Verificar bookings na sala antes
print("\n[DEBUG] Bookings na room_medium_1 ANTES da indisponibilidade:")
bookings_room = [b for b in onto.RoomBooking.instances()
                if hasattr(b, 'allocated_room') and b.allocated_room == room_medium_1
                and hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
for b in bookings_room:
    print(f"[DEBUG]   - {b.name}: {b.day_of_week} {b.start_time}:00-{b.end_time}:00")
    if hasattr(b, 'has_activity'):
        print(f"[DEBUG]     Atividade: {b.has_activity.name}")

stats_unavailable = conflict_agent.handle_room_unavailability(
    room=room_medium_1,
    start=0,
    end=24,
    day="Monday",
    reason="Manutencao de emergencia - sistema eletrico"
)

print("\n[DEBUG] Verificando realocacoes:")
for b in bookings_room:
    if hasattr(b, 'booking_status'):
        if b.booking_status == "confirmed":
            new_room = b.allocated_room.name if hasattr(b, 'allocated_room') else '?'
            print(f"[DEBUG]   {b.name}: REALOCADA para {new_room}")
        elif b.booking_status == "cancelled":
            print(f"[DEBUG]   {b.name}: CANCELADA (sem alternativa)")

# SYNC 5: Após realocações
sync_and_report(onto, "- Após CENARIO 7 (realocações)")

# CENARIO 8: Cancelamento
print("\n" + "="*70)
print("CENARIO 8: AGENTE 2 - CANCELAMENTO POR PROFESSOR")
print("="*70)

booking_to_cancel = None
for b in onto.RoomBooking.instances():
    if hasattr(b, 'booked_by') and b.booked_by == prof_ricardo:
        if hasattr(b, 'booking_status') and b.booking_status == "confirmed":
            booking_to_cancel = b
            break

if booking_to_cancel:
    print(f"\n[DEBUG] Booking selecionada para cancelamento: {booking_to_cancel.name}")
    print(f"[DEBUG]   Dono: {booking_to_cancel.booked_by.name}")
    print(f"[DEBUG]   Status atual: {booking_to_cancel.booking_status}")
    
    success = conflict_agent.handle_booking_cancellation(
        booking=booking_to_cancel,
        requester=prof_ricardo
    )
    
    if success:
        print(f"[DEBUG]   Novo status: {booking_to_cancel.booking_status}")

# Teste não autorizado
print("\n[DEBUG] Tentando cancelamento NAO autorizado:")
success_unauthorized = conflict_agent.handle_booking_cancellation(
    booking=booking_to_cancel,
    requester=prof_pedro
)

# CENARIO 9: Validação de consistência
print("\n" + "="*70)
print("CENARIO 9: AGENTE 2 - VALIDACAO DE CONSISTENCIA")
print("="*70)

issues = conflict_agent.validate_system_consistency()

# SYNC FINAL: Estado final do sistema
sync_and_report(onto, "- Estado FINAL do sistema")

# RESUMO FINAL
print("\n" + "="*70)
print("RESUMO FINAL DO SISTEMA")
print("="*70)

all_bookings = list(onto.RoomBooking.instances())
confirmed = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
cancelled = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "cancelled"]

print(f"\nEstatisticas Globais:")
print(f"  Total de salas: {len(list(onto.Room.instances()))}")
print(f"  Total de bookings: {len(all_bookings)}")
print(f"    - Confirmadas: {len(confirmed)}")
print(f"    - Canceladas: {len(cancelled)}")

print(f"\n[DEBUG] Bookings confirmadas finais:")
for b in confirmed:
    activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
    room = b.allocated_room.name if hasattr(b, 'allocated_room') else '?'
    time = f"{b.start_time}:00-{b.end_time}:00" if hasattr(b, 'start_time') else '?'
    day = b.day_of_week if hasattr(b, 'day_of_week') else '?'
    print(f"[DEBUG]   - {activity}: {room}, {day} {time}")

print(f"\n[DEBUG] Bookings canceladas:")
for b in cancelled:
    activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
    print(f"[DEBUG]   - {activity} ({b.name})")

print(f"[SAVE] Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

print("\n" + "="*70)
print("TESTES CONCLUIDOS")
print("="*70)