# NARX Notes (src/narx.py)
- Architecture: 18 inputs (Dst) -> 15 tanh hidden neurons -> 1 linear output (301 parameters: 18*15 + 15 + 15 + 1).
- Open loop: Uses true past values as inputs for one-step-ahead training/evaluation rather than feeding back model predictions.
- Test isolation: Early stopping tracks validation loss only and restores the best validation epoch weights; the test split is never touched during training.
- Seed reproducibility: `set_seed` fixes Python, NumPy, and PyTorch CPU seeds for repeatable initialization and seed-spread checks.
