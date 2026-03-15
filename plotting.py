import matplotlib.pyplot as plt

def plot_diagrams(x, v, m):
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
    ax1.plot(x, v, label='Shear Force')
    ax1.set_ylabel('Shear (kN)')
    ax1.grid(True)
    ax1.legend()
    
    ax2.plot(x, m, label='Bending Moment', color='orange')
    ax2.set_ylabel('Moment (kNm)')
    ax2.set_xlabel('Position (m)')
    ax2.grid(True)
    ax2.legend()
    
    plt.show()
