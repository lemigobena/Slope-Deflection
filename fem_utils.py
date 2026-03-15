def calculate_fem(L, load_type, magnitude, location=None):
    fem_ab = 0
    fem_ba = 0
    if load_type == 'UDL':
        w = magnitude
        fem_ab = -w * L**2 / 12
        fem_ba = w * L**2 / 12
    elif load_type == 'POINT':
        P = magnitude
        a = location
        b = L - a
        fem_ab = -P * a * b**2 / L**2
        fem_ba = P * a**2 * b / L**2
    return fem_ab, fem_ba
