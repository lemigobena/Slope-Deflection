import numpy as np
from models import Beam, Node, Span
from fem_utils import calculate_fem

class SlopeDeflectionSolver:
    def __init__(self, beam: Beam):
        self.beam = beam
        self.dof_indices = {} 
        self.n_dof = 0
        self.global_stiffness = None
        self.load_vector = None
        
    def identify_degrees_of_freedom(self):
        self.dof_indices = {}
        idx = 0
        for node in self.beam.nodes:
            if node.support_type == 'fixed':
                continue
            else:
                self.dof_indices[node.id] = idx
                idx += 1
        self.n_dof = idx
        
    def simple_assemble_solve(self):
        self.identify_degrees_of_freedom()
        
        if self.n_dof == 0:
            print("No degrees of freedom found. Statically determinate or fully fixed?")
            return

        K = np.zeros((self.n_dof, self.n_dof))
        F = np.zeros(self.n_dof) 
        
        for span in self.beam.spans:
            L = span.length
            E = span.E
            I = span.I
            
            node_a = span.start_node
            node_b = span.end_node
            
            k_ii = 4 * E * I / L 
            k_ij = 2 * E * I / L 
            
            fem_ab = 0
            fem_ba = 0
            for load in span.loads:
                fab, fba = calculate_fem(L, load.type, load.magnitude, load.location)
                fem_ab += fab
                fem_ba += fba
                
            if node_a.id in self.dof_indices:
                idx_a = self.dof_indices[node_a.id]
                K[idx_a, idx_a] += k_ii
                F[idx_a] -= fem_ab 
                
                if node_b.id in self.dof_indices:
                    idx_b = self.dof_indices[node_b.id]
                    K[idx_a, idx_b] += k_ij

            if node_b.id in self.dof_indices:
                idx_b = self.dof_indices[node_b.id]
                K[idx_b, idx_b] += k_ii
                F[idx_b] -= fem_ba
                
                if node_a.id in self.dof_indices:
                    idx_a = self.dof_indices[node_a.id]
                    K[idx_b, idx_a] += k_ij
                    
        self.global_stiffness = K
        self.load_vector = F
        
        displacements = np.linalg.solve(K, F)
        
        for node_id, idx in self.dof_indices.items():
            for node in self.beam.nodes:
                if node.id == node_id:
                    node.theta = displacements[idx]
                    break
        
        for node in self.beam.nodes:
            if node.id not in self.dof_indices:
                node.theta = 0.0
                
        print("Solved Rotations:", displacements)

    def calculate_member_end_moments(self):
        results = {}
        for span in self.beam.spans:
            L = span.length
            E = span.E
            I = span.I
            
            theta_a = span.start_node.theta
            theta_b = span.end_node.theta
            
            fem_ab = 0
            fem_ba = 0
            for load in span.loads:
                 fab, fba = calculate_fem(L, load.type, load.magnitude, load.location)
                 fem_ab += fab
                 fem_ba += fba
            
            m_ab = 2 * E * I / L * (2 * theta_a + theta_b) + fem_ab
            m_ba = 2 * E * I / L * (theta_a + 2 * theta_b) + fem_ba
            
            results[span.id] = {
                'M_ab': m_ab,
                'M_ba': m_ba,
                'V_ab': 0, 
                'V_ba': 0  
            }
            
            v_static_left = 0
            v_static_right = 0
            
            for load in span.loads:
                if load.type == 'UDL':
                    v_static_left += load.magnitude * L / 2
                    v_static_right += -1 * load.magnitude * L / 2 
                elif load.type == 'POINT':
                    b = L - load.location
                    v_static_left += load.magnitude * b / L
                    v_static_right += -1 * load.magnitude * load.location / L
            
            shear_correction = (m_ab + m_ba) / L
            results[span.id]['V_ab'] = v_static_left - shear_correction
            results[span.id]['V_ba'] = v_static_right + shear_correction 
            
        return results

    def calculate_reactions(self, member_forces):
        """
        Calculate reactions at each node based on member forces.
        Reaction Force (Upward) = Sum(Shear Forces acting on node).
        Reaction Moment (Clockwise) = Sum(Moments acting on node).
        
        V_ab is Upward Force at Start.
        V_ba is Downward Force at End (due to sign convention).
        Actually: Force Up at End = -V_ba.
        
        So Reaction Y = Sum(V_ab of spans starting here) + Sum(-V_ba of spans ending here).
        Reaction M = Sum(M_ab of spans starting here) + Sum(M_ba of spans ending here).
        """
        reactions = {}
        for node in self.beam.nodes:
            fy = 0
            mz = 0
            
            # Find all spans connected to this node
            for span in self.beam.spans:
                res = member_forces[span.id]
                
                if span.start_node.id == node.id:
                    # Node is Start of Span
                    fy += res['V_ab']
                    mz += res['M_ab']
                    
                if span.end_node.id == node.id:
                    # Node is End of Span
                    fy += -1 * res['V_ba'] # Force Up is -V_ba
                    mz += res['M_ba']
            
            # Only report if significant (or if it's a support)
            # But let's report all for check (Internal nodes should balance to 0)
            reactions[node.id] = {'Fy': fy, 'Mz': mz, 'Support': node.support_type}
            
        return reactions
