"""Dimensionnement du pendule inverse - modele nominal + placement de poles.
Toutes les valeurs d'entree sont justifiees dans 01-requirements.md (hypotheses)."""
import numpy as np
from numpy.linalg import matrix_rank

g = 9.81
# --- Geometrie / masse (hypotheses A-xx, a mesurer) ---
H = 0.350          # hauteur totale (chassis-dimensions.md)
r = 0.045          # rayon roue (90 mm de diametre)

# --- Budget de masse (hypotheses, a peser) ---
parts = [  # nom, masse kg, hauteur du centre de gravite m
    ("roues 2x50 g",            0.100, 0.000),
    ("moteurs 2x200 g",         0.400, 0.000),   # au niveau de l'axe
    ("structure 4 tiges",       0.300, 0.175),
    ("electronique DK+shield",  0.250, 0.220),
    ("batterie NiMH",           0.700, 0.300),
]
M = sum(w for n, w, z in parts if z == 0)                 # base (tourne avec les roues)
pend = [(w, z) for n, w, z in parts if z > 0]
m = sum(w for w, z in pend)
L = sum(w * z for w, z in pend) / m                        # CoM du corps au-dessus de l'axe
Jp = sum(w * z**2 for w, z in pend)                        # moment d'inertie / axe
print(f"masse totale = {M+m:.2f} kg | base M = {M:.2f} kg | corps m = {m:.2f} kg")
print(f"CoM corps L = {L*1000:.0f} mm au-dessus de l'axe | Jp = {Jp:.4f} kg.m2")
for n, w, z in parts:
    print(f"   {n:<24} {w:5.3f} kg  z={z*1000:5.1f} mm  m*z={w*z:6.3f}")

# --- Moteur (Pololu 1443) ---
CPR = 1856                 # counts/tour en sortie (64 * 29)
circ = 2 * np.pi * r       # m/tour
counts_per_m = CPR / circ
# mesure: 75.6 counts / 10 ms a duty 1.0  -> voir deadzone-campaign
vmax_meas = 75.6 * 100 / counts_per_m   # m/s
u_dz = 0.28
K_v = vmax_meas / (1 - u_dz)            # (m/s) par unite de duty

print(f"circonference roue      = {circ*1000:.2f} mm")
print(f"counts par metre        = {counts_per_m:.1f} counts/m")
print(f"vitesse max mesuree     = {vmax_meas:.3f} m/s ({vmax_meas*3.6:.2f} km/h)")
print(f"zone morte              = {u_dz:.2f}")
print(f"gain moteur K_v         = {K_v:.3f} (m/s)/duty")
print(f"pulsation pendule w0    = {np.sqrt(g/L):.3f} rad/s (T={2*np.pi/np.sqrt(g/L):.2f} s)")

# --- Modele linearise etat x = [theta, theta_dot, x, x_dot] ---
# (M+m) xdd + m L thdd = F ;  m L xdd + (Jp+m L^2) thdd = m g L th
A_m = np.array([[M + m, m * L],
                [m * L, Jp + m * L**2]])
# F = tau/r  (force au sol), entree u = F
# resoudre xdd, thdd en fonction de (th, F)
Minv = np.linalg.inv(A_m)
# xdd = Minv[0,1]*m*g*L*th + Minv[0,0]*F
# thdd = Minv[1,1]*m*g*L*th + Minv[1,0]*F
A = np.array([[0, 1, 0, 0],
              [Minv[1, 1] * m * g * L, 0, 0, 0],
              [0, 0, 0, 1],
              [Minv[0, 1] * m * g * L, 0, 0, 0]])
B = np.array([[0], [Minv[1, 0]], [0], [Minv[0, 0]]])

print("\nA =\n", np.array2string(A, precision=3))
print("B =", np.array2string(B.ravel(), precision=4))
print("rank controllabilite =", matrix_rank(np.hstack([B, A@B, A@A@B, A@A@A@B])))
print("poles boucle ouverte =", np.round(np.linalg.eigvals(A), 3))

# --- Placement de poles : on veut un systeme rapide et bien amorti ---
# paire pendule (lent) + paire translation (rapide)
p_des = np.array([-3.0 + 1.5j, -3.0 - 1.5j, -8.0 + 2.0j, -8.0 - 2.0j])
# Ackermann pour systeme mono-entree
def ackermann(A, B, poles):
    n = A.shape[0]
    coeff = np.poly(poles)            # s^n + a1 s^(n-1) + ...
    # phi(A) = A^n + a1 A^(n-1) + ... + an I
    phi = np.linalg.matrix_power(A, n)
    for i in range(1, n + 1):
        phi = phi + coeff[i] * np.linalg.matrix_power(A, n - i)
    ctrb = B.copy()
    for i in range(1, n):
        ctrb = np.hstack([ctrb, np.linalg.matrix_power(A, i) @ B])
    e_n = np.zeros((1, n)); e_n[0, -1] = 1
    K = e_n @ np.linalg.inv(ctrb) @ phi
    return K.ravel()

K = ackermann(A, B, p_des)
print("\ngains K (u = F = -K x)  [theta, theta_dot, x, x_dot] =", np.round(K, 2))

# conversion en commande de vitesse (le firmware boucle sur la vitesse)
# F = Kt/r * u_duty => u_duty = F * r / Kt  ... on exprime plutot en m/s
print("\n-- interpretation --")
print(f"couple necessaire pour 1 m/s^2 sur {M+m:.1f} kg : {(M+m)*1.0*r:.3f} N.m (2 moteurs)")
print(f"force max avant glissement (mu=0.7) : {0.7*(M+m)*g:.1f} N")
print(f"force max a 2 A/moteur (0.157 N.m/A) : {2*2*0.157/r:.1f} N")
print(f"courant pour tenir 5 deg : ~{m*g*np.sin(np.deg2rad(5))*L/(2*0.157):.2f} A/moteur")
