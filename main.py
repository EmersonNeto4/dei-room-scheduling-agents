# main.py
from datetime import datetime
from owlready2 import sync_reasoner, destroy_entity
from dei_ontology import onto
from agents import BookingAgent, ConflictResolutionAgent
import sys


def clear_ontology():
    """Limpa todas as instancias da ontologia para comecar fresh"""
    print("\n[SETUP] Limpando dados anteriores da ontologia...")
    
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


def setup_environment():
    """Cria o ambiente inicial: salas, professores, cursos e atividades"""
    print("\n[SETUP] Criando ambiente inicial...")
    
    with onto:
        # Equipamento
        projector = onto.Projector("projector_main")
        pc = onto.PC("pc_main")
        whiteboard = onto.Whiteboard("whiteboard_main")
        
        # Salas
        room_small = onto.Room("room_small")
        room_small.has_capacity = 20
        room_small.has_equipment = [whiteboard]
        
        room_medium = onto.Room("room_medium")
        room_medium.has_capacity = 40
        room_medium.has_equipment = [projector, whiteboard]
        
        room_large = onto.Room("room_large")
        room_large.has_capacity = 80
        room_large.has_equipment = [projector, pc, whiteboard]
        
        # Professores
        prof_pedro = onto.Teacher("Pedro")
        prof_ricardo = onto.Teacher("Ricardo")
        prof_ana = onto.Teacher("Ana")
        prof_dinis = onto.Teacher("Dinis")
        prof_vasco = onto.Teacher("Vasco")
        # Cadeiras
        course_crp = onto.Course("CRP")
        course_crp.taught_by = [prof_pedro, prof_ricardo]
        
        course_ia = onto.Course("IA")
        course_ia.taught_by = [prof_ricardo]
        
        course_bd = onto.Course("BD")
        course_bd.taught_by = [prof_ana, prof_dinis]
        
        course_srsa = onto.Course("SRSA")
        course_srsa.taught_by = [prof_dinis, prof_vasco]

    sync_reasoner(onto, infer_property_values=True, debug=False)
    print("[SETUP] Ambiente criado com sucesso!")


def print_statistics():
    """Imprime estatisticas do sistema"""
    all_bookings = list(onto.RoomBooking.instances())
    confirmed = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
    cancelled = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "cancelled"]
    
    print("\n" + "="*70)
    print("ESTATISTICAS DO SISTEMA")
    print("="*70)
    print(f"  Salas: {len(list(onto.Room.instances()))}")
    print(f"  Professores: {len(list(onto.Teacher.instances()))}")
    print(f"  Cursos: {len(list(onto.Course.instances()))}")
    print(f"\n  Bookings:")
    print(f"    - Total: {len(all_bookings)}")
    print(f"    - Confirmadas: {len(confirmed)}")
    print(f"    - Canceladas: {len(cancelled)}")
    print("="*70)


def display_menu():
    """Mostra o menu de opcoes"""
    print("\n" + "="*70)
    print("SISTEMA DE GESTAO DE SALAS - DEI")
    print("="*70)
    print("1. Criar nova reserva")
    print("2. Cancelar reserva")
    print("3. Listar reservas confirmadas")
    print("4. Marcar sala como indisponivel")
    print("5. Validar consistencia do sistema")
    print("6. Ver estatisticas")
    print("7. Sair")
    print("="*70)


def list_bookings():
    """Lista todas as reservas confirmadas"""
    confirmed = [b for b in onto.RoomBooking.instances() 
                if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
    
    if not confirmed:
        print("\nNenhuma reserva confirmada no sistema")
        return
    
    print("\n" + "="*70)
    print("RESERVAS CONFIRMADAS")
    print("="*70)
    
    for i, b in enumerate(confirmed, 1):
        activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
        activity_type = 'EXAME' if isinstance(b.has_activity, onto.Exam) else 'AULA'
        room = b.allocated_room.name if hasattr(b, 'allocated_room') else '?'
        person = b.booked_by.name if hasattr(b, 'booked_by') else '?'
        time_info = f"{b.day_of_week} {b.start_time}:00-{b.end_time}:00" if hasattr(b, 'start_time') else '?'
        
        print(f"\n{i}. {b.name}")
        print(f"   Tipo: {activity_type} | Atividade: {activity}")
        print(f"   Sala: {room} | Professor: {person}")
        print(f"   Horario: {time_info}")


def create_booking_interactive(booking_agent):
    """Interface interativa para criar reserva"""
    print("\n" + "="*70)
    print("NOVA RESERVA")
    print("="*70)
    
    # PASSO 1: Identificacao do professor
    teachers = list(onto.Teacher.instances())
    print("\nProfessores disponiveis:")
    for i, prof in enumerate(teachers, 1):
        print(f"{i}. {prof.name}")
    
    try:
        prof_choice = int(input("\nIdentifique-se (numero): ")) - 1
        professor = teachers[prof_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    print(f"\nBem-vindo, Professor {professor.name}!")
    
    # PASSO 2: Encontrar cursos do professor
    prof_courses = [c for c in onto.Course.instances() 
                   if hasattr(c, 'taught_by') and professor in c.taught_by]
    
    if not prof_courses:
        print(f"\nErro: Professor {professor.name} não tem cadeiras atribuidos")
        return
    
    print(f"\nAs suas cadeiras:")
    for i, course in enumerate(prof_courses, 1):
        print(f"{i}. {course.name}")
    
    try:
        course_choice = int(input("\nEscolha o curso (numero): ")) - 1
        course = prof_courses[course_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    # PASSO 3: Escolher tipo de atividade (Aula ou Exame)
    print("\nTipo de atividade:")
    print("1. Aula")
    print("2. Exame")
    
    try:
        activity_type = int(input("\nEscolha o tipo (numero): "))
    except ValueError:
        print("Escolha invalida")
        return
    
    # PASSO 4: Criar atividade dinamicamente
    activity_name = input("\nNome da atividade: ")
    
    with onto:
        if activity_type == 1:
            activity = onto.Lecture(f"lecture_{activity_name.replace(' ', '_')}")
        elif activity_type == 2:
            activity = onto.Exam(f"exam_{activity_name.replace(' ', '_')}")
        else:
            print("Tipo invalido")
            return
        
        activity.for_course = course
    
    # PASSO 5: Requisitos da atividade
    print("\n--- REQUISITOS DA ATIVIDADE ---")
    
    try:
        capacity = int(input("Numero de participantes esperados: "))
        activity.expected_attendees = capacity
    except ValueError:
        print("Numero invalido")
        return
    
    # Equipamento disponivel
    all_equipment = list(onto.Equipment.instances())
    if all_equipment:
        print("\nEquipamento disponivel:")
        for i, eq in enumerate(all_equipment, 1):
            eq_type = type(eq).__name__
            print(f"{i}. {eq.name} ({eq_type})")
        
        equipment_input = input("\nEquipamento necessario (numeros separados por virgula, ou Enter para nenhum): ")
        
        if equipment_input.strip():
            try:
                equipment_indices = [int(x.strip()) - 1 for x in equipment_input.split(',')]
                required_equipment = [all_equipment[i] for i in equipment_indices if 0 <= i < len(all_equipment)]
                activity.requires_equipment = required_equipment
            except (ValueError, IndexError):
                print("Equipamento invalido, nenhum equipamento sera requerido")
                activity.requires_equipment = []
        else:
            activity.requires_equipment = []
    else:
        activity.requires_equipment = []
    
    # PASSO 6: Horario
    print("\n--- HORARIO ---")
    print("Dias disponiveis: Monday, Tuesday, Wednesday, Thursday, Friday")
    day = input("Dia da semana: ")
    
    try:
        start = int(input("Hora de inicio (8-20): "))
        end = int(input("Hora de fim (9-21): "))
        
        if not (8 <= start <= 20 and 9 <= end <= 21 and start < end):
            print("Horario invalido")
            return
    except ValueError:
        print("Horario invalido")
        return
    
    # PASSO 7: Criar reserva
    print("\n[BOOKING] Processando pedido...")
    sync_reasoner(onto, infer_property_values=True, debug=False)
    
    booking = booking_agent.process_booking_request(
        activity=activity,
        person=professor,
        start=start,
        end=end,
        day=day
    )
    
    sync_reasoner(onto, infer_property_values=True, debug=False)
    
    if booking:
        print(f"\nSUCESSO: Reserva {booking.name} criada!")
        print(f"  Sala alocada: {booking.allocated_room.name}")
        print(f"  Capacidade: {booking.allocated_room.has_capacity if hasattr(booking.allocated_room, 'has_capacity') else '?'}")
    else:
        print("\nERRO: Nao foi possivel criar a reserva")


def cancel_booking_interactive(conflict_agent):
    """Interface interativa para cancelar reserva"""
    confirmed = [b for b in onto.RoomBooking.instances() 
                if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
    
    if not confirmed:
        print("\nNenhuma reserva para cancelar")
        return
    
    print("\n" + "="*70)
    print("CANCELAR RESERVA")
    print("="*70)
    
    for i, b in enumerate(confirmed, 1):
        activity = b.has_activity.name if hasattr(b, 'has_activity') else '?'
        person = b.booked_by.name if hasattr(b, 'booked_by') else '?'
        time_info = f"{b.day_of_week} {b.start_time}:00-{b.end_time}:00" if hasattr(b, 'start_time') else '?'
        print(f"{i}. {b.name} - {activity} (Prof: {person}, {time_info})")
    
    try:
        booking_choice = int(input("\nEscolha a reserva (numero): ")) - 1
        booking = confirmed[booking_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    # Identificacao do professor
    teachers = list(onto.Teacher.instances())
    print("\nQuem esta a cancelar?")
    for i, prof in enumerate(teachers, 1):
        print(f"{i}. {prof.name}")
    
    try:
        prof_choice = int(input("\nIdentifique-se (numero): ")) - 1
        requester = teachers[prof_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    success = conflict_agent.handle_booking_cancellation(booking, requester)
    
    sync_reasoner(onto, infer_property_values=True, debug=False)
    
    if success:
        print(f"\nSUCESSO: Reserva {booking.name} cancelada!")
    else:
        print("\nERRO: Cancelamento nao autorizado")


def mark_room_unavailable_interactive(conflict_agent):
    """Interface interativa para marcar sala como indisponivel"""
    rooms = list(onto.Room.instances())
    
    print("\n" + "="*70)
    print("MARCAR SALA INDISPONIVEL")
    print("="*70)
    
    for i, room in enumerate(rooms, 1):
        cap = room.has_capacity if hasattr(room, 'has_capacity') else '?'
        print(f"{i}. {room.name} (capacidade: {cap})")
    
    try:
        room_choice = int(input("\nEscolha a sala (numero): ")) - 1
        room = rooms[room_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    print("\nDias disponiveis: Monday, Tuesday, Wednesday, Thursday, Friday")
    day = input("Dia da semana: ")
    
    try:
        start = int(input("Hora de inicio (0-23): "))
        end = int(input("Hora de fim (1-24): "))
    except ValueError:
        print("Horario invalido")
        return
    
    reason = input("Motivo: ")
    
    print("\n[CONFLICT] Processando indisponibilidade...")
    stats = conflict_agent.handle_room_unavailability(room, start, end, day, reason)
    
    sync_reasoner(onto, infer_property_values=True, debug=False)
    
    print(f"\nRESULTADO:")
    print(f"  Afetadas: {stats['affected']}")
    print(f"  Realocadas: {stats['reallocated']}")
    print(f"  Canceladas: {stats['failed']}")


def run_system():
    """Funcao principal do sistema"""
    print("\n" + "="*70)
    print("SISTEMA DE GESTAO DE SALAS - DEI")
    print(f"Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Setup inicial
    clear_ontology()
    setup_environment()
    
    # Inicializar agentes
    print("\n[INIT] Inicializando agentes...")
    booking_agent = BookingAgent(onto)
    conflict_agent = ConflictResolutionAgent(onto)
    print("[INIT] Agentes inicializados!")
    
    # Loop principal
    while True:
        display_menu()
        
        try:
            choice = input("\nEscolha uma opcao: ")
            
            if choice == '1':
                create_booking_interactive(booking_agent)
            elif choice == '2':
                cancel_booking_interactive(conflict_agent)
            elif choice == '3':
                list_bookings()
            elif choice == '4':
                mark_room_unavailable_interactive(conflict_agent)
            elif choice == '5':
                conflict_agent.validate_system_consistency()
                sync_reasoner(onto, infer_property_values=True, debug=False)
            elif choice == '6':
                print_statistics()
            elif choice == '7':
                print("\nEncerrando sistema...")
                break
            else:
                print("\nOpcao invalida")
        
        except KeyboardInterrupt:
            print("\n\nEncerrando sistema...")
            break
        except Exception as e:
            print(f"\nErro: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\nFim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)


if __name__ == "__main__":
    run_system()