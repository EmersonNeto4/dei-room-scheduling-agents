# test_system.py
from datetime import datetime
from owlready2 import sync_reasoner, destroy_entity
from dei_ontology import onto
from agents import BookingAgent, ConflictResolutionAgent

def sync_and_report(ontology, context=""):
    """
    Sincroniza o reasoner e reporta classes inferidas
    """
    print(f"\n[DEBUG] {'='*60}")
    print(f"[DEBUG] SINCRONIZANDO REASONER {context}")
    print(f"[DEBUG] {'='*60}")
    
    # Sincronizar com os mesmos parametros do exemplo do professor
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


# ============================================================================
# INICIO DO TESTE
# ============================================================================

print("\n" + "="*70)
print("SISTEMA DE GESTAO DE SALAS - DEI")
print("Teste Completo dos Agentes")
print(f"Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70)

print("\n[SETUP] Limpando dados anteriores da ontologia...")

# Limpar instancias anteriores
for booking in list(onto.RoomBooking.instances()):
    destroy_entity(booking)

for activity in list(onto.Activity.instances()):
    destroy_entity(activity)

for course in list(onto.Course.instances()):
    destroy_entity(course)

for person in list(onto.Person.instances()):
    destroy_entity(person)

for equipment in list(onto.Equipment.instances()):
    destroy_entity(equipment)

for room in list(onto.Room.instances()):
    destroy_entity(room)

print("[SETUP] Limpeza concluida!")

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
    
    # Salas medias (25-35 pessoas)
    room_medium_1 = onto.Room("room_medium_1")
    room_medium_1.has_capacity = 30
    room_medium_1.has_equipment = [projector_1, whiteboard_1]
    
    room_medium_2 = onto.Room("room_medium_2")
    room_medium_2.has_capacity = 35
    room_medium_2.has_equipment = [projector_2, whiteboard_2]
    
    room_lab_1 = onto.Room("room_lab_1")
    room_lab_1.has_capacity = 25
    room_lab_1.has_equipment = [projector_2, pc_2, whiteboard_2]
    
    # Sala grande (60 pessoas) - APENAS UMA para forcar conflitos
    room_large_1 = onto.Room("room_large_1")
    room_large_1.has_capacity = 60
    room_large_1.has_equipment = [projector_1, pc_1, whiteboard_1]
    
    # ========================================
    # PROFESSORES
    # ========================================
    print("  - Criando professores...")
    prof_pedro = onto.Teacher("prof_pedro")
    prof_ricardo = onto.Teacher("prof_ricardo")
    prof_ana = onto.Teacher("prof_ana")
    prof_joao = onto.Teacher("prof_joao")
    
    # ========================================
    # ESTUDANTES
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
    lecture_crp_1.expected_attendees = 55  # PRECISA SALA GRANDE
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
    exam_crp_final.expected_attendees = 55  # PRECISA SALA GRANDE
    exam_crp_final.for_course = course_crp
    exam_crp_final.requires_equipment = []
    
    exam_ia_final = onto.Exam("exam_ia_final")
    exam_ia_final.expected_attendees = 30
    exam_ia_final.for_course = course_ia
    exam_ia_final.requires_equipment = []

print("[SETUP] Dados criados com sucesso!")
print(f"  Total de salas: {len(list(onto.Room.instances()))}")
print(f"  Total de professores: {len(list(onto.Teacher.instances()))}")
print(f"  Total de estudantes: {len(list(onto.Student.instances()))}")
print(f"  Total de cursos: {len(list(onto.Course.instances()))}")
print(f"  Total de atividades: {len(list(onto.Activity.instances()))}")

# SYNC 1: Apos criar todos os dados
sync_and_report(onto, "- Apos criacao de dados")

# ============================================================================
# INICIALIZAR AGENTES
# ============================================================================

print("\n" + "="*70)
print("[INIT] Inicializando agentes...")
print("="*70)

booking_agent = BookingAgent(onto)
conflict_agent = ConflictResolutionAgent(onto)

print("\nAgentes prontos para operacao!")

# ============================================================================
# CENARIO 1: BOOKINGS NORMAIS (sem conflitos)
# ============================================================================

print("\n" + "="*70)
print("CENARIO 1: BOOKINGS NORMAIS (sem conflitos)")
print("="*70)
print("Objetivo: Testar alocacao basica quando ha salas disponiveis")
print("Resultado esperado: Todas as reservas aprovadas")

# Booking 1: Aula IA na segunda as 10h (sala media)
print("\n--- Pedido 1: Aula IA (Segunda 10-12) ---")
booking_1 = booking_agent.process_booking_request(
    activity=lecture_ia_1,
    person=prof_ricardo,
    start=10,
    end=12,
    day="Monday"
)

# Booking 2: Aula BD na segunda as 14h (sala media, horario diferente)
print("\n--- Pedido 2: Aula BD (Segunda 14-16) ---")
booking_2 = booking_agent.process_booking_request(
    activity=lecture_bd_1,
    person=prof_ana,
    start=14,
    end=16,
    day="Monday"
)

# Booking 3: Aula SO na terca (dia diferente)
print("\n--- Pedido 3: Aula SO (Terca 10-12) ---")
booking_3 = booking_agent.process_booking_request(
    activity=lecture_so_1,
    person=prof_joao,
    start=10,
    end=12,
    day="Tuesday"
)

print("\n[RESULTADO CENARIO 1]")
successful = sum([1 for b in [booking_1, booking_2, booking_3] if b is not None])
print(f"  Bookings criadas com sucesso: {successful}/3")
if booking_1:
    print(f"  - {booking_1.name}: {booking_1.allocated_room.name} [{booking_1.booking_status}]")
if booking_2:
    print(f"  - {booking_2.name}: {booking_2.allocated_room.name} [{booking_2.booking_status}]")
if booking_3:
    print(f"  - {booking_3.name}: {booking_3.allocated_room.name} [{booking_3.booking_status}]")

# SYNC 2: Apos cenario 1
sync_and_report(onto, "- Apos CENARIO 1 (bookings normais)")

# ============================================================================
# CENARIO 2: SUBSTITUICAO POR TIPO (Exam > Lecture)
# ============================================================================

print("\n" + "="*70)
print("CENARIO 2: SUBSTITUICAO POR TIPO (Exam > Lecture)")
print("="*70)
print("Contexto: Aula CRP grande (55 alunos) ocupa a unica sala grande")
print("Objetivo: Exame CRP (55 alunos) deve substituir a aula")
print("Resultado esperado: Aula cancelada, Exame aprovado")

# PASSO 1: Alocar aula grande que vai ocupar a sala grande
print("\n--- Pedido 4: Aula CRP grande (Segunda 14-16) ---")
print("[DEBUG] Esta aula precisa da sala grande (55 alunos)")
booking_4 = booking_agent.process_booking_request(
    activity=lecture_crp_1,
    person=prof_pedro,
    start=14,
    end=16,
    day="Monday"
)

print("\n[DEBUG] Estado ANTES do exame:")
if booking_4:
    print(f"[DEBUG]   Aula CRP: {booking_4.name}")
    print(f"[DEBUG]   Status: {booking_4.booking_status}")
    print(f"[DEBUG]   Sala: {booking_4.allocated_room.name}")
    print(f"[DEBUG]   Horario: {booking_4.day_of_week} {booking_4.start_time}:00-{booking_4.end_time}:00")

# PASSO 2: Tentar alocar exame no mesmo horario (DEVE substituir)
print("\n--- Pedido 5: Exame CRP (Segunda 14-17, CONFLITO com Aula) ---")
print("[DEBUG] Exame precisa sala grande no mesmo horario")
print("[DEBUG] Como Exam > Lecture, deve substituir a aula")
booking_5 = booking_agent.process_booking_request(
    activity=exam_crp_final,
    person=prof_pedro,
    start=14,
    end=17,  # Sobreposicao: 14-17 vs 14-16
    day="Monday"
)

print("\n[DEBUG] Estado APOS tentativa de substituicao:")
if booking_4:
    print(f"[DEBUG]   Aula CRP:")
    print(f"[DEBUG]     Status: {booking_4.booking_status}")
    if booking_4.booking_status == "cancelled":
        print(f"[DEBUG]     >>> AULA FOI CANCELADA (substituida por exame)")

if booking_5:
    print(f"[DEBUG]   Exame CRP:")
    print(f"[DEBUG]     Status: {booking_5.booking_status}")
    print(f"[DEBUG]     Sala: {booking_5.allocated_room.name}")
    print(f"[DEBUG]     >>> EXAME FOI APROVADO E SUBSTITUIU AULA")

print("\n[RESULTADO CENARIO 2]")
if booking_5 and booking_4 and booking_4.booking_status == "cancelled":
    print("  SUCESSO: Hierarquia Exam > Lecture funciona corretamente!")
    print("  - Exame substituiu aula na mesma sala/horario")
elif not booking_5:
    print("  ERRO: Exame nao foi aprovado (esperava aprovacao)")
elif booking_4 and booking_4.booking_status == "confirmed":
    print("  ERRO: Aula nao foi cancelada (esperava cancelamento)")

# SYNC 3: Apos substituicao
sync_and_report(onto, "- Apos CENARIO 2 (substituicao Exam > Lecture)")

# ============================================================================
# CENARIO 3: REJEICAO POR FALTA DE PRIORIDADE
# ============================================================================

print("\n" + "="*70)
print("CENARIO 3: REJEICAO POR FALTA DE PRIORIDADE")
print("="*70)
print("Contexto: Exame CRP ocupa sala grande")
print("Objetivo: Aula normal NAO deve substituir exame")
print("Resultado esperado: Aula rejeitada")

print("\n--- Pedido 6: Aula SO no horario do Exame (deve ser rejeitada) ---")
print("[DEBUG] Tentando alocar aula no horario do exame")
print("[DEBUG] Como Lecture < Exam, deve ser rejeitada")

# Modificar lecture_so_1 para precisar de sala grande
lecture_so_1.expected_attendees = 55  # Forcar a usar sala grande

booking_6 = booking_agent.process_booking_request(
    activity=lecture_so_1,
    person=prof_joao,
    start=15,
    end=17,  # Sobreposicao com exame
    day="Monday"
)

print("\n[RESULTADO CENARIO 3]")
if booking_6:
    print("  ERRO: Aula foi aprovada (esperava rejeicao)")
    print("  Sistema nao respeitou hierarquia Exam > Lecture")
else:
    print("  SUCESSO: Aula corretamente rejeitada!")
    print("  - Exame mantem prioridade sobre aula")
    print("  - Hierarquia funcionando corretamente")

# ============================================================================
# CENARIO 4: REGRA FIFO (First In First Out)
# ============================================================================

print("\n" + "="*70)
print("CENARIO 4: REGRA FIFO (Mesmo tipo, mesmo solicitante)")
print("="*70)
print("Contexto: Duas aulas do mesmo tipo, mesmos recursos")
print("Objetivo: Primeira aula deve ter prioridade (FIFO)")
print("Resultado esperado: Segunda aula rejeitada")

print("\n--- Pedido 7: Aula IA (Quarta 10-12) ---")
booking_7 = booking_agent.process_booking_request(
    activity=lecture_ia_1,
    person=prof_ricardo,
    start=10,
    end=12,
    day="Wednesday"
)

print("\n[DEBUG] Primeira aula alocada:")
if booking_7:
    print(f"[DEBUG]   {booking_7.name}")
    print(f"[DEBUG]   Sala: {booking_7.allocated_room.name}")

print("\n--- Pedido 8: Aula BD (Quarta 10-12, MESMO horario) ---")
print("[DEBUG] Tentando alocar segunda aula no mesmo horario")
print("[DEBUG] Ambas sao Lecture, ambos Teacher - FIFO decide")

booking_8 = booking_agent.process_booking_request(
    activity=lecture_bd_1,
    person=prof_ana,
    start=10,
    end=12,
    day="Wednesday"
)

print("\n[RESULTADO CENARIO 4]")
if booking_7 and booking_7.booking_status == "confirmed":
    print("  Primeira aula mantida: SUCESSO")
if not booking_8:
    print("  Segunda aula rejeitada: SUCESSO")
    print("  - Regra FIFO funcionando corretamente")
    print("  - Primeira reserva tem prioridade")
elif booking_8:
    # Pode ter sido alocada em sala diferente
    if booking_8.allocated_room != booking_7.allocated_room:
        print("  Segunda aula alocada em sala diferente: ACEITAVEL")
        print(f"  - Aula 1: {booking_7.allocated_room.name}")
        print(f"  - Aula 2: {booking_8.allocated_room.name}")
    else:
        print("  ERRO: Segunda aula substituiu primeira (nao deveria)")

# SYNC 4: Apos FIFO
sync_and_report(onto, "- Apos CENARIO 4 (regra FIFO)")

# ============================================================================
# CENARIO 5: VALIDACAO DE PERMISSOES - ESTUDANTE NAO PODE RESERVAR
# ============================================================================

print("\n" + "="*70)
print("CENARIO 5: VALIDACAO DE PERMISSOES - ESTUDANTE")
print("="*70)
print("Objetivo: Estudante NAO pode fazer booking")
print("Resultado esperado: Pedido rejeitado")

print("\n--- Pedido 9: Estudante Alice tenta reservar sala ---")
booking_9 = booking_agent.process_booking_request(
    activity=lecture_crp_1,
    person=student_alice,  # ESTUDANTE
    start=16,
    end=18,
    day="Wednesday"
)

print("\n[RESULTADO CENARIO 5]")
if booking_9:
    print("  ERRO: Estudante conseguiu reservar (esperava rejeicao)")
else:
    print("  SUCESSO: Pedido corretamente rejeitado!")
    print("  - Apenas professores podem fazer bookings")
    print("  - Validacao de permissoes funcionando")

# ============================================================================
# CENARIO 6: AGENTE 2 - DETECAO DE CONFLITOS
# ============================================================================

print("\n" + "="*70)
print("CENARIO 6: AGENTE 2 - DETECAO DE CONFLITOS")
print("="*70)
print("Objetivo: Verificar se o sistema esta consistente")
print("Resultado esperado: Nenhum conflito (Agente 1 preveniu)")

conflicts = conflict_agent.detect_all_conflicts()

print("\n[RESULTADO CENARIO 6]")
if len(conflicts) == 0:
    print("  SUCESSO: Sistema consistente!")
    print("  - Nenhum conflito detectado")
    print("  - Agente 1 trabalhou corretamente")
else:
    print(f"  ATENCAO: {len(conflicts)} conflitos detectados")
    print("  Isto pode indicar problema no Agente 1")
    for b1, b2 in conflicts:
        print(f"    - {b1.name} vs {b2.name}")

# ============================================================================
# CENARIO 7: AGENTE 2 - SALA INDISPONIVEL (Emergencia)
# ============================================================================

print("\n" + "="*70)
print("CENARIO 7: AGENTE 2 - SALA INDISPONIVEL (Emergencia)")
print("="*70)
print("Contexto: Sala precisa manutencao urgente")
print("Objetivo: Realocar bookings afetadas")
print("Resultado esperado: Bookings realocadas ou canceladas")

# Verificar bookings na sala antes
print("\n[DEBUG] Bookings na room_medium_1 ANTES da indisponibilidade:")
bookings_room_before = [b for b in onto.RoomBooking.instances()
                if hasattr(b, 'allocated_room') and b.allocated_room == room_medium_1
                and hasattr(b, 'booking_status') and b.booking_status == "confirmed"]

if bookings_room_before:
    for b in bookings_room_before:
        activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
        time_info = f"{b.day_of_week} {b.start_time}:00-{b.end_time}:00" if hasattr(b, 'start_time') else '?'
        print(f"[DEBUG]   - {b.name}")
        print(f"[DEBUG]     Atividade: {activity}")
        print(f"[DEBUG]     Horario: {time_info}")
else:
    print(f"[DEBUG]   Nenhuma booking nesta sala")

print("\n--- Marcando room_medium_1 como indisponivel ---")
stats_unavailable = conflict_agent.handle_room_unavailability(
    room=room_medium_1,
    start=0,
    end=24,  # Dia inteiro
    day="Monday",
    reason="Manutencao de emergencia - sistema eletrico"
)

print("\n[DEBUG] Verificando realocacoes:")
for b in bookings_room_before:
    if hasattr(b, 'booking_status'):
        if b.booking_status == "confirmed":
            new_room = b.allocated_room.name if hasattr(b, 'allocated_room') else '?'
            print(f"[DEBUG]   {b.name}: REALOCADA para {new_room}")
        elif b.booking_status == "cancelled":
            print(f"[DEBUG]   {b.name}: CANCELADA (sem alternativa)")

print("\n[RESULTADO CENARIO 7]")
print(f"  Bookings afetadas: {stats_unavailable['affected']}")
print(f"  Realocadas com sucesso: {stats_unavailable['reallocated']}")
print(f"  Canceladas (sem alternativa): {stats_unavailable['failed']}")

# SYNC 5: Apos realocacoes
sync_and_report(onto, "- Apos CENARIO 7 (realocacoes)")

# ============================================================================
# CENARIO 8: AGENTE 2 - CANCELAMENTO POR PROFESSOR
# ============================================================================

print("\n" + "="*70)
print("CENARIO 8: AGENTE 2 - CANCELAMENTO POR PROFESSOR")
print("="*70)
print("Objetivo: Testar permissoes de cancelamento")

# Encontrar uma booking do prof_ricardo
booking_to_cancel = None
for b in onto.RoomBooking.instances():
    if hasattr(b, 'booked_by') and b.booked_by == prof_ricardo:
        if hasattr(b, 'booking_status') and b.booking_status == "confirmed":
            booking_to_cancel = b
            break

if booking_to_cancel:
    print(f"\n--- Caso A: Professor Ricardo cancela sua propria booking ---")
    print(f"[DEBUG] Booking: {booking_to_cancel.name}")
    print(f"[DEBUG] Dono: {booking_to_cancel.booked_by.name}")
    print(f"[DEBUG] Status atual: {booking_to_cancel.booking_status}")
    
    # Cancelamento legitimo (dono da booking)
    success = conflict_agent.handle_booking_cancellation(
        booking=booking_to_cancel,
        requester=prof_ricardo
    )
    
    print(f"\n[RESULTADO Caso A]")
    if success:
        print(f"  SUCESSO: Cancelamento aprovado")
        print(f"  - Professor pode cancelar sua propria booking")
        print(f"  - Novo status: {booking_to_cancel.booking_status}")
    else:
        print(f"  ERRO: Cancelamento negado (nao deveria)")
    
    # Teste nao autorizado
    # Restaurar status para testar
    booking_to_cancel.booking_status = "confirmed"
    
    print(f"\n--- Caso B: Professor Pedro tenta cancelar booking do Ricardo ---")
    success_unauthorized = conflict_agent.handle_booking_cancellation(
        booking=booking_to_cancel,
        requester=prof_pedro  # NAO e o dono
    )
    
    print(f"\n[RESULTADO Caso B]")
    if success_unauthorized:
        print(f"  ERRO: Cancelamento permitido (nao deveria)")
    else:
        print(f"  SUCESSO: Cancelamento corretamente negado")
        print(f"  - Professor so pode cancelar suas proprias bookings")
    
    # Teste com estudante tentando cancelar
    print(f"\n--- Caso C: Estudante Bob tenta cancelar booking do Ricardo ---")
    success_student = conflict_agent.handle_booking_cancellation(
        booking=booking_to_cancel,
        requester=student_bob  # ESTUDANTE
    )
    
    print(f"\n[RESULTADO Caso C]")
    if success_student:
        print(f"  ERRO: Estudante conseguiu cancelar (nao deveria)")
    else:
        print(f"  SUCESSO: Cancelamento corretamente negado")
        print(f"  - Estudantes nao podem cancelar bookings")
else:
    print("\n[AVISO] Nenhuma booking do prof_ricardo encontrada para testar")

# ============================================================================
# CENARIO 9: AGENTE 2 - VALIDACAO DE CONSISTENCIA
# ============================================================================

print("\n" + "="*70)
print("CENARIO 9: AGENTE 2 - VALIDACAO DE CONSISTENCIA")
print("="*70)
print("Objetivo: Auditoria completa do sistema")

issues = conflict_agent.validate_system_consistency()

print("\n[RESULTADO CENARIO 9]")
if all(len(v) == 0 for v in issues.values()):
    print("  SUCESSO: Sistema totalmente validado!")
    print("  - Sem conflitos temporais")
    print("  - Todos os bookings tem dados completos")
else:
    print("  Problemas encontrados:")
    if issues['conflicts']:
        print(f"    - {len(issues['conflicts'])} conflitos temporais")
    if issues['missing_room']:
        print(f"    - {len(issues['missing_room'])} bookings sem sala")
    if issues['missing_activity']:
        print(f"    - {len(issues['missing_activity'])} bookings sem atividade")
    if issues['missing_properties']:
        print(f"    - {len(issues['missing_properties'])} bookings com dados incompletos")

# SYNC FINAL: Estado final do sistema
sync_and_report(onto, "- Estado FINAL do sistema")

# ============================================================================
# CENARIO 10: AGENTE 2 - RESOLUCAO DE CONFLITOS DETECTADOS
# ============================================================================

print("\n" + "="*70)
print("CENARIO 10: AGENTE 2 - RESOLUCAO DE CONFLITOS DETECTADOS")
print("="*70)
print("Objetivo: Testar resolucao automatica de conflitos")
print("Resultado esperado: Conflito resolvido pela hierarquia de prioridades")

# Criar conflito artificialmente (simular bug ou edicao manual)
print("\n[DEBUG] Criando conflito artificial para testar resolucao...")

with onto:
    # Criar duas bookings conflitantes manualmente (bypass Agente 1)
    conflict_lecture_1 = onto.Lecture("conflict_lecture_test")
    conflict_lecture_1.expected_attendees = 20
    conflict_lecture_1.for_course = course_bd
    
    conflict_exam_1 = onto.Exam("conflict_exam_test")
    conflict_exam_1.expected_attendees = 25
    conflict_exam_1.for_course = course_ia
    
    # Booking 1: Aula (menor prioridade)
    manual_booking_1 = onto.RoomBooking("manual_conflict_booking_1")
    manual_booking_1.has_activity = conflict_lecture_1
    manual_booking_1.booked_by = prof_ana
    manual_booking_1.allocated_room = room_small_1
    manual_booking_1.start_time = 14
    manual_booking_1.end_time = 16
    manual_booking_1.day_of_week = "Friday"
    manual_booking_1.is_priority = False
    manual_booking_1.booking_status = "confirmed"
    manual_booking_1.duration = 2
    
    # Booking 2: Exame (maior prioridade) - CONFLITO INTENCIONAL
    manual_booking_2 = onto.RoomBooking("manual_conflict_booking_2")
    manual_booking_2.has_activity = conflict_exam_1
    manual_booking_2.booked_by = prof_ricardo
    manual_booking_2.allocated_room = room_small_1  # MESMA SALA
    manual_booking_2.start_time = 15  # SOBREPOSICAO 15-17 vs 14-16
    manual_booking_2.end_time = 17
    manual_booking_2.day_of_week = "Friday"  # MESMO DIA
    manual_booking_2.is_priority = False
    manual_booking_2.booking_status = "confirmed"
    manual_booking_2.duration = 2

print("[DEBUG] Conflito criado artificialmente:")
print(f"[DEBUG]   Booking 1 (Aula): {manual_booking_1.name}")
print(f"[DEBUG]     Friday 14:00-16:00, Sala: {room_small_1.name}")
print(f"[DEBUG]   Booking 2 (Exame): {manual_booking_2.name}")
print(f"[DEBUG]     Friday 15:00-17:00, Sala: {room_small_1.name}")
print(f"[DEBUG]   >>> Sobreposicao intencional!")

# Detectar conflito
print("\n--- Detectando conflito ---")
conflicts_detected = conflict_agent.detect_all_conflicts()

if conflicts_detected:
    print(f"[DEBUG] Conflito detectado com sucesso!")
    
    # Resolver o primeiro conflito
    b1, b2 = conflicts_detected[0]
    print(f"\n--- Resolvendo conflito entre {b1.name} e {b2.name} ---")
    
    winner = conflict_agent.resolve_detected_conflict(b1, b2)
    
    print(f"\n[RESULTADO CENARIO 10]")
    print(f"  Conflito resolvido!")
    print(f"  - Booking mantida: {winner.name}")
    print(f"  - Tipo: {'EXAME' if isinstance(winner.has_activity, onto.Exam) else 'AULA'}")
    
    # Verificar se foi o exame que ganhou
    if isinstance(winner.has_activity, onto.Exam):
        print(f"  SUCESSO: Exame manteve prioridade sobre aula")
    else:
        print(f"  ERRO: Aula manteve prioridade (esperava exame)")
else:
    print("[ERRO] Conflito nao foi detectado!")

# ============================================================================
# RESUMO FINAL
# ============================================================================

print("\n" + "="*70)
print("RESUMO FINAL DO SISTEMA")
print("="*70)

all_bookings = list(onto.RoomBooking.instances())
confirmed = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
cancelled = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "cancelled"]

print(f"\nEstatisticas Globais:")
print(f"  Total de salas: {len(list(onto.Room.instances()))}")
print(f"  Total de professores: {len(list(onto.Teacher.instances()))}")
print(f"  Total de atividades: {len(list(onto.Activity.instances()))}")
print(f"    - Aulas: {len(list(onto.Lecture.instances()))}")
print(f"    - Exames: {len(list(onto.Exam.instances()))}")

print(f"\n  Total de bookings: {len(all_bookings)}")
print(f"    - Confirmadas: {len(confirmed)}")
print(f"    - Canceladas: {len(cancelled)}")

# Estatisticas dos agentes
print("\nEstatisticas por Agente:")
print("  Agente 1 (BookingAgent):")
stats_agent1 = booking_agent.get_booking_statistics()
for key, value in stats_agent1.items():
    print(f"    - {key}: {value}")

print("\n  Agente 2 (ConflictResolutionAgent):")
stats_agent2 = conflict_agent.get_conflict_statistics()
for key, value in stats_agent2.items():
    print(f"    - {key}: {value}")

print(f"\n[DEBUG] Bookings confirmadas finais:")
for i, b in enumerate(confirmed[:10], 1):  # Mostrar ate 10
    activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
    activity_type = 'EXAME' if isinstance(b.has_activity, onto.Exam) else 'AULA'
    room = b.allocated_room.name if hasattr(b, 'allocated_room') else '?'
    time_info = f"{b.day_of_week} {b.start_time}:00-{b.end_time}:00" if hasattr(b, 'start_time') else '?'
    print(f"[DEBUG]   {i}. {b.name}")
    print(f"[DEBUG]      Tipo: {activity_type} | Atividade: {activity}")
    print(f"[DEBUG]      Sala: {room} | Horario: {time_info}")

print("\n" + "="*70)
print("TESTE COMPLETO FINALIZADO")
print(f"Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70 + "\n")