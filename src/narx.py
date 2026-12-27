"""Phase 3: NARX-style network in PyTorch (the paper's architecture) and its self-tests.

Run the self-tests:  python -m src.narx

Architecture (paper, Section 3.2): inputs = solar-wind values on the 2 previous days + the target's own 2 previous values
(input delays 1:2, feedback delays 1:2) -> 15 tanh hidden neurons -> 1 linear output.
Open loop: the true past target values are fed back (one-step-ahead forecasting).

Training (our choices where the paper is unclear, see replication checklist B7-B9)
  * full-batch Adam, learning rate 0.01, L2 weight decay 1e-4, up to 1000 epochs
  * early stopping on VALIDATION loss (patience 50 epochs); the weights of the best validation epoch are kept
  * the test part is never used here
  * a seed fixes the initial weights, so every run is reproducible
The paper used Levenberg-Marquardt in MATLAB; that is not available in PyTorch. [Decide] whether to add L-BFGS later.
"""
import copy
import random

import numpy as np
import torch
from torch import nn


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


class NARX(nn.Module):
    def __init__(self, n_in: int, n_hidden: int = 15):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(n_in, n_hidden), nn.Tanh(), nn.Linear(n_hidden, 1))

    def forward(self, x):
        return self.net(x)


def fit_narx(X_train, y_train, X_val, y_val, seed: int = 0, n_hidden: int = 15, lr: float = 0.01,
             weight_decay: float = 1e-4, max_epochs: int = 1000, patience: int = 50):
    """X_* are scaled float arrays (n, n_in); y_* are scaled arrays (n, 1). Returns (model, history)."""
    set_seed(seed)
    Xtr, ytr = torch.as_tensor(X_train, dtype=torch.float32), torch.as_tensor(y_train, dtype=torch.float32).reshape(-1, 1)
    Xva, yva = torch.as_tensor(X_val, dtype=torch.float32), torch.as_tensor(y_val, dtype=torch.float32).reshape(-1, 1)
    model = NARX(Xtr.shape[1], n_hidden)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=weight_decay)
    loss_fn = nn.MSELoss()
    best, best_state, best_epoch, wait = float("inf"), None, 0, 0
    hist = {"train_loss": [], "val_loss": []}
    for epoch in range(1, max_epochs + 1):
        model.train()
        opt.zero_grad()
        loss = loss_fn(model(Xtr), ytr)
        loss.backward()
        opt.step()
        model.eval()
        with torch.no_grad():
            v = loss_fn(model(Xva), yva).item()
        hist["train_loss"].append(loss.item()); hist["val_loss"].append(v)
        if v < best - 1e-9:
            best, best_state, best_epoch, wait = v, copy.deepcopy(model.state_dict()), epoch, 0
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    model.eval()
    hist.update({"best_epoch": best_epoch, "best_val_loss": best, "epochs_run": epoch})
    return model, hist


def predict(model: NARX, X) -> np.ndarray:
    with torch.no_grad():
        return model(torch.as_tensor(X, dtype=torch.float32)).numpy().ravel()


# ------------------------------------------------------------------------------ self-tests
def selftest() -> None:
    rng = np.random.default_rng(0)
    n_in = 18
    X = rng.normal(size=(300, n_in)); y = np.tanh(X[:, :3].sum(1)) + 0.1 * rng.normal(size=300)
    Xtr, ytr, Xva, yva = X[:200], y[:200], X[200:], y[200:]

    # 1. architecture: 18 inputs -> 15 tanh -> 1 linear = 18*15+15+15+1 parameters
    m = NARX(n_in)
    assert sum(p.numel() for p in m.parameters()) == 18 * 15 + 15 + 15 + 1 == 301
    assert isinstance(m.net[1], nn.Tanh) and m.net[0].out_features == 15 and m.net[2].out_features == 1
    assert predict(m, Xtr).shape == (200,)

    # 2. reproducibility: same seed, same result; different seed, different result
    a, _ = fit_narx(Xtr, ytr, Xva, yva, seed=1, max_epochs=60)
    b, _ = fit_narx(Xtr, ytr, Xva, yva, seed=1, max_epochs=60)
    c, _ = fit_narx(Xtr, ytr, Xva, yva, seed=2, max_epochs=60)
    assert np.array_equal(predict(a, Xva), predict(b, Xva)), "same seed must give identical predictions"
    assert not np.allclose(predict(a, Xva), predict(c, Xva)), "different seeds must differ"

    # 3. early stopping keeps the best VALIDATION epoch
    m1, h1 = fit_narx(Xtr, ytr, Xva, yva, seed=3, max_epochs=400, patience=20)
    with torch.no_grad():
        v = nn.MSELoss()(m1(torch.as_tensor(Xva, dtype=torch.float32)),
                         torch.as_tensor(yva, dtype=torch.float32).reshape(-1, 1)).item()
    assert abs(v - h1["best_val_loss"]) < 1e-6 and abs(v - min(h1["val_loss"])) < 1e-6
    assert h1["best_epoch"] == int(np.argmin(h1["val_loss"])) + 1

    # 4. validation data never changes the training: first epochs of training loss are identical
    #    even if the validation set is replaced by garbage
    _, h2 = fit_narx(Xtr, ytr, rng.normal(size=Xva.shape) * 50, rng.normal(size=yva.shape) * 50, seed=3, max_epochs=5)
    _, h3 = fit_narx(Xtr, ytr, Xva, yva, seed=3, max_epochs=5)
    assert np.allclose(h2["train_loss"], h3["train_loss"]), "validation data influenced training"

    # 5. it can learn: validation loss at the best epoch beats predicting the mean
    assert h1["best_val_loss"] < np.var(yva) * 0.8, "network failed to learn a simple relation"
    print("NARX self-tests passed (301 parameters, reproducible, early stopping on validation only, can learn).")


if __name__ == "__main__":
    selftest()
