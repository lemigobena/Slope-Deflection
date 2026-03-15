import sys
from models import Beam
from solver import SlopeDeflectionSolver
from analysis import calculate_diagrams
try:
    from plotting import plot_diagrams
except ImportError:
    plot_diagrams = None

def get_float_input(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_support_input(prompt):
    valid_supports = ['fixed', 'pin', 'roller', 'free']
    while True:
        val = input(prompt).lower().strip()
        if val in valid_supports:
            return val
        print(f"Invalid support. Options: {', '.join(valid_supports)}")

def interactive_mode():
    print("\n--- Interactive Slope-Deflection Analysis ---")
    
    beam = Beam(nodes=[], spans=[])
    
    # 1. Nodes Input
    try:
        num_nodes = int(input("Enter number of nodes: "))
    except ValueError:
        print("Invalid number. Exiting.")
        return

    nodes_data = []
    print("\nEnter Node Details (sorted by position X recommended):")
    for i in range(num_nodes):
        print(f"Node {i+1}:")
        x = get_float_input(f"  Position X (m): ")
        support = get_support_input(f"  Support Type (fixed/pin/roller/free): ")
        nodes_data.append({'x': x, 'support': support})
    
    # Sort nodes by X coordinate to ensure correct span creation
    nodes_data.sort(key=lambda n: n['x'])
    
    # Add nodes to beam
    created_nodes = []
    for nd in nodes_data:
        node = beam.add_node(nd['x'], nd['support'])
        created_nodes.append(node)
        
    # 2. Spans Creation
    print("\nGenerating Spans between nodes...")
    if len(created_nodes) < 2:
        print("Error: Need at least 2 nodes to make a span.")
        return

    # Automatically create spans between sequential nodes
    for i in range(len(created_nodes) - 1):
        n_start = created_nodes[i]
        n_end = created_nodes[i+1]
        
        # Default E and I (could ask user, but keeping simple for now)
        # Assuming constant EI for simplicity or asking user?
        # Let's ask once for default EI or per span? 
        # Detailed user prompt: "Enter EI for Span X? (y/n)" -> keeping simple: Constant EI=1 for now 
        # OR ask simply:
        print(f"Span {i+1} (Node {n_start.id} -> Node {n_end.id}, Length={n_end.x - n_start.x:.2f}m)")
        # E = get_float_input("  Elastic Modulus E (e.g., 1 or 200e9): ")
        # I = get_float_input("  Moment of Inertia I (e.g., 1 or 0.0004): ")
        E = 1.0
        I = 1.0 
        
        span = beam.add_span(n_start.id, n_end.id, E, I)
        
        # 3. Loads Input per Span
        while True:
            add_load = input("  Add load to this span? (y/n): ").lower().strip()
            if add_load != 'y':
                break
            
            load_type = input("    Load Type (UDL/POINT): ").upper().strip()
            if load_type not in ['UDL', 'POINT']:
                print("    Invalid load type. Use UDL or POINT.")
                continue
                
            mag = get_float_input("    Magnitude (positive=downwards usually, check convention): ")
            # Our existing code assumes:
            # UDL: +ve magnitude is downwards? check calculates_fem checks:
            # fem_ab = -wL^2/12. If w is +ve, fem_ab is -ve (CCW).
            # Usually UDL down is +ve W.
            
            loc = None
            if load_type == 'POINT':
                loc = get_float_input(f"    Location from left node (0 to {span.length}): ")
            
            beam.add_load_to_span(span.id, load_type, mag, loc)

    # Solve
    solve_and_plot(beam)

def example_continuous_beam():
    print("\n--- Running Example: 2-Span Continuous Beam ---")
    beam = Beam(nodes=[], spans=[])
    beam.add_node(0, 'fixed')
    beam.add_node(10, 'pin')
    beam.add_node(20, 'pin')
    beam.add_span(0, 1, 1, 1)
    beam.add_span(1, 2, 1, 1)
    beam.add_load_to_span(0, 'UDL', 10)
    beam.add_load_to_span(1, 'UDL', 10)
    solve_and_plot(beam)

def solve_and_plot(beam):
    solver = SlopeDeflectionSolver(beam)
    print("\nSolving...")
    try:
        solver.simple_assemble_solve()
        results = solver.calculate_member_end_moments()
        print("Member End Forces:", results)

        reactions = solver.calculate_reactions(results)
        print("\n--- Support Reactions ---")
        for node_id, r in reactions.items():
            if r['Support'] != 'free' or (abs(r['Fy']) > 1e-5 or abs(r['Mz']) > 1e-5):
                 print(f"Node {node_id} ({r['Support']}): Vertical Reaction = {r['Fy']:.4f} kN, Moment Reaction = {r['Mz']:.4f} kNm")
        
        
        x, v, m = calculate_diagrams(beam, results)
        
        if plot_diagrams:
            print("Plotting diagrams...")
            plot_diagrams(x, v, m)
        else:
            print("Matplotlib not found. Skipping plot.")
            
    except Exception as e:
        print(f"Error during calculation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Welcome to Slope Deflection Solver")
    print("1. Run Standard Example")
    print("2. Enter Interactive Mode")
    
    choice = input("Select option (1 or 2): ").strip()
    
    if choice == '2':
        interactive_mode()
    else:
        example_continuous_beam()
