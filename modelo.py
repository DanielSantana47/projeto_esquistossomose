"""Modelo compartimental determinístico SEIS-SEI para S. mansoni.

Estados adimensionais: S_h, E_h, I_h, S_m, E_m, I_m, C_h.
As duas populações são normalizadas a 1. C_h acumula episódios novos
de infecção humana por habitante; pode ultrapassar 1 por reinfecção.
Não utiliza dados observacionais; parâmetros de simulação educacional.
"""
from dataclasses import dataclass, replace, asdict
import numpy as np
from scipy.integrate import solve_ivp


@dataclass(frozen=True)
class Parametros:
    beta_h: float = 0.004       # caramujo infeccioso -> humano (dia^-1)
    beta_m: float = 0.009       # humano infeccioso -> caramujo (dia^-1)
    sigma_h: float = 1 / 45    # progressão humana (dia^-1)
    sigma_m: float = 1 / 42    # progressão de caramujos (dia^-1)
    gamma: float = 1 / 1095    # remoção efetiva basal humana (dia^-1)
    mu_m: float = 1 / 120      # renovação dos caramujos (dia^-1)
    tau: float = 0.0            # remoção adicional por tratamento (dia^-1)
    saneamento: float = 0.0     # redução relativa humano -> caramujo
    agua_segura: float = 0.0    # redução relativa caramujo -> humano

    def __post_init__(self):
        for nome, v in asdict(self).items():
            if not np.isfinite(v):
                raise ValueError(f"{nome}: valor não finito")
        if min(self.beta_h, self.beta_m, self.tau) < 0:
            raise ValueError("Taxas de transmissão e tratamento devem ser não negativas.")
        if min(self.sigma_h, self.sigma_m, self.gamma, self.mu_m) <= 0:
            raise ValueError("Taxas de progressão, remoção e renovação devem ser positivas.")
        if not (0 <= self.saneamento <= 1 and 0 <= self.agua_segura <= 1):
            raise ValueError("Reduções relativas devem estar em [0, 1].")


BASE = Parametros()
INICIAL = (0.88, 0.02, 0.10, 0.95, 0.02, 0.03, 0.0)
CENARIOS = {
    "Referência": BASE,
    "Tratamento": replace(BASE, tau=0.0015),
    "Água e saneamento": replace(BASE, saneamento=0.45, agua_segura=0.35),
    "Combinado": replace(BASE, tau=0.0015, saneamento=0.45, agua_segura=0.35),
}


def taxas_efetivas(p):
    return p.beta_h * (1 - p.agua_segura), p.beta_m * (1 - p.saneamento), p.gamma + p.tau


def derivadas(t, y, p):
    """Lado direito das EDOs, sem recortes artificiais dos estados."""
    sh, eh, ih, sm, em, im, _ = y
    bh, bm, g = taxas_efetivas(p)
    fh = bh * im * sh
    fm = bm * ih * sm
    return np.array([
        -fh + g * ih,
        fh - p.sigma_h * eh,
        p.sigma_h * eh - g * ih,
        p.mu_m * (1 - sm) - fm,
        fm - (p.sigma_m + p.mu_m) * em,
        p.sigma_m * em - p.mu_m * im,
        fh,
    ])


def reproducao(p):
    """Raio espectral da matriz de próxima geração no equilíbrio livre."""
    bh, bm, g = taxas_efetivas(p)
    return float(np.sqrt(bh * bm * p.sigma_m / (g * p.mu_m * (p.sigma_m + p.mu_m))))


def matriz_proxima_geracao(p):
    """Matriz F V^-1, ordem E_h, I_h, E_m, I_m; usada na verificação."""
    bh, bm, g = taxas_efetivas(p)
    F = np.array([[0, 0, 0, bh], [0, 0, 0, 0],
                  [0, bm, 0, 0], [0, 0, 0, 0]], dtype=float)
    V = np.array([[p.sigma_h, 0, 0, 0],
                  [-p.sigma_h, g, 0, 0],
                  [0, 0, p.sigma_m + p.mu_m, 0],
                  [0, 0, -p.sigma_m, p.mu_m]], dtype=float)
    return np.linalg.solve(V.T, F.T).T


def simular(p=BASE, dias=1825, inicial=INICIAL, rtol=1e-8, atol=1e-10):
    """Integra via RK45 adaptativo; registra resultados a cada dia."""
    if not isinstance(dias, int) or dias < 1:
        raise ValueError("dias deve ser um inteiro positivo")
    y = np.asarray(inicial, dtype=float)
    if y.shape != (7,) or not np.isfinite(y).all() or (y < 0).any():
        raise ValueError("Estado inicial deve ter sete componentes finitas não negativas.")
    if not np.isclose(y[:3].sum(), 1, rtol=0, atol=1e-12) or not np.isclose(y[3:6].sum(), 1, rtol=0, atol=1e-12):
        raise ValueError("Cada população inicial deve somar 1.")
    sol = solve_ivp(derivadas, (0, dias), y, args=(p,), method="RK45",
                    t_eval=np.arange(dias + 1), rtol=rtol, atol=atol)
    if not sol.success:
        raise RuntimeError(sol.message)
    if sol.y.min() < -1e-8:
        raise RuntimeError("Estado negativo além da tolerância.")
    if max(np.max(abs(sol.y[:3].sum(axis=0)-1)), np.max(abs(sol.y[3:6].sum(axis=0)-1))) > 1e-8:
        raise RuntimeError("Falha de conservação numérica.")
    return sol.t, sol.y
