# agents.py
from owlready2 import *
from typing import List, Optional, Tuple

class BookingAgent:
    """
    Agente 1: Gestao Normal de Bookings (Operacao do Dia-a-Dia)
    
    Responsabilidades:
    - Processar pedidos de reserva
    - Encontrar salas adequadas (capacidade + equipamento)
    - VERIFICAR conflitos de tempo
    - APLICAR prioridades ao alocar
    - Criar bookings como "confirmed"
    
    IMPORTANTE: Apenas professores podem fazer bookings de aulas e exames
    """
    
    def __init__(self, ontology):
        self.onto = ontology
        print("[BookingAgent] Agente iniciado")
    
    def process_booking_request(self, activity: Thing, person: Thing, 
                                start: int, end: int, day: str, 
                                is_priority: bool = False) -> Optional[Thing]:
        """
        Processa um pedido de reserva (workflow completo)
        
        Workflow:
        1. VALIDAR se person tem permissao para reservar
        2. Determinar requisitos da atividade
        3. Encontrar salas adequadas
        4. Verificar disponibilidade temporal
        5. Se nao disponivel mas tem prioridade: tentar substituir
        6. Criar booking "confirmed" ou retornar None
        """
        
        print(f"\n{'='*70}")
        print(f"[BookingAgent] NOVO PEDIDO DE RESERVA")
        print(f"{'='*70}")
        print(f"  Atividade: {activity.name}")
        print(f"  Tipo: {'EXAME' if isinstance(activity, self.onto.Exam) else 'AULA'}")
        print(f"  Solicitante: {person.name} ({'Professor' if isinstance(person, self.onto.Teacher) else 'Estudante'})")
        print(f"  Horario: {day} {start}:00 - {end}:00")
        print(f"  Prioridade explicita: {is_priority}")
        
        # PASSO 1: VALIDACAO - Apenas professores podem reservar aulas e exames
        if not isinstance(person, self.onto.Teacher):
            print(f"\n  PEDIDO REJEITADO: Apenas professores podem reservar aulas e exames")
            print(f"  Solicitante: {person.name} (Estudante)")
            return None
        
        # PASSO 2: Determinar requisitos
        required_capacity = activity.expected_attendees if hasattr(activity, 'expected_attendees') else 30
        required_equipment = list(activity.requires_equipment) if hasattr(activity, 'requires_equipment') else []
        
        print(f"\n  Requisitos:")
        print(f"     Capacidade: {required_capacity} pessoas")
        if required_equipment:
            print(f"     Equipamento: {[eq.name for eq in required_equipment]}")
        
        # PASSO 3: Encontrar salas adequadas
        suitable_rooms = self._find_suitable_rooms(required_capacity, required_equipment)
        
        if not suitable_rooms:
            print(f"\n  PEDIDO REJEITADO: Nenhuma sala adequada encontrada!")
            return None
        
        print(f"\n  Encontradas {len(suitable_rooms)} salas adequadas: {[r.name for r in suitable_rooms]}")
        
        # PASSO 4: Tentar encontrar sala disponivel
        available_room = self._find_available_room(suitable_rooms, start, end, day)
        
        if available_room:
            # Sala disponivel - alocar diretamente
            print(f"\n  Sala disponivel encontrada: {available_room.name}")
            booking = self._create_booking(activity, person, available_room, start, end, day, is_priority)
            print(f"\n  PEDIDO APROVADO: Reserva criada {booking.name}")
            return booking
        
        # PASSO 5: Nenhuma sala disponivel - verificar se pode substituir por prioridade
        print(f"\n  Nenhuma sala disponivel no horario solicitado")
        print(f"  Verificando se pode substituir por prioridade...")
        
        result = self._try_priority_substitution(activity, person, suitable_rooms, start, end, day, is_priority)
        
        return result
    
    def _find_suitable_rooms(self, capacity: int, required_equipment: List) -> List[Thing]:
        """
        Encontra salas que atendem aos requisitos de capacidade e equipamento
        """
        suitable = []
        
        for room in self.onto.Room.instances():
            # Verificar capacidade
            if not hasattr(room, 'has_capacity') or room.has_capacity < capacity:
                continue
            
            # Verificar equipamento
            if required_equipment:
                room_equipment = set(room.has_equipment) if hasattr(room, 'has_equipment') else set()
                required_set = set(required_equipment)
                
                # Sala deve ter TODO o equipamento requerido
                if not required_set.issubset(room_equipment):
                    continue
            
            suitable.append(room)
        
        # Ordenar por capacidade (preferir menores que servem = otimizar)
        suitable.sort(key=lambda r: r.has_capacity if hasattr(r, 'has_capacity') else 999)
        
        return suitable
    
    def _find_available_room(self, rooms: List[Thing], start: int, 
                            end: int, day: str) -> Optional[Thing]:
        """
        Procura a primeira sala disponivel no horario especificado
        """
        for room in rooms:
            if self._is_room_available(room, start, end, day):
                return room
        return None
    
    def _is_room_available(self, room: Thing, start: int, end: int, day: str) -> bool:
        """
        Verifica se uma sala esta disponivel no horario especificado
        (sem conflitos com bookings confirmados)
        """
        # Buscar bookings CONFIRMADOS desta sala
        confirmed_bookings = [b for b in self.onto.RoomBooking.instances()
                             if hasattr(b, 'booking_status') and b.booking_status == "confirmed"
                             and hasattr(b, 'allocated_room') and b.allocated_room == room]
        
        for booking in confirmed_bookings:
            # Verificar se e o mesmo dia
            if hasattr(booking, 'day_of_week') and booking.day_of_week != day:
                continue
            
            # Verificar sobreposicao de horarios
            if hasattr(booking, 'start_time') and hasattr(booking, 'end_time'):
                if self._time_overlap(start, end, booking.start_time, booking.end_time):
                    return False  # Ha conflito!
        
        return True  # Sem conflitos
    
    def _time_overlap(self, start1: int, end1: int, start2: int, end2: int) -> bool:
        """
        Verifica se dois intervalos de tempo se sobrepoem
        
        Exemplo: [14,16] e [15,17] sobrepoem-se
                 [14,16] e [16,18] NAO sobrepoem (adjacentes)
        """
        return start1 < end2 and start2 < end1
    
    def _try_priority_substitution(self, activity: Thing, person: Thing, 
                                   suitable_rooms: List[Thing], start: int, 
                                   end: int, day: str, is_priority: bool) -> Optional[Thing]:
        """
        Tenta alocar substituindo uma reserva de MENOR prioridade
        
        Este e o comportamento chave do Agente 1!
        """
        
        # Para cada sala adequada, verificar se ha bookings de menor prioridade
        for room in suitable_rooms:
            conflicting = self._get_conflicting_bookings(room, start, end, day)
            
            if not conflicting:
                continue  # Nao deveria acontecer, mas safety check
            
            print(f"\n     Analisando {room.name}: {len(conflicting)} conflito(s)")
            
            # Verificar se a NOVA reserva tem prioridade sobre TODAS as conflituosas
            can_substitute_all = True
            
            for existing in conflicting:
                if not self._has_higher_priority(activity, person, is_priority, existing):
                    can_substitute_all = False
                    break
            
            if can_substitute_all:
                # A nova reserva tem prioridade - SUBSTITUIR!
                print(f"     Nova reserva TEM PRIORIDADE sobre todas as conflituosas")
                
                # Cancelar as existentes
                for existing in conflicting:
                    self.cancel_booking(existing, "Substituida por reserva de maior prioridade")
                
                # Criar a nova
                booking = self._create_booking(activity, person, room, start, end, day, is_priority)
                print(f"\n  PEDIDO APROVADO (por prioridade): Reserva criada {booking.name}")
                return booking
            else:
                print(f"     Reservas existentes tem prioridade")
        
        # Nenhuma sala pode ser substituida
        print(f"\n  PEDIDO REJEITADO: Sem salas disponiveis e sem prioridade para substituir")
        return None
    
    def _get_conflicting_bookings(self, room: Thing, start: int, 
                                  end: int, day: str) -> List[Thing]:
        """
        Retorna bookings confirmados que conflitam com o horario especificado
        """
        conflicts = []
        
        confirmed_bookings = [b for b in self.onto.RoomBooking.instances()
                             if hasattr(b, 'booking_status') and b.booking_status == "confirmed"
                             and hasattr(b, 'allocated_room') and b.allocated_room == room]
        
        for booking in confirmed_bookings:
            if hasattr(booking, 'day_of_week') and booking.day_of_week != day:
                continue
            
            if hasattr(booking, 'start_time') and hasattr(booking, 'end_time'):
                if self._time_overlap(start, end, booking.start_time, booking.end_time):
                    conflicts.append(booking)
        
        return conflicts
    
    def _has_higher_priority(self, new_activity: Thing, new_person: Thing, 
                            new_is_priority: bool, existing_booking: Thing) -> bool:
        """
        Verifica se a NOVA reserva tem prioridade sobre a EXISTENTE
        
        Regras de Prioridade (maior -> menor):
        1. Exam > Lecture
        2. is_priority = True > False
        3. Teacher > Student
        4. FIFO (mais antiga ganha) - mas aqui a existente sempre ganha em empate
        
        Returns:
            True se nova tem MAIOR prioridade
            False se existente tem maior ou IGUAL prioridade
        """
        
        existing_activity = existing_booking.has_activity if hasattr(existing_booking, 'has_activity') else None
        existing_person = existing_booking.booked_by if hasattr(existing_booking, 'booked_by') else None
        existing_is_priority = existing_booking.is_priority if hasattr(existing_booking, 'is_priority') else False
        
        # REGRA 1: Exam vs Lecture
        new_is_exam = isinstance(new_activity, self.onto.Exam)
        existing_is_exam = isinstance(existing_activity, self.onto.Exam) if existing_activity else False
        
        if new_is_exam and not existing_is_exam:
            print(f"        -> EXAM tem prioridade sobre AULA")
            return True
        elif existing_is_exam and not new_is_exam:
            print(f"        -> EXAM existente mantem prioridade")
            return False
        
        # REGRA 2: is_priority flag
        if new_is_priority and not existing_is_priority:
            print(f"        -> Priority flag da prioridade a nova")
            return True
        elif existing_is_priority and not new_is_priority:
            print(f"        -> Priority flag mantem existente")
            return False
        
        # REGRA 3: Teacher vs Student
        new_is_teacher = isinstance(new_person, self.onto.Teacher)
        existing_is_teacher = isinstance(existing_person, self.onto.Teacher) if existing_person else False
        
        if new_is_teacher and not existing_is_teacher:
            print(f"        -> Professor tem prioridade sobre estudante")
            return True
        elif existing_is_teacher and not new_is_teacher:
            print(f"        -> Professor existente mantem prioridade")
            return False
        
        # REGRA 4: FIFO - em empate, a existente ganha (chegou primeiro)
        print(f"        -> Mesma prioridade: existente mantem (FIFO)")
        return False
    
    def _create_booking(self, activity: Thing, person: Thing, room: Thing,
                       start: int, end: int, day: str, is_priority: bool) -> Thing:
        """
        Cria uma nova reserva CONFIRMADA na ontologia
        """
        booking_name = f"booking_{activity.name}_{room.name}_{day}_{start}"
        booking = self.onto.RoomBooking(booking_name)
        
        # Propriedades
        booking.has_activity = activity
        booking.booked_by = person
        booking.allocated_room = room
        booking.start_time = start
        booking.end_time = end
        booking.day_of_week = day
        booking.is_priority = is_priority
        booking.booking_status = "confirmed"  # Ja confirmado!
        booking.duration = end - start
        
        return booking
    
    def cancel_booking(self, booking: Thing, reason: str = ""):
        """
        Cancela uma reserva existente (uso interno do agente)
        
        NOTA: Este metodo e para uso INTERNO do agente (ex: substituicao por prioridade)
        Para cancelamentos solicitados por usuarios, usar handle_booking_cancellation do Agente 2
        """
        booking.booking_status = "cancelled"
        print(f"        Cancelado: {booking.name}")
        if reason:
            print(f"           Motivo: {reason}")
    
    def get_booking_statistics(self) -> dict:
        """
        Retorna estatisticas sobre as reservas
        """
        all_bookings = list(self.onto.RoomBooking.instances())
        
        return {
            'total_bookings': len(all_bookings),
            'confirmed': len([b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]),
            'cancelled': len([b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "cancelled"]),
        }


class ConflictResolutionAgent:
    """
    Agente 2: Resolucao de Conflitos e Gestao de Emergencias (Pos-processamento)
    
    Responsabilidades:
    - Detectar conflitos que nao deviam existir no sistema
    - Gerir indisponibilidade de salas (manutencao, avarias)
    - Realocar bookings afetados por cancelamentos ou emergencias
    - Resolver inconsistencias nos dados
    - Validar consistencia do sistema
    
    IMPORTANTE: Apenas professores podem cancelar bookings de aulas e exames
    """
    
    def __init__(self, ontology):
        self.onto = ontology
        print("[ConflictResolutionAgent] Agente iniciado")
    
    def detect_all_conflicts(self) -> List[Tuple[Thing, Thing]]:
        """
        Varre TODAS as bookings confirmadas e detecta conflitos temporais
        
        Um conflito existe quando:
        - 2+ bookings confirmados
        - Mesma sala
        - Mesmo dia
        - Horarios sobrepostos
        
        Este metodo detecta problemas que NAO DEVIAM EXISTIR
        (porque o Agente 1 deveria ter prevenido)
        
        Returns:
            Lista de pares de bookings em conflito: [(b1, b2), ...]
        """
        
        print(f"\n{'='*70}")
        print(f"[ConflictResolutionAgent] AUDITORIA DE CONFLITOS")
        print(f"{'='*70}")
        
        conflicts = []
        
        # Buscar todas as bookings confirmadas
        confirmed = [b for b in self.onto.RoomBooking.instances()
                    if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
        
        print(f"  Total de reservas confirmadas: {len(confirmed)}")
        
        # Comparar cada par de bookings
        for i, b1 in enumerate(confirmed):
            for b2 in confirmed[i+1:]:  # Evitar comparar b1 com b1
                
                # Verificar se sao na mesma sala
                if not (hasattr(b1, 'allocated_room') and hasattr(b2, 'allocated_room')):
                    continue
                
                if b1.allocated_room != b2.allocated_room:
                    continue
                
                # Verificar se sao no mesmo dia
                if not (hasattr(b1, 'day_of_week') and hasattr(b2, 'day_of_week')):
                    continue
                
                if b1.day_of_week != b2.day_of_week:
                    continue
                
                # Verificar se os horarios se sobrepoem
                if not (hasattr(b1, 'start_time') and hasattr(b1, 'end_time') and
                       hasattr(b2, 'start_time') and hasattr(b2, 'end_time')):
                    continue
                
                if self._time_overlap(b1.start_time, b1.end_time, b2.start_time, b2.end_time):
                    conflicts.append((b1, b2))
                    print(f"\n  CONFLITO DETECTADO:")
                    print(f"     {b1.name}: {b1.day_of_week} {b1.start_time}:00-{b1.end_time}:00")
                    print(f"     {b2.name}: {b2.day_of_week} {b2.start_time}:00-{b2.end_time}:00")
                    print(f"     Sala: {b1.allocated_room.name}")
        
        if not conflicts:
            print(f"\n  Nenhum conflito detectado! Sistema consistente.")
        else:
            print(f"\n  Total de conflitos encontrados: {len(conflicts)}")
        
        return conflicts
    
    def _time_overlap(self, start1: int, end1: int, start2: int, end2: int) -> bool:
        """Mesma logica do Agente 1"""
        return start1 < end2 and start2 < end1
    
    def resolve_detected_conflict(self, booking1: Thing, booking2: Thing) -> Thing:
        """
        Resolve um conflito entre 2 bookings aplicando regras de prioridade
        
        Cancela a booking de MENOR prioridade e mantem a de MAIOR
        
        Returns:
            A booking que foi MANTIDA
        """
        
        print(f"\n{'='*70}")
        print(f"[ConflictResolutionAgent] RESOLUCAO DE CONFLITO")
        print(f"{'='*70}")
        print(f"  Booking 1: {booking1.name}")
        print(f"  Booking 2: {booking2.name}")
        
        # Comparar prioridades
        if self._has_higher_priority(booking1, booking2):
            # Booking 1 tem maior prioridade
            print(f"\n  Decisao: Manter {booking1.name} (maior prioridade)")
            booking2.booking_status = "cancelled"
            print(f"  Cancelado: {booking2.name}")
            return booking1
        else:
            # Booking 2 tem maior ou igual prioridade
            print(f"\n  Decisao: Manter {booking2.name} (maior prioridade)")
            booking1.booking_status = "cancelled"
            print(f"  Cancelado: {booking1.name}")
            return booking2
    
    def _has_higher_priority(self, b1: Thing, b2: Thing) -> bool:
        """
        Compara prioridades de 2 bookings EXISTENTES
        
        Mesmas regras do Agente 1:
        1. Exam > Lecture
        2. is_priority = True > False
        3. Teacher > Student
        4. FIFO (mais antiga)
        """
        
        # Extrair informacoes
        act1 = b1.has_activity if hasattr(b1, 'has_activity') else None
        act2 = b2.has_activity if hasattr(b2, 'has_activity') else None
        
        person1 = b1.booked_by if hasattr(b1, 'booked_by') else None
        person2 = b2.booked_by if hasattr(b2, 'booked_by') else None
        
        prio1 = b1.is_priority if hasattr(b1, 'is_priority') else False
        prio2 = b2.is_priority if hasattr(b2, 'is_priority') else False
        
        # REGRA 1: Exam vs Lecture
        is_exam1 = isinstance(act1, self.onto.Exam) if act1 else False
        is_exam2 = isinstance(act2, self.onto.Exam) if act2 else False
        
        if is_exam1 and not is_exam2:
            return True
        elif is_exam2 and not is_exam1:
            return False
        
        # REGRA 2: is_priority flag
        if prio1 and not prio2:
            return True
        elif prio2 and not prio1:
            return False
        
        # REGRA 3: Teacher vs Student
        is_teacher1 = isinstance(person1, self.onto.Teacher) if person1 else False
        is_teacher2 = isinstance(person2, self.onto.Teacher) if person2 else False
        
        if is_teacher1 and not is_teacher2:
            return True
        elif is_teacher2 and not is_teacher1:
            return False
        
        # REGRA 4: FIFO - assumimos que b1 e mais antiga (chegou primeiro na lista)
        # Em caso real, poderiamos usar timestamps
        return True  # b1 mantem em caso de empate
    
    def handle_room_unavailability(self, room: Thing, start: int, end: int, 
                                   day: str, reason: str = "Manutencao") -> dict:
        """
        Marca uma sala como indisponivel e realoca TODAS as bookings afetadas
        
        Cenarios:
        - Sala precisa de manutencao
        - Equipamento avariado
        - Sala danificada
        - Emergencia (incendio, inundacao)
        
        Returns:
            Estatisticas: {affected, reallocated, failed}
        """
        
        print(f"\n{'='*70}")
        print(f"[ConflictResolutionAgent] SALA INDISPONIVEL")
        print(f"{'='*70}")
        print(f"  Sala: {room.name}")
        print(f"  Periodo: {day} {start}:00 - {end}:00")
        print(f"  Motivo: {reason}")
        
        # Encontrar bookings afetadas
        affected_bookings = []
        
        for booking in self.onto.RoomBooking.instances():
            # So bookings confirmadas
            if not (hasattr(booking, 'booking_status') and booking.booking_status == "confirmed"):
                continue
            
            # So desta sala
            if not (hasattr(booking, 'allocated_room') and booking.allocated_room == room):
                continue
            
            # So no mesmo dia
            if not (hasattr(booking, 'day_of_week') and booking.day_of_week == day):
                continue
            
            # Verificar sobreposicao temporal
            if hasattr(booking, 'start_time') and hasattr(booking, 'end_time'):
                if self._time_overlap(start, end, booking.start_time, booking.end_time):
                    affected_bookings.append(booking)
        
        print(f"\n  Bookings afetadas: {len(affected_bookings)}")
        
        if not affected_bookings:
            print(f"  Nenhuma booking afetada")
            return {'affected': 0, 'reallocated': 0, 'failed': 0}
        
        # Tentar realocar cada booking
        stats = {'affected': len(affected_bookings), 'reallocated': 0, 'failed': 0}
        
        for booking in affected_bookings:
            print(f"\n  Tentando realocar: {booking.name}")
            
            if self.reallocate_booking(booking):
                stats['reallocated'] += 1
                print(f"    Realocado com sucesso!")
            else:
                stats['failed'] += 1
                print(f"    Falha na realocacao - booking cancelado")
                booking.booking_status = "cancelled"
        
        print(f"\n{'='*70}")
        print(f"  RESUMO:")
        print(f"    Afetadas: {stats['affected']}")
        print(f"    Realocadas: {stats['reallocated']}")
        print(f"    Falhadas (canceladas): {stats['failed']}")
        print(f"{'='*70}")
        
        return stats
    
    def reallocate_booking(self, booking: Thing) -> bool:
        """
        Tenta encontrar uma sala alternativa para uma booking
        
        Processo:
        1. Determinar requisitos da booking
        2. Encontrar salas adequadas
        3. Verificar disponibilidade
        4. Mudar a sala da booking
        
        Returns:
            True se conseguiu realocar, False caso contrario
        """
        
        # Extrair informacoes da booking
        if not hasattr(booking, 'has_activity'):
            return False
        
        activity = booking.has_activity
        
        # Requisitos
        required_capacity = activity.expected_attendees if hasattr(activity, 'expected_attendees') else 30
        required_equipment = list(activity.requires_equipment) if hasattr(activity, 'requires_equipment') else []
        
        start = booking.start_time if hasattr(booking, 'start_time') else None
        end = booking.end_time if hasattr(booking, 'end_time') else None
        day = booking.day_of_week if hasattr(booking, 'day_of_week') else None
        
        if start is None or end is None or day is None:
            return False
        
        # Encontrar salas adequadas
        suitable_rooms = self._find_suitable_rooms(required_capacity, required_equipment)
        
        # Excluir a sala atual (que esta indisponivel)
        current_room = booking.allocated_room if hasattr(booking, 'allocated_room') else None
        if current_room:
            suitable_rooms = [r for r in suitable_rooms if r != current_room]
        
        if not suitable_rooms:
            print(f"      Nenhuma sala alternativa adequada")
            return False
        
        # Procurar sala disponivel
        for room in suitable_rooms:
            if self._is_room_available(room, start, end, day):
                # Encontrou! Mudar a sala
                booking.allocated_room = room
                print(f"      Realocado para {room.name}")
                return True
        
        print(f"      Todas as salas alternativas estao ocupadas")
        return False
    
    def _find_suitable_rooms(self, capacity: int, required_equipment: List) -> List[Thing]:
        """
        Encontra salas adequadas (mesma logica do Agente 1)
        """
        suitable = []
        
        for room in self.onto.Room.instances():
            if not hasattr(room, 'has_capacity') or room.has_capacity < capacity:
                continue
            
            if required_equipment:
                room_equipment = set(room.has_equipment) if hasattr(room, 'has_equipment') else set()
                required_set = set(required_equipment)
                
                if not required_set.issubset(room_equipment):
                    continue
            
            suitable.append(room)
        
        suitable.sort(key=lambda r: r.has_capacity if hasattr(r, 'has_capacity') else 999)
        return suitable
    
    def _is_room_available(self, room: Thing, start: int, end: int, day: str) -> bool:
        """
        Verifica disponibilidade (mesma logica do Agente 1)
        """
        confirmed_bookings = [b for b in self.onto.RoomBooking.instances()
                             if hasattr(b, 'booking_status') and b.booking_status == "confirmed"
                             and hasattr(b, 'allocated_room') and b.allocated_room == room]
        
        for booking in confirmed_bookings:
            if hasattr(booking, 'day_of_week') and booking.day_of_week != day:
                continue
            
            if hasattr(booking, 'start_time') and hasattr(booking, 'end_time'):
                if self._time_overlap(start, end, booking.start_time, booking.end_time):
                    return False
        
        return True
    
    def handle_booking_cancellation(self, booking: Thing, requester: Thing) -> bool:
        """
        Processa o cancelamento de uma booking
        
        REGRAS:
        - Apenas professores podem cancelar bookings de aulas e exames
        - O professor deve ser o dono da booking (booked_by)
        
        Args:
            booking: A booking a cancelar
            requester: Quem esta a pedir o cancelamento (deve ser Teacher)
        
        Returns:
            True se cancelou, False se nao tem permissao
        """
        
        if not hasattr(booking, 'booking_status'):
            return False
        
        # Se ja esta cancelado, nao fazer nada
        if booking.booking_status == "cancelled":
            print(f"[ConflictResolutionAgent] Booking ja estava cancelado: {booking.name}")
            return False
        
        # VALIDACAO: Apenas professores podem cancelar
        if not isinstance(requester, self.onto.Teacher):
            print(f"[ConflictResolutionAgent] NEGADO: Apenas professores podem cancelar bookings")
            print(f"  Requester: {requester.name} (Estudante)")
            return False
        
        # VALIDACAO: Professor deve ser o dono da booking
        if not hasattr(booking, 'booked_by') or booking.booked_by != requester:
            print(f"[ConflictResolutionAgent] NEGADO: Professor nao e o dono da booking")
            print(f"  Booking de: {booking.booked_by.name if hasattr(booking, 'booked_by') else 'desconhecido'}")
            print(f"  Requester: {requester.name}")
            return False
        
        # OK - professor pode cancelar sua propria booking
        booking.booking_status = "cancelled"
        print(f"[ConflictResolutionAgent] Booking cancelado por professor: {booking.name}")
        return True
    
    def validate_system_consistency(self) -> dict:
        """
        Valida a consistencia geral do sistema
    
        Verifica:
        - Conflitos temporais
        - Bookings sem sala
        - Bookings sem atividade
        - Propriedades faltando
        """
    
        print(f"\n{'='*70}")
        print(f"[ConflictResolutionAgent] VALIDACAO DE CONSISTENCIA")
        print(f"{'='*70}")
    
        issues = {
            'conflicts': [],
            'missing_room': [],
            'missing_activity': [],
            'missing_properties': []
        }
    
        # 1. Detectar conflitos
        conflicts = self.detect_all_conflicts()
        issues['conflicts'] = conflicts
        
        # 2. Bookings sem sala
        for b in self.onto.RoomBooking.instances():
            if hasattr(b, 'booking_status') and b.booking_status == "confirmed":
                if not hasattr(b, 'allocated_room'):
                    issues['missing_room'].append(b)
        
        # 3. Bookings sem atividade
        for b in self.onto.RoomBooking.instances():
            if hasattr(b, 'booking_status') and b.booking_status == "confirmed":
                if not hasattr(b, 'has_activity'):
                    issues['missing_activity'].append(b)
        
        # 4. Propriedades faltando
        for b in self.onto.RoomBooking.instances():
            if hasattr(b, 'booking_status') and b.booking_status == "confirmed":
                missing = []
                if not hasattr(b, 'start_time'):
                    missing.append('start_time')
                if not hasattr(b, 'end_time'):
                    missing.append('end_time')
                if not hasattr(b, 'day_of_week'):
                    missing.append('day_of_week')
                
                if missing:
                    issues['missing_properties'].append((b, missing))
        
        # Resumo
        print(f"\n  RESULTADO:")
        print(f"    Conflitos temporais: {len(issues['conflicts'])}")
        print(f"    Sem sala: {len(issues['missing_room'])}")
        print(f"    Sem atividade: {len(issues['missing_activity'])}")
        print(f"    Com propriedades faltando: {len(issues['missing_properties'])}")
        
        if all(len(v) == 0 for v in issues.values()):
            print(f"\n  Sistema totalmente consistente!")
        else:
            print(f"\n  Inconsistencias detectadas!")
        
        return issues

    def find_overbooked_rooms(self) -> dict:
        """
        Identifica salas com excesso de reservas em determinados periodos
        """
        overbooked = {}
        
        for room in self.onto.Room.instances():
            bookings = [b for b in self.onto.RoomBooking.instances()
                    if hasattr(b, 'booking_status') and b.booking_status == "confirmed"
                    and hasattr(b, 'allocated_room') and b.allocated_room == room]
            
            # Agrupar por dia
            by_day = {}
            for b in bookings:
                if hasattr(b, 'day_of_week'):
                    day = b.day_of_week
                    if day not in by_day:
                        by_day[day] = []
                    by_day[day].append(b)
            
            # Verificar conflitos em cada dia
            for day, day_bookings in by_day.items():
                for i, b1 in enumerate(day_bookings):
                    for b2 in day_bookings[i+1:]:
                        if hasattr(b1, 'start_time') and hasattr(b1, 'end_time') and \
                        hasattr(b2, 'start_time') and hasattr(b2, 'end_time'):
                            if self._time_overlap(b1.start_time, b1.end_time, 
                                                b2.start_time, b2.end_time):
                                if room.name not in overbooked:
                                    overbooked[room.name] = []
                                overbooked[room.name].append((b1, b2, day))
        
        return overbooked

    def get_conflict_statistics(self) -> dict:
        """
        Retorna estatisticas sobre conflitos e problemas no sistema
        """
        all_bookings = list(self.onto.RoomBooking.instances())
        confirmed = [b for b in all_bookings if hasattr(b, 'booking_status') and b.booking_status == "confirmed"]
        conflicts = self.detect_all_conflicts()
        
        return {
            'total_bookings': len(all_bookings),
            'confirmed_bookings': len(confirmed),
            'detected_conflicts': len(conflicts),
            'overbooked_rooms': len(self.find_overbooked_rooms())
        }
