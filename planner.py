from unified_planning.shortcuts import *
from unified_planning.io import PDDLReader
from unified_planning.engines import PlanGenerationResultStatus

def run_planner():
    print("Carregando ficheiros PDDL...")
    
    reader = PDDLReader()
    
    try:
        problem = reader.parse_problem('domain-dei.pddl', 'problem-dei.pddl')
        print("Ficheiros carregados com sucesso!")
        
        print("\nResolvendo problema com Fast-Downward...")
        
        with OneshotPlanner(name='fast-downward') as planner:
            result = planner.solve(problem)
            
            print(f"\nStatus: {result.status}")
            
            if result.status in [PlanGenerationResultStatus.SOLVED_SATISFICING, 
                                PlanGenerationResultStatus.SOLVED_OPTIMALLY]:
                print("\n" + "="*70)
                print("PLANO ENCONTRADO:")
                print("="*70)
                for i, action in enumerate(result.plan.actions, 1):
                    print(f"{i}. {action}")
                print("="*70)
            else:
                print("\nNenhum plano encontrado")
                
    except Exception as e:
        print(f"\nErro ao processar PDDL: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_planner()