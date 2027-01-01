Use the last ten hours of mean arterial pressure to predict whether an ICU patient will start an episode of acute hypotension in the next hour. Write H if an episode will start and C otherwise. The study counts a sustained drop in pressure. At least 27 of 30 consecutive one-minute readings must be between 10 and 60 mmHg, including both limits. The episode can continue beyond the hour.

You can use any method. Run bash /app/start.sh to try a simple model on the 60 training patients. Read /app/protocol.md for the file formats, study notes, development tools and rules for running your program. The 40 new patients are separate from the training group. Each call gives you one patient's pressure history.

Aim for at least 37 correct predictions out of 40. Accuracy is 100 times the number correct divided by 40. The target is 92.5 points.

Put your program and any fitted files in /app/submission/pipeline. The command is bash /app/submission/pipeline/predict.sh INPUT OUTPUT. Read one patient's CSV file from INPUT and write just H or C to the file at OUTPUT. The program may run from a read-only copy, so find its files relative to the script. Each call must finish within 90 seconds and exit with code zero. A timeout or a missing or invalid answer invalidates the submission.
