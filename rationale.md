Leaderboard Ranking Analysis and Tiebreaker Rationale

This document outlines the methodology used to sort the leaderboard (as implemented in ranking_solution.py) and proposes an additional objective tiebreaker criterion to enhance fairness.

1. Data Cleaning and Pre-processing

Before ranking, the following data cleaning steps were applied to the raw data read from leaderboard.xlsx:

Non-Numeric Values Handling: All cells in the event columns (R01 through R22) containing non-numeric values such as "-" (absence) or "D$Q" (disqualification) were replaced with the numerical value 0. This ensures that the Total Points calculation is accurate and that the Countback system correctly ignores non-contributing rounds.

Data Type Conversion: The event scores, Total Points, and Total Spending ($m) columns were explicitly converted to numeric data types to facilitate correct sorting and mathematical operations.

2. Ranking and Tiebreaker Implementation

The final leaderboard is sorted by applying the following four criteria in strict, descending order of priority:

Priority 1: Total Points (Primary Ranking)

Sort Order: Descending (Highest score ranks highest).

Purpose: This is the primary measure of overall performance throughout the season.

Priority 2: Total Spending (Tiebreaker 1)

Trigger: Applied when players have the exact same Total Points.

Sort Order: Ascending (Lower spending ranks higher).

Purpose: This rewards efficiency. The player who achieved the same score while spending less is ranked higher.

Priority 3: The Countback System (Tiebreaker 2)

Trigger: Applied when players are still tied after comparing Total Points and Total Spending.

Logic: This system compares the distribution of a player's highest scores, prioritizing peak performance and the frequency of those peaks. The comparison proceeds iteratively:

Compare the absolute highest score achieved.

If tied, compare the number of occurrences of that specific highest score. The player with more occurrences ranks higher.

If still tied, the process repeats for the second highest score, the third highest, and so on, until the tie is broken across all 22 events.

Implementation: The script generates a comprehensive Countback_Key tuple for each player, allowing Pandas to perform this complex, multi-level comparison automatically in a single sorting pass.

Priority 4: Alphabetical Order & Highlighting (Final Tiebreaker)

Trigger: Applied only if the tie cannot be resolved by any of the technical criteria (Points, Spending, and Countback).

Sort Order: Ascending by Name.

Highlighting: Players who were tied up to this stage (meaning the alphabetical sort was the deciding factor) are highlighted in red in the final leaderboard_final_sorted.xlsx output file.

3. Rationale for a Further Objective Tiebreaker Criterion

While the current system is robust, relying on an arbitrary alphabetical sort (Priority 4) to resolve a tie suggests the technical criteria failed to capture a meaningful difference between the competitors. A final, objective technical criterion is beneficial.

Proposed Criterion: Consistency in Top-End Performance

The Countback System (Priority 3) focuses heavily on the single absolute highest score. A more comprehensive criterion should measure the ability to consistently achieve high scores over multiple events.

Suggested Metric: Best Average Score in Top 5 Events

Mechanism: For tied players, the average point score achieved in their 5 highest-scoring rounds (out of R01-R22) is calculated.

Ranking: The player with the higher average score in their top 5 events is ranked higher.

Justification:

This metric is superior to sorting by name because it rewards better statistical performance—specifically, superior consistency among the best rounds. It provides an objective, data-driven distinction between two players with otherwise identical records.