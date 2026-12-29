"""Check the two saved views of a Figure 6A or 8A panel before plotting."""

import numpy as np


def check_flux_panel(data, *, by, scale=1.0):
    """Require the selected view and cross-check the other when supplied."""
    routes = ("fekm", "fikm", "fiks", "fike", "feks")
    solutes = ("na", "k", "cl", "gluc")

    def read(keys, columns, required):
        if not required and not any(k in data for k in keys):
            return None
        blocks = []
        for key in keys:
            if key not in data:
                raise ValueError(f"Missing flux field {key}")
            a = np.asarray(data[key])
            if a.shape != (4, len(columns)) or a.dtype.kind not in "fiu":
                raise ValueError(f"Expected four numeric rows of {len(columns)} in {key}")
            with np.errstate(over="ignore"):
                invalid = ~np.isfinite(scale * a)
            if invalid.any():
                row, col = np.argwhere(invalid)[0]
                raise ValueError(f"Nonfinite flux in case {row + 1}, {key}/{columns[col]}")
            blocks.append(a)
        return np.stack(blocks, axis=1)

    if by not in ("route", "solute"):
        raise ValueError("Expected route or solute view")
    direct = read(routes, solutes, by == "route")
    other = read(solutes, routes, by == "solute")
    if direct is not None and other is not None:
        conflict = direct != other.swapaxes(1, 2)
        if conflict.any():
            row, route, solute = np.argwhere(conflict)[0]
            raise ValueError(f"Flux views disagree in case {row + 1}, {routes[route]}/{solutes[solute]}")
