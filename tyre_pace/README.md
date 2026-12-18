# F1 Next-Lap Pace Prediction

At the end of a clean race lap, how accurately can we predict the next lap time if the driver stays out and completes another clean lap in the same stint? This project uses 2025 Formula 1 timing data from the [SQLite race database](../cs50_final_project/README.md). The baseline predicts that the next lap will take exactly as long as the current lap.

## Data and evaluation

Each training example is a pair of consecutive clean laps from the same driver, race, and stint. The inputs are the current lap time, race lap number, tyre age, and tyre compound. The target is the next lap time in seconds. The clean-lap view excludes the opening lap, laps affected by track status changes or interruptions, pit-in and pit-out laps, deleted laps, and laps without a recorded time.

I split the 2025 season chronologically by race weekend. Rows with missing model inputs were excluded before fitting and scoring.

| Split | Event dates | Races | Pairs used |
| --- | --- | ---: | ---: |
| Training | Before September 21 | 16 | 13,045 |
| Validation | September 21 to November 8 | 4 | 3,556 |
| Final test | November 9 onward | 4 | 3,487 |

The metric is **mean absolute error (MAE)** in seconds. Overall MAE gives each scored lap pair equal weight. Models and the baseline are compared on the same pairs within each split.

## Validation results

| Method | MAE (s) |
| --- | ---: |
| Current-lap baseline | 0.403348 |
| Linear regression | 0.402824 |
| Decision tree | 0.879996 |
| Random forest predicting lap time | 0.810410 |
| **Random forest predicting lap-time change** | **0.392442** |

The two forests used the same settings: 100 trees with a maximum depth of 4. The better-performing version learned the **change** from the current lap to the next lap. Its final prediction adds that estimated change to the current lap time. I selected this model using validation results and kept its settings fixed for the final test.

## Held-out test results

| Race | Current-lap baseline MAE (s) | Forest MAE (s) |
| --- | ---: | ---: |
| São Paulo | 0.301541 | 0.298974 |
| Las Vegas | 0.296313 | 0.291007 |
| Qatar | 0.253414 | 0.244407 |
| Abu Dhabi | 0.317113 | 0.319109 |
| **Overall** | **0.293323** | **0.289925** |

The forest reduced overall test MAE by **0.003398 seconds per lap (1.16%)** and improved on the baseline in three of four races. Qatar had the largest improvement. In Abu Dhabi, the current-lap baseline performed slightly better.

## Limitations

The forecast applies to clean laps where the driver stays out. Tyre age is one input, and factors such as fuel load and traffic can also influence the observed lap times. These results measure forecasting accuracy on held-out 2025 races.

## Run the experiment

Run from the root of `F1_portfolio`. The script needs Python with `pandas` and `scikit-learn`, plus a populated multi-weekend SQLite database built with the current SQL schema. The build used for these results came from an existing local staging archive. The staging archive and generated databases are kept outside Git.

```bash
python3 tyre_pace/src/baseline.py --db "/path/to/f1-multiweekend.db"
```

The script reads the database in read-only mode and prints validation scores, final test scores, and per-race MAEs. The [training-pair query](sql/extract_training_pairs.sql) defines how each current lap is paired with its target.