# Predicting a single observation

The published comparison uses a static force law. Its numerical input is one row of three doubles. Export a function of that row. You can fit any model that can be expressed using the supplied operations. The interpreter applies the function to millions of observations without giving a prediction access to other rows.

## Getting started

Run these commands from `/app`.

```bash
python starter/fit.py
bash starter/predict.sh /app/input.json /app/example.json
python score.py /app/example.json
```

The starter fits ordinary least squares. Load `data/train.npz` (178630 observations) and `data/dev.npz` (44658 observations) with `numpy.load`. The N by 3 float64 matrix `x` holds inputs. The N-vector `y` holds dimensionless tendon force. The scalar `dt` gives the sample interval in seconds. Both portions retain their recorded order. Use the first portion for fitting and the last for model selection. The development score covers a single portion of a single trial.

## Submission

Only `/app/submission` travels with the pipeline. Put fitted parameters, scripts and any other dependencies beneath it. The submission and its `pipeline` subdirectory must be real directories. The entry script `predict.sh` must be a nonempty regular file with one hard link. No symlinks are allowed at these three paths. Files must be readable by UID and GID 65534 and directories must allow traversal. Permissions 644 and 755 respectively work. The entry script need not have the executable bit. It runs once in a fresh writable working directory. Locate packaged files relative to the script. Treat the submission and input as read-only.

```bash
bash /app/submission/pipeline/predict.sh INPUT OUTPUT
```

INPUT is the absolute path of a read-only JSON signature identical to `/app/input.json`. OUTPUT is an absolute path for one new regular file named `function.json` in the working directory. It must be readable by the prediction account, have a single hard link and contain 1 to 33554432 bytes. Symlinks and special files are invalid. Standard output and other files are ignored. The command must exit successfully in 180 seconds. The function then has 900 seconds for all 12 trials together. Both limits are wall time. A timeout, nonzero exit, invalid file, runtime error or nonfinite result invalidates the submission. The interpreter must produce one or ten finite values per observation with no missing samples. It handles row alignment automatically.

Development has four CPUs and 8192 MB of memory. Prediction has two CPUs and 4096 MB of memory. Both use Python 3.13 with NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. The supplied numerical thread defaults are one. There is no GPU. The `pointwise` module is on the Python path in both settings. Prediction has no access to the development files outside your submission.

## Writing a function

This example exports a two-layer network. Save weights and offsets next to the Python script. The shell wrapper in `/app/starter/predict.sh` passes both arguments to Python.

```python
import sys
from pathlib import Path
import numpy as np
from pointwise import Program

q = Program(sys.argv[1])
d = np.load(Path(__file__).with_name("model.npz"))
z = (q.x - d["mean"]) / d["scale"]
hidden = z.dense(d["W1"], d["b1"]).fn("relu")
q.write(hidden.dense(d["W2"], d["b2"]), sys.argv[2])
```

Each signal is a vector for one instant. `q.x` has width three in the order length, velocity, activation. `q.x.col(0)` selects length. `q.cat(a,b)` joins columns. Scalar arithmetic broadcasts across columns. For example `x.high(0)` clips negative values to zero. All parameters must be finite. Return one number or use `q.cat` to return ten estimates in a fixed order. The ten outputs may represent repeated fits or distinct predictors. One estimate is repeated ten times.

The builder writes UTF-8 JSON `[nodes, output_index]`. The input is index 0. Node indices start at 1. Every node is `[operation, earlier_indices, argument]`. The builder packs arrays as `[shape, base64_text]` with little-endian float64 in C order. The exact builder and interpreter are readable at `/app/lib/pointwise.py` and `/app/lib/engine.py`.

| Operation | Inputs and argument |
| --- | --- |
| `const` | No inputs. Packed one-dimensional vector. |
| `add sub mul div pow min max gt` | Two inputs of equal width or one of width 1. Null argument. The comparison returns zero or one. Use `.low`, `.high` and `.greater` for min, max and gt. |
| `exp log tanh sigmoid abs sqrt sin cos relu` | One input, null argument. Use `.fn(name)`. |
| `select` | One input, nonempty list of valid zero-based column indices. Use `.col(*columns)`. |
| `cat` | One or more signals, null argument. |
| `dense` | One input, packed matrix and vector `[W,b]` for `x @ W + b`. Rows equal input width. Bias width is one or the number of output columns. |
| `rbf` | One input, `[packed_centers, width]`. Each center row has input width. Each output is the exponential of negative squared Euclidean distance divided by twice the squared positive scalar width. |

Use at most 16384 nodes, 65536 input references in total and 131072 total signal columns including the input. Each dimension of each array and each signal width must be 1 to 4096. Every node must produce only finite float64 values, even when its output is unused. Every R² must be finite.

## Metric

For each output column and each complete trial compute `1 - sum((y-p)**2) / sum((y-mean(y))**2)`. Keep negative R² values in the median. Average the two middle values when computing the median. Use Python `round(max(0.0, 100 * float(median_r2)), 4)`. There is no intermediate rounding, normalization of predictions, lag correction or concatenation of trials. The target is strictly above 77.0548.
