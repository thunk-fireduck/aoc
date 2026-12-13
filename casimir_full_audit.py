"""Complete forensic audit of Casimir/Lifshitz calculation (Task 771).

1. Runs the exact unmodified logic of aoc2026/casimir_CANONICAL.py at full repr precision.
2. Verifies the exact analytic identity 15*zeta(3)/pi^3, 30*zeta(3)/pi^3, 60*zeta(3)/pi^3
   vs the mistaken guess sqrt(2)*pi^2/6.
3. Implements the exact, bug-free Lifshitz formula (in both p-coordinates and u-coordinates
   as an independent differential check) and verifies:
   - Control A: T -> 0 PEC limit = 1.000000000000 * pi^2*hbar*c/(240*a^4)
   - Control B: Low-T finite-temperature thermal correction = +pi^2*(kT)^4 / (45*(hbar*c)^3)
   - Control C: High-T classical PEC limit = zeta(3)*kT / (4*pi*a^3)
   - Control D: High-T classical Drude limit = zeta(3)*kT / (8*pi*a^3) (exactly 1/2 of PEC)
4. Recomputes Gold (Au, wp=9.0 eV, gamma=0.035 eV, T=300 K) plasma-vs-Drude pressures
   and fractional differences across a = 100..5000 nm, comparing buggy vs corrected!
"""
import numpy as np
from scipy import integrate, special

HBAR = 1.054571817e-34
C = 2.99792458e8
KB = 1.380649e-23
EV = 1.602176634e-19
ZETA3 = special.zeta(3)
IDEAL_COEFF = np.pi**2 * HBAR * C / 240.0

WP_AU = 9.0 * EV / HBAR
GAMMA_AU = 0.035 * EV / HBAR


def eps_plasma(xi):
    return 1.0 + WP_AU**2 / xi**2


def eps_drude(xi):
    return 1.0 + WP_AU**2 / (xi * (xi + GAMMA_AU))


def eps_pec(xi):
    return np.inf


# ---------- 1. EXACT BUGGY CODE FROM casimir_CANONICAL.py ----------
def pressure_buggy_canonical(a, T, model, pmax=200.0):
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(pmax / s1)) + 10
    total = 0.0
    if model == "plasma":
        sk = WP_AU * a / C
        v0, _ = integrate.quad(
            lambda p: p * (
                1.0 / np.expm1(2.0 * p)
                + 1.0 / (np.expm1(2.0 * p) / ((p - np.sqrt(p**2 + sk**2)) / (p + np.sqrt(p**2 + sk**2)))**2)
            ),
            1e-12, pmax, limit=300,
        )
        total += 0.5 * v0
    else:
        v0, _ = integrate.quad(lambda p: p / np.expm1(2.0 * p), 1e-12, pmax, limit=300)
        total += 0.5 * v0

    epsfun = {"plasma": eps_plasma, "drude": eps_drude, "pec": lambda xi: 1e300}[model]
    for l in range(1, lmax + 1):
        s = l * s1
        e = epsfun(l * xi1)

        def integ(p, s=s, e=e):
            qa = np.sqrt(p**2 + s**2)
            if 2.0 * qa > 700.0:
                return 0.0
            ka = np.sqrt(p**2 + e * s**2)
            rtm = (e * qa - ka) / (e * qa + ka)
            rte = (qa - ka) / (qa + ka)
            ttm = 1.0 / (np.exp(2.0 * qa) / rtm**2 - 1.0)
            tte = 1.0 / (np.exp(2.0 * qa) / rte**2 - 1.0) if rte > 0 else 0.0  # BUG: rte < 0 always!
            return qa * (ttm + tte)  # BUG: missing p Jacobian!

        v, _ = integrate.quad(integ, 1e-12, pmax, limit=300)
        total += v
    return (kT / np.pi) * total / a**3


# ---------- 2. EXACT CORRECTED LIFSHITZ FORMULA (u-coords & p-coords) ----------
def _term_stable(r2, qa):
    """Computes r^2 / (exp(2*qa) - r^2) = r^2*exp(-2*qa) / (1 - r^2*exp(-2*qa)) without overflow."""
    if r2 <= 0.0 or 2.0 * qa > 700.0:
        return 0.0
    x = r2 * np.exp(-2.0 * qa)
    if x == 0.0:
        return 0.0
    if x > 0.9999999999999999:
        return 0.0
    return x / (1.0 - x)


def pressure_lifshitz_u(a, T, model, umax=40.0):
    """Exact Lifshitz pressure via u = q_l * a = sqrt(p^2 + s_l^2).
    Jacobian: p * q_l*a * dp = u^2 * du, integral from s_l to inf.
    P(a,T) = (kT / (pi * a^3)) * sum'_{l>=0} int_{s_l}^inf du * u^2 * [r_TM^2/(e^{2u}-r_TM^2) + r_TE^2/(e^{2u}-r_TE^2)].
    """
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(umax / s1)) + 10

    total = 0.0
    # l = 0 term (primed sum weight 1/2)
    if model == "pec":
        # r_TM^2 = 1, r_TE^2 = 1 -> 2 * int_0^inf u^2/(e^{2u}-1) du = zeta(3)/2
        v0 = 0.5 * ZETA3
    elif model == "drude":
        # r_TM^2 = 1, r_TE^2 = 0 -> int_0^inf u^2/(e^{2u}-1) du = zeta(3)/4
        v0 = 0.25 * ZETA3
    elif model == "plasma":
        # r_TM(0) = 1, r_TE(0) = (u - sqrt(u^2 + sp^2)) / (u + sqrt(u^2 + sp^2))
        sp = WP_AU * a / C

        def integ0_te(u):
            ka = np.sqrt(u * u + sp * sp)
            rte = (u - ka) / (u + ka)
            return u * u * _term_stable(rte * rte, u)

        v0_te, _ = integrate.quad(integ0_te, 0.0, umax, epsabs=1e-13, epsrel=1e-12, limit=300)
        v0 = 0.25 * ZETA3 + v0_te
    else:
        raise ValueError(model)
    total += 0.5 * v0

    # l >= 1 terms
    for l in range(1, lmax + 1):
        s = l * s1
        if 2.0 * s > 700.0:
            break
        if model == "pec":
            def integ_u(u):
                return 2.0 * u * u * _term_stable(1.0, u)
        else:
            xi = l * xi1
            e = eps_plasma(xi) if model == "plasma" else eps_drude(xi)
            em1_s2 = (e - 1.0) * s * s

            def integ_u(u, e=e, em1_s2=em1_s2):
                ka = np.sqrt(u * u + em1_s2)
                rtm = (e * u - ka) / (e * u + ka)
                rte = (u - ka) / (u + ka)
                return u * u * (_term_stable(rtm * rtm, u) + _term_stable(rte * rte, u))

        v, _ = integrate.quad(integ_u, s, umax, epsabs=1e-13, epsrel=1e-12, limit=300)
        total += v

    return (kT / np.pi) * total / a**3


def pressure_lifshitz_p(a, T, model, pmax=40.0):
    """Independent differential check via p = k_perp * a coordinates:
    integrand is p * qa * (ttm + tte) dp from 0 to inf.
    """
    kT = KB * T
    xi1 = 2.0 * np.pi * kT / HBAR
    s1 = xi1 * a / C
    lmax = int(np.ceil(pmax / s1)) + 10

    total = 0.0
    # l = 0: qa = p, p * qa = p^2
    if model == "pec":
        v0, _ = integrate.quad(lambda p: 2.0 * p * p * _term_stable(1.0, p), 0.0, pmax, epsabs=1e-13, epsrel=1e-12, limit=300)
    elif model == "drude":
        v0, _ = integrate.quad(lambda p: p * p * _term_stable(1.0, p), 0.0, pmax, epsabs=1e-13, epsrel=1e-12, limit=300)
    elif model == "plasma":
        sp = WP_AU * a / C
        def integ0_p(p):
            ka = np.sqrt(p * p + sp * sp)
            rte = (p - ka) / (p + ka)
            return p * p * (_term_stable(1.0, p) + _term_stable(rte * rte, p))
        v0, _ = integrate.quad(integ0_p, 0.0, pmax, epsabs=1e-13, epsrel=1e-12, limit=300)
    else:
        raise ValueError(model)
    total += 0.5 * v0

    for l in range(1, lmax + 1):
        s = l * s1
        if 2.0 * s > 700.0:
            break
        if model == "pec":
            def integ_p(p, s=s):
                qa = np.sqrt(p * p + s * s)
                return 2.0 * p * qa * _term_stable(1.0, qa)
        else:
            xi = l * xi1
            e = eps_plasma(xi) if model == "plasma" else eps_drude(xi)
            es2 = e * s * s

            def integ_p(p, s=s, e=e, es2=es2):
                qa = np.sqrt(p * p + s * s)
                ka = np.sqrt(p * p + es2)
                rtm = (e * qa - ka) / (e * qa + ka)
                rte = (qa - ka) / (qa + ka)
                return p * qa * (_term_stable(rtm * rtm, qa) + _term_stable(rte * rte, qa))

        v, _ = integrate.quad(integ_p, 0.0, pmax, epsabs=1e-13, epsrel=1e-12, limit=300)
        total += v

    return (kT / np.pi) * total / a**3


if __name__ == "__main__":
    print("=== 1. ANALYTIC IDENTITY OF THE MYSTERY CONSTANT ===")
    print(f"sqrt(2)*pi^2/6  = {np.sqrt(2)*np.pi**2/6!r}")
    print(f"60*zeta(3)/pi^3 = {60*ZETA3/np.pi**3!r}")
    print(f"30*zeta(3)/pi^3 = {30*ZETA3/np.pi**3!r}")
    print(f"15*zeta(3)/pi^3 = {15*ZETA3/np.pi**3!r}")
    print(f"Relative diff between 60*zeta(3)/pi^3 and sqrt(2)*pi^2/6 = "
          f"{abs(60*ZETA3/np.pi**3 - np.sqrt(2)*np.pi**2/6)/(np.sqrt(2)*np.pi**2/6):.6e}")

    print("\n=== 2. UNMODIFIED casimir_CANONICAL.py PEC OUTPUT (FULL repr) ===")
    for T in [300.0, 30.0]:
        for a_nm in [100, 300]:
            a = a_nm * 1e-9
            P_bug = pressure_buggy_canonical(a, T, "pec", pmax=60.0)
            ratio = P_bug * a**4 / IDEAL_COEFF
            print(f"  T={T:5.1f}K a={a_nm:3d}nm buggy ratio = {ratio!r}  (vs 15*zeta(3)/pi^3 = {15*ZETA3/np.pi**3!r})")

    print("\n=== 3. CORRECTED LIFSHITZ CONTROLS (u-coords & p-coords) ===")
    print("-- Control A & B: Low-T PEC vs pi^2*hbar*c/(240*a^4) + pi^2*(kT)^4/(45*(hbar*c)^3) --")
    for T in [3.0, 30.0, 300.0]:
        a = 100e-9
        Pu = pressure_lifshitz_u(a, T, "pec")
        Pp = pressure_lifshitz_p(a, T, "pec")
        P0 = IDEAL_COEFF / a**4
        P_mehra = P0 + (np.pi**2 * (KB * T)**4) / (45.0 * (HBAR * C)**3)
        print(f"  T={T:5.1f}K a=100nm: Pu/P0={Pu/P0!r}  Pp/P0={Pp/P0!r}  "
              f"|Pu-Pp|/Pu={abs(Pu-Pp)/Pu:.2e}  Pu/P_mehra={Pu/P_mehra!r}")

    print("\n-- Control C & D: High-T Classical Limit (T=300K, a=50um) --")
    a_big = 50e-6
    T = 300.0
    P_cl_pec = ZETA3 * KB * T / (4.0 * np.pi * a_big**3)
    P_cl_drude = ZETA3 * KB * T / (8.0 * np.pi * a_big**3)
    P_num_pec = pressure_lifshitz_u(a_big, T, "pec")
    P_num_drude = pressure_lifshitz_u(a_big, T, "drude")
    P_num_plasma = pressure_lifshitz_u(a_big, T, "plasma")
    print(f"  PEC    @50um: num/analytic = {P_num_pec/P_cl_pec!r}")
    print(f"  Drude  @50um: num/analytic = {P_num_drude/P_cl_drude!r}")
    print(f"  Plasma @50um: num/PEC_cl   = {P_num_plasma/P_cl_pec!r}  (Drude/Plasma = {P_num_drude/P_num_plasma!r})")

    print("\n=== 4. GOLD (Au, 300 K) PLASMA vs DRUDE: BUGGY vs CORRECTED ===")
    print(f"{'a(nm)':>6} | {'P_plasma(Pa)':>13} | {'P_drude(Pa)':>13} | {'P_PEC(Pa)':>13} | "
          f"{'corr diff%':>10} | {'buggy diff%':>11} | {'u vs p rel':>10}")
    print("-" * 92)
    for a_nm in [100, 300, 500, 1000, 2000, 5000]:
        a = a_nm * 1e-9
        Pp_u = pressure_lifshitz_u(a, 300.0, "plasma")
        Pd_u = pressure_lifshitz_u(a, 300.0, "drude")
        Ppec_u = pressure_lifshitz_u(a, 300.0, "pec")
        Pp_p = pressure_lifshitz_p(a, 300.0, "plasma")
        Pd_p = pressure_lifshitz_p(a, 300.0, "drude")
        diff_corr = 100.0 * (Pp_u - Pd_u) / Pp_u
        rel_up = max(abs(Pp_u - Pp_p) / Pp_u, abs(Pd_u - Pd_p) / Pd_u)

        Pp_bug = pressure_buggy_canonical(a, 300.0, "plasma", pmax=60.0)
        Pd_bug = pressure_buggy_canonical(a, 300.0, "drude", pmax=60.0)
        diff_bug = 100.0 * (Pp_bug - Pd_bug) / Pp_bug
        print(f"{a_nm:>6} | {Pp_u:>13.6e} | {Pd_u:>13.6e} | {Ppec_u:>13.6e} | "
              f"{diff_corr:>9.4f}% | {diff_bug:>10.4f}% | {rel_up:>10.2e}")
