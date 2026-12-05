"""Two-stage stochastic CVaR-MILP (Rockafellar-Uryasev).
Stage 1 (here-and-now): origin/contract/vessel/port selection (binaries z, shares y).
Stage 2 (scenarios): freight and waiting-time realisations -> cost per scenario.
  min  E[TLC] + lambda * CVaR_alpha(TLC)
  s.t. sum y = 1 (demand), y_i <= z_i, y_i >= min_share z_i, sum z <= max_sources, u_s >= sum_i c_is y_i - eta, u_s >= 0
Backends: PuLP + HiGHS when installed; otherwise scipy.optimize.milp (also HiGHS). `solver` reports which one ran."""
import numpy as np

def cvar(costs, probs, alpha):
    c, p = np.asarray(costs, float), np.asarray(probs, float)
    return float(min(e + (p * np.maximum(c - e, 0)).sum() / (1 - alpha) for e in c))

def objective(costs, probs, alpha, lam):
    return float(np.dot(probs, costs) + lam * cvar(costs, probs, alpha))

def solve(C, probs, alpha=0.9, lam=0.5, max_sources=1, min_share=0.2):
    """C: (n_strategies, n_scenarios) cost per tonne. Returns dict(shares, objective, eta, solver)."""
    C = np.asarray(C, float); n, S = C.shape; probs = np.asarray(probs, float)
    if n == 0: raise ValueError("No feasible strategy")
    try:
        import pulp
        return _pulp(pulp, C, probs, alpha, lam, max_sources, min_share)
    except ImportError:
        return _scipy(C, probs, alpha, lam, max_sources, min_share)

def _pulp(pulp, C, probs, alpha, lam, K, ms):
    n, S = C.shape; m = pulp.LpProblem("cvar_milp", pulp.LpMinimize)
    z = [pulp.LpVariable(f"z{i}", cat="Binary") for i in range(n)]
    y = [pulp.LpVariable(f"y{i}", 0, 1) for i in range(n)]
    eta = pulp.LpVariable("eta"); u = [pulp.LpVariable(f"u{s}", 0) for s in range(S)]
    m += pulp.lpSum(probs[s] * pulp.lpSum(C[i, s] * y[i] for i in range(n)) for s in range(S)) + lam * (eta + pulp.lpSum(probs[s] * u[s] for s in range(S)) / (1 - alpha))
    m += pulp.lpSum(y) == 1
    m += pulp.lpSum(z) <= K
    for i in range(n): m += y[i] <= z[i]; m += y[i] >= ms * z[i]
    for s in range(S): m += u[s] >= pulp.lpSum(C[i, s] * y[i] for i in range(n)) - eta
    solver = pulp.HiGHS(msg=False) if hasattr(pulp, "HiGHS") and pulp.HiGHS().available() else pulp.PULP_CBC_CMD(msg=False)
    m.solve(solver)
    if pulp.LpStatus[m.status] != "Optimal": raise RuntimeError(f"MILP status {pulp.LpStatus[m.status]}")
    return dict(shares=np.array([v.value() or 0 for v in y]), objective=pulp.value(m.objective), eta=eta.value(), solver=f"PuLP + {type(solver).__name__}")

def _scipy(C, probs, alpha, lam, K, ms):
    from scipy.optimize import milp, LinearConstraint, Bounds
    n, S = C.shape; N = 2 * n + 1 + S; c = np.zeros(N)
    c[n:2 * n] = C @ probs; c[2 * n] = lam; c[2 * n + 1:] = lam * probs / (1 - alpha)
    A, lo, hi = [], [], []
    def row(d, l, h):
        r = np.zeros(N)
        for k, v in d.items(): r[k] = v
        A.append(r); lo.append(l); hi.append(h)
    row({n + i: 1 for i in range(n)}, 1, 1); row({i: 1 for i in range(n)}, -np.inf, K)
    for i in range(n): row({n + i: 1, i: -1}, -np.inf, 0); row({n + i: -1, i: ms}, -np.inf, 0)
    for s in range(S):
        d = {n + i: C[i, s] for i in range(n)}; d[2 * n] = -1; d[2 * n + 1 + s] = -1; row(d, -np.inf, 0)
    integ = np.r_[np.ones(n), np.zeros(n + 1 + S)]
    lb = np.r_[np.zeros(2 * n), -np.inf, np.zeros(S)]; ub = np.r_[np.ones(2 * n), np.inf, np.full(S, np.inf)]
    r = milp(c, constraints=LinearConstraint(np.array(A), lo, hi), integrality=integ, bounds=Bounds(lb, ub))
    if not r.success: raise RuntimeError(r.message)
    return dict(shares=r.x[n:2 * n], objective=float(r.fun), eta=float(r.x[2 * n]), solver="scipy.optimize.milp (HiGHS)")
