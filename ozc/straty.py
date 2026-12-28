"""Wzory na straty ciepła (PN-EN 12831:2006) — jedno miejsce dla kalkulatora i dla kontroli projektów Purmo."""
from __future__ import annotations

FG1 = 1.45              # wpływ rocznych wahań temperatury zewnętrznej (PN-EN 12831, zał. D)
CIEPLO_POWIETRZA = 0.34  # ρ·c_p powietrza [Wh/m³K]


def strata_przenikania(A: float, U: float, dT: float, b: float = 1.0) -> float:
    """Φ = A · U · b · (θint − θe) [W]."""
    return A * U * b * dT


def strata_gruntu(A: float, U_equiv: float, theta_int: float, theta_me: float, G_w: float = 1.0,
                  fg1: float = FG1) -> float:
    """Φ = fg1 · fg2 · A · U_equiv · G_w · (θint − θe); fg2 skraca się do różnicy względem średniej rocznej [W]."""
    return fg1 * A * U_equiv * G_w * (theta_int - theta_me)


def strata_wentylacji(strumien: float, dT: float) -> float:
    """Φ = 0,34 · V̇ · (θint − θe) [W], V̇ w m³/h."""
    return CIEPLO_POWIETRZA * strumien * dT
