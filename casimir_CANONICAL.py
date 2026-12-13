"""Canonical Casimir-Lifshitz pressure solver (parallel plates, SI units).

Computes attractive Casimir-Lifshitz pressure P(a, T) between two identical
semi-infinite parallel plates separated by vacuum gap `a` at temperature `T`:

    P(a, T) = (k_B T / (pi a^3)) * sum'_{l=0}^inf int_{s_l}^inf du * u^2 *
              [ r_TM^2 * e^{-2u} / (1 - r_TM^2 * e^{-2u})
              + r_TE^2 * e^{-2u} / (1 - r_TE^2 * e^{-2u}) ]

where s_l = xi_l * a / c, xi_l = 2*pi*l*k_B*T/hbar, u = sqrt((k_perp*a)^2 + s_l^2),
k_a = sqrt(u^2 + (eps(i*xi_l) - 1)*s_l^2), prime denotes 1/2 weight on l = 0,
and r_TM = (eps*u - k_a)/(eps*u + k_a), r_TE = (u - k_a)/(u + k_a).

Verified against:
  1. Zero-T / Low-T PEC analytic limit: P_0 = pi^2*hbar*c/(240*a^4)
     and Mehra thermal correction +pi^2*(k_B*T)^4 / (45*(hbar*c)^3).
  2. High-T classical limits:
     PEC:   P_cl = zeta(3)*k_B*T / (4*pi*a^3)
     Drude: P_cl = zeta(3)*k_B*T / (8*pi*a^3)
  3. Independent coordinate integration (p = k_perp*a vs u = q_l*a).
  4. Numerical derivative of Lifshitz free energy: P = -dF/da.
"""
import numpy as np
from scipy import integrate, special

HBAR = 1.054571817e-34
C = 2.99792458e8
KB = 1.380649e-23
EV = 1.602176634e-19
ZETA3 = float(special.zeta(3))
IDEAL_COEFF = np.pi**2 * HBAR * C / 240.0

# Standard Gold (Au) Drude/plasma parameters (e.g., Klimchitskaya/Mostepanenko/Decca)
WP_AU = 9.0 * EV / HBAR
GAMMA_AU = 0.035 * EV / HBAR


def eps_plasma(xi, wp=WP_AU):
    return 1.0 + (wp / xi) ** 2


def eps_drude(xi, wp=WP_AU, gamma=GAMMA_AU):
    return 1.0 + wp**2 / (xi * (xi + gamma))


def _bose_ref(r2, u):
    """Overflow-free evaluation of r^2 / (exp(2u) - r^2) = r^2*exp(-2u)/(1 - r^2*exp(-2u))."""
    if r2 <= 0.0 or 2.0 * u > 700.0:
        return 0.0
    x = r2 * np.exp(-2.0 * u)
    if x == 0.0 or x >= 1.0:
        return 0.0
    return x / (1.0 - x)


def pressure_u(a, T, model, umax=45.0, wp=WP_AU, gamma=GAMMA_AU):
    """Lifshitz attractive pressure P(a, T) [Pa] in u = q_l * a coordinates."""
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(umax / s1)) + 10

    # l = 0 term (primed sum weight 1/2)
    if model == "pec":
        v0 = 0.5 * ZETA3  # 2 * int_0^inf u^2 / (e^{2u}-1) du = 2 * zeta(3)/4
    elif model == "drude":
        v0 = 0.25 * ZETA3  # TM only (r_TE(0) = 0)
    elif model == "plasma":
        sp = wp * a / C

        def integ0_te(u):
            ka = np.sqrt(u * u + sp * sp)
            rte = (u - ka) / (u + ka)
            return u * u * _bose_ref(rte * rte, u)

        v0_te, _ = integrate.quad(integ0_te, 0.0, umax, epsabs=0.0, epsrel=1e-13, limit=300)
        v0 = 0.25 * ZETA3 + v0_te
    else:
        raise ValueError(f"Unknown model: {model}")

    total = 0.5 * v0

    # l >= 1 terms
    for l in range(1, lmax + 1):
        s = l * s1
        if 2.0 * s > 700.0:
            break
        if model == "pec":
            def integ(u):
                return 2.0 * u * u * _bose_ref(1.0, u)
        else:
            xi = l * xi1
            e = eps_plasma(xi, wp) if model == "plasma" else eps_drude(xi, wp, gamma)
            em1_s2 = (e - 1.0) * s * s

            def integ(u, e=e, em1_s2=em1_s2):
                ka = np.sqrt(u * u + em1_s2)
                rtm = (e * u - ka) / (e * u + ka)
                rte = (u - ka) / (u + ka)
                return u * u * (_bose_ref(rtm * rtm, u) + _bose_ref(rte * rte, u))

        v, _ = integrate.quad(integ, s, umax, epsabs=0.0, epsrel=1e-13, limit=300)
        total += v

    return (kT / np.pi) * total / a**3


def pressure_p(a, T, model, pmax=45.0, wp=WP_AU, gamma=GAMMA_AU):
    """Independent differential check in p = k_perp * a coordinates."""
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(pmax / s1)) + 10

    if model == "pec":
        v0, _ = integrate.quad(lambda p: 2.0 * p * p * _bose_ref(1.0, p), 0.0, pmax, epsabs=0.0, epsrel=1e-13, limit=300)
    elif model == "drude":
        v0, _ = integrate.quad(lambda p: p * p * _bose_ref(1.0, p), 0.0, pmax, epsabs=0.0, epsrel=1e-13, limit=300)
    elif model == "plasma":
        sp = wp * a / C

        def integ0_p(p):
            ka = np.sqrt(p * p + sp * sp)
            rte = (p - ka) / (p + ka)
            return p * p * (_bose_ref(1.0, p) + _bose_ref(rte * rte, p))

        v0, _ = integrate.quad(integ0_p, 0.0, pmax, epsabs=0.0, epsrel=1e-13, limit=300)
    else:
        raise ValueError(f"Unknown model: {model}")

    total = 0.5 * v0
    for l in range(1, lmax + 1):
        s = l * s1
        if 2.0 * s > 700.0:
            break
        if model == "pec":
            def integ(p, s=s):
                qa = np.sqrt(p * p + s * s)
                return 2.0 * p * qa * _bose_ref(1.0, qa)
        else:
            xi = l * xi1
            e = eps_plasma(xi, wp) if model == "plasma" else eps_drude(xi, wp, gamma)
            es2 = e * s * s

            def integ(p, s=s, e=e, es2=es2):
                qa = np.sqrt(p * p + s * s)
                ka = np.sqrt(p * p + es2)
                rtm = (e * qa - ka) / (e * qa + ka)
                rte = (qa - ka) / (qa + ka)
                return p * qa * (_bose_ref(rtm * rtm, qa) + _bose_ref(rte * rte, qa))

        v, _ = integrate.quad(integ, 0.0, pmax, epsabs=0.0, epsrel=1e-13, limit=300)
        total += v

    return (kT / np.pi) * total / a**3


def free_energy_u(a, T, model, umax=45.0, wp=WP_AU, gamma=GAMMA_AU):
    """Lifshitz free energy per unit area F(a, T) [J/m^2] (negative = attractive)."""
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(umax / s1)) + 10

    def _log1m(r2, u):
        if r2 <= 0.0 or 2.0 * u > 700.0:
            return 0.0
        return np.log1p(-r2 * np.exp(-2.0 * u))

    if model == "pec":
        v0 = -0.5 * ZETA3  # 2 * int_0^inf u * ln(1 - e^{-2u}) du = -zeta(3)/2
    elif model == "drude":
        v0 = -0.25 * ZETA3
    elif model == "plasma":
        sp = wp * a / C

        def integ0_te(u):
            ka = np.sqrt(u * u + sp * sp)
            rte = (u - ka) / (u + ka)
            return u * _log1m(rte * rte, u)

        v0_te, _ = integrate.quad(integ0_te, 0.0, umax, epsabs=0.0, epsrel=1e-13, limit=300)
        v0 = -0.25 * ZETA3 + v0_te
    else:
        raise ValueError(f"Unknown model: {model}")

    total = 0.5 * v0
    for l in range(1, lmax + 1):
        s = l * s1
        if 2.0 * s > 700.0:
            break
        if model == "pec":
            def integ(u):
                return 2.0 * u * _log1m(1.0, u)
        else:
            xi = l * xi1
            e = eps_plasma(xi, wp) if model == "plasma" else eps_drude(xi, wp, gamma)
            em1_s2 = (e - 1.0) * s * s

            def integ(u, e=e, em1_s2=em1_s2):
                ka = np.sqrt(u * u + em1_s2)
                rtm = (e * u - ka) / (e * u + ka)
                rte = (u - ka) / (u + ka)
                return u * (_log1m(rtm * rtm, u) + _log1m(rte * rte, u))

        v, _ = integrate.quad(integ, s, umax, epsabs=0.0, epsrel=1e-13, limit=300)
        total += v

    return (kT / (2.0 * np.pi)) * total / a**2


def run_verification():
    print("=== 1. PEC LOW-T CONTROLS (FULL repr) ===")
    for T in [3.0, 30.0, 300.0]:
        a = 100e-9
        Pu = pressure_u(a, T, "pec")
        Pp = pressure_p(a, T, "pec")
        P0 = IDEAL_COEFF / a**4
        P_mehra = P0 + (np.pi**2 * (KB * T) ** 4) / (45.0 * (HBAR * C) ** 3)
        rel_mehra = abs(Pu - P_mehra) / P_mehra
        rel_up = abs(Pu - Pp) / Pu
        print(f"  T={T:5.1f}K a=100nm: P/P0={Pu/P0!r}  P/P_mehra={Pu/P_mehra!r}  |Pu-Pp|/Pu={rel_up:.2e}")
        assert rel_mehra < 1e-12, f"Mehra control failed: {rel_mehra}"
        assert rel_up < 1e-12, f"u-vs-p failed: {rel_up}"

    print("\n=== 2. HIGH-T CLASSICAL CONTROLS (T=300K, a=50um) ===")
    a_big = 50e-6
    T = 300.0
    P_cl_pec = ZETA3 * KB * T / (4.0 * np.pi * a_big**3)
    P_cl_drude = ZETA3 * KB * T / (8.0 * np.pi * a_big**3)
    r_pec = pressure_u(a_big, T, "pec") / P_cl_pec
    r_drude = pressure_u(a_big, T, "drude") / P_cl_drude
    print(f"  PEC   / [zeta(3)kT/(4*pi*a^3)] = {r_pec!r}")
    print(f"  Drude / [zeta(3)kT/(8*pi*a^3)] = {r_drude!r}")
    assert abs(r_pec - 1.0) < 1e-12
    assert abs(r_drude - 1.0) < 1e-12

    print("\n=== 3. FREE-ENERGY DERIVATIVE CHECK: |P| == +dF/da (F < 0 attractive, T=300K, a=500nm) ===")
    a_chk = 500e-9
    da = 1e-12
    for model in ["pec", "plasma", "drude"]:
        P_direct = pressure_u(a_chk, 300.0, model)
        P_fd = (free_energy_u(a_chk + da, 300.0, model) - free_energy_u(a_chk - da, 300.0, model)) / (2.0 * da)
        rel = abs(P_direct - P_fd) / P_direct
        print(f"  {model:6s}: |P|={P_direct!r}  +dF/da={P_fd!r}  rel={rel:.2e}")
        assert rel < 1e-8, f"dF/da check failed for {model}: {rel}"

    print("\n=== 4. GOLD (Au, wp=9.0 eV, gamma=0.035 eV, T=300 K) ===")
    print(f"{'a(nm)':>6} | {'P_plasma(Pa)':>14} | {'P_drude(Pa)':>14} | {'P_PEC(Pa)':>14} | {'(Pp-Pd)/Pp':>10} | {'u-vs-p':>9}")
    print("-" * 80)
    for a_nm in [100, 300, 500, 1000, 2000, 5000]:
        a = a_nm * 1e-9
        Pp_u = pressure_u(a, 300.0, "plasma")
        Pd_u = pressure_u(a, 300.0, "drude")
        Ppec = pressure_u(a, 300.0, "pec")
        Pp_p = pressure_p(a, 300.0, "plasma")
        Pd_p = pressure_p(a, 300.0, "drude")
        diff_pct = 100.0 * (Pp_u - Pd_u) / Pp_u
        rel_up = max(abs(Pp_u - Pp_p) / Pp_u, abs(Pd_u - Pd_p) / Pd_u)
        assert rel_up < 1e-12
        print(f"{a_nm:>6} | {Pp_u:>14.7e} | {Pd_u:>14.7e} | {Ppec:>14.7e} | {diff_pct:>9.4f}% | {rel_up:>9.2e}")

    print("\nALL CONTROLS PASSED.")


if __name__ == "__main__":
    run_verification()
