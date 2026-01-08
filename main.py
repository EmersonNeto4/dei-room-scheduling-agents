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
        projector = onto.Projector("Projector 1")
        pc = onto.PC("PC 1")
        whiteboard = onto.Whiteboard("Whiteboard 1")
        
        # Salas
        room_small = onto.Room("C6.3")
        room_small.has_capacity = 20
        room_small.has_equipment = [whiteboard]
        
        room_medium = onto.Room("E4.5")
        room_medium.has_capacity = 40
        room_medium.has_equipment = [projector, whiteboard]
        
        room_large = onto.Room("C5.2")
        room_large.has_capacity = 80
        room_large.has_equipment = [projector, pc, whiteboard]
        
        # Professores
        prof_pedro = onto.Teacher("Prof Pedro")
        prof_ricardo = onto.Teacher("Prof Ricardo")
        prof_ana = onto.Teacher("Prof Ana")
        
        # Cursos
        course_crp = onto.Course("CRP")
        course_crp.taught_by = [prof_pedro]
        
        course_ia = onto.Course("IA")
        course_ia.taught_by = [prof_ricardo]
        
        course_bd = onto.Course("BD")
        course_bd.taught_by = [prof_ana]
        
        # Atividades
        lecture_crp = onto.Lecture("Aula CRP")
        lecture_crp.expected_attendees = 50
        lecture_crp.for_course = course_crp
        lecture_crp.requires_equipment = [projector]
        
        lecture_ia = onto.Lecture("Aula IA")
        lecture_ia.expected_attendees = 30
        lecture_ia.for_course = course_ia
        lecture_ia.requires_equipment = [projector]
        
        exam_bd = onto.Exam("Exame BD")
        exam_bd.expected_attendees = 35
        exam_bd.for_course = course_bd
        exam_bd.requires_equipment = []
    
    print("[SETUP] Ambiente criado com sucesso!")
    return room_small, room_medium, room_large, prof_pedro, prof_ricardo, prof_ana, lecture_crp, lecture_ia, exam_bd


def sync_and_classify(context=""):
    """Sincroniza o reasoner e classifica instancias"""
    print(f"\n[REASONER] Sincronizando {context}...")
    sync_reasoner(onto, infer_property_values=True, debug=False)
    print(f"[REASONER] Sincronizacao concluida")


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
    print(f"  Atividades: {len(list(onto.Activity.instances()))}")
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
    print("4. Detectar conflitos")
    print("5. Marcar sala como indisponivel")
    print("6. Validar consistencia do sistema")
    print("7. Ver estatisticas")
    print("8. Sincronizar reasoner")
    print("9. Sair")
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
    
    # Listar atividades disponiveis
    activities = list(onto.Activity.instances())
    print("\nAtividades disponiveis:")
    for i, act in enumerate(activities, 1):
        act_type = 'EXAME' if isinstance(act, onto.Exam) else 'AULA'
        print(f"{i}. {act.name} ({act_type})")
    
    try:
        act_choice = int(input("\nEscolha a atividade (numero): ")) - 1
        activity = activities[act_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    # Listar professores
    teachers = list(onto.Teacher.instances())
    print("\nProfessores disponiveis:")
    for i, prof in enumerate(teachers, 1):
        print(f"{i}. {prof.name}")
    
    try:
        prof_choice = int(input("\nEscolha o professor (numero): ")) - 1
        professor = teachers[prof_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    # Horario
    day = input("\nDia da semana (Monday/Tuesday/Wednesday/Thursday/Friday): ")
    try:
        start = int(input("Hora de inicio (8-20): "))
        end = int(input("Hora de fim (9-21): "))
    except ValueError:
        print("Horario invalido")
        return
    
    # Criar reserva
    print("\n[BOOKING] Processando pedido...")
    booking = booking_agent.process_booking_request(
        activity=activity,
        person=professor,
        start=start,
        end=end,
        day=day
    )
    
    if booking:
        print(f"\nSUCESSO: Reserva {booking.name} criada!")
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
        print(f"{i}. {b.name} - {activity} (Prof: {person})")
    
    try:
        booking_choice = int(input("\nEscolha a reserva (numero): ")) - 1
        booking = confirmed[booking_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    # Listar professores
    teachers = list(onto.Teacher.instances())
    print("\nQuem esta a cancelar?")
    for i, prof in enumerate(teachers, 1):
        print(f"{i}. {prof.name}")
    
    try:
        prof_choice = int(input("\nEscolha o professor (numero): ")) - 1
        requester = teachers[prof_choice]
    except (ValueError, IndexError):
        print("Escolha invalida")
        return
    
    success = conflict_agent.handle_booking_cancellation(booking, requester)
    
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
    
    day = input("\nDia da semana (Monday/Tuesday/Wednesday/Thursday/Friday): ")
    try:
        start = int(input("Hora de inicio (0-23): "))
        end = int(input("Hora de fim (1-24): "))
    except ValueError:
        print("Horario invalido")
        return
    
    reason = input("Motivo: ")
    
    print("\n[CONFLICT] Processando indisponibilidade...")
    stats = conflict_agent.handle_room_unavailability(room, start, end, day, reason)
    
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
    sync_and_classify("inicial")
    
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
                conflicts = conflict_agent.detect_all_conflicts()
                if not conflicts:
                    print("\nNenhum conflito detectado")
            elif choice == '5':
                mark_room_unavailable_interactive(conflict_agent)
            elif choice == '6':
                conflict_agent.validate_system_consistency()
            elif choice == '7':
                print_statistics()
            elif choice == '8':
                sync_and_classify("manual")
            elif choice == '9':
                print("\nEncerrando sistema...")
                break
            else:
                print("\nOpcao invalida")
        
        except KeyboardInterrupt:
            print("\n\nEncerrando sistema...")
            break
        except Exception as e:
            print(f"\nErro: {e}")
    
    print(f"\nFim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)


if __name__ == "__main__":
    run_system()