"""Vessel-port compatibility. A pairing is allowed ONLY if every needed dimension is known and within limits."""

def compatibility(vessel, port):
    """Returns (status, reason). status in {'ok','lightering','blocked'}."""
    need = [("draft_m", "max_draft_m"), ("loa_m", "max_loa_m"), ("beam_m", "max_beam_m")]
    for v, p in need:
        if vessel.get(v) is None or port.get(p) is None:
            return "blocked", f"missing data: {v if vessel.get(v) is None else p} (not assumed compatible)"
    if vessel["loa_m"] > port["max_loa_m"]: return "blocked", "LOA exceeds port limit"
    if vessel["beam_m"] > port["max_beam_m"]: return "blocked", "beam exceeds port limit"
    if vessel["draft_m"] > port["max_draft_m"]:
        if port.get("lightering_available") and port.get("lightering_usd_per_t") is not None:
            return "lightering", "draft exceeds limit; lightering / two-port discharge required"
        return "blocked", "draft exceeds port limit and lightering is not available"
    return "ok", "within port limits"
