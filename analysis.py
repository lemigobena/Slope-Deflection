import numpy as np

def calculate_diagrams(beam, fem_results, num_points=100):
    x_coords = []
    shear_vals = []
    moment_vals = []
    
    current_x = 0
    
    for span in beam.spans:
        res = fem_results[span.id]
        v_start = res['V_ab']
        m_start = res['M_ab'] 
        
        m_curr = m_start 
        
        xs = np.linspace(0, span.length, num_points)
        
        for x in xs:
            v_curr = v_start
            m_cal = m_start + v_start * x
            
            for load in span.loads:
                if load.type == 'UDL':
                    v_curr -= load.magnitude * x
                    m_cal -= load.magnitude * (x**2) / 2
                elif load.type == 'POINT':
                    if x > load.location:
                        v_curr -= load.magnitude
                        m_cal -= load.magnitude * (x - load.location)
            
            x_coords.append(current_x + x)
            shear_vals.append(v_curr)
            moment_vals.append(m_cal)
            
        current_x += span.length
        
    return x_coords, shear_vals, moment_vals
