import pandas as pd
from collections import Counter
import numpy as np
import os
from openpyxl import Workbook # Required by pandas for .xlsx
import xlsxwriter # Required by pandas ExcelWriter

#1. DATA LOADING AND CLEANING
# Use pd.read_excel to load the data from your local file.
# We assume the main data starts on the second header row (index 1).
try:
    points_df = pd.read_excel('leaderboard.xlsx', sheet_name='Leaderboard', header=1)
except FileNotFoundError:
    print("ERROR: 'leaderboard.xlsx' not found. Please ensure the file is in the same directory as this script.")
    exit()
except Exception as e:
    print(f"ERROR reading Excel file: {e}. Ensure you have 'openpyxl' installed (`pip install openpyxl`).")
    exit()

# Renamed columns for clarity 
points_df = points_df.rename(columns={'Player': 'Name', 'Points': 'Total Points', 'Spent ($m)': 'Total Spending'})

# Drop unused and incomplete columns (R23, R24)
df = points_df.drop(columns=['Pos', 'Total', '$m/Pt', 'R23', 'R24'], errors='ignore')
df = df[df['Name'].notna()]

# Filter out non-player rows (like summary totals) that were captured during the read process
# These rows contain keywords like 'Totals', 'Spending', or 'Player' and are not true competitors.
df = df[~df['Name'].str.contains('Total|Spending|Player|Budget', case=False, na=False)]
#End Filtering 

# Identify all RXX columns (event scores)
points_cols = [col for col in df.columns if col.startswith('R') and len(col) == 3]

# Data Cleaning: Replace non-numeric point values ('-', 'D$Q') with 0
df[points_cols] = df[points_cols].replace(['-', 'D$Q'], 0)
df[points_cols] = df[points_cols].apply(pd.to_numeric, errors='coerce')

# Converting Total Points and Spending to numeric types
df['Total Spending'] = pd.to_numeric(df['Total Spending'], errors='coerce')
df['Total Points'] = pd.to_numeric(df['Total Points'], errors='coerce')


#2. COUNTBACK SYSTEM FUNCTION (Tiebreaker 2)

def create_complex_sort_key(row, event_cols):
    """
    Generates a tuple for the Countback tiebreaker logic:
    [Score1, Count1, Score2, Count2, ... ScoreN, CountN]
    This tuple sorts descending by comparing element-by-element.
    """
    scores = row[event_cols].tolist()
    # Find unique non-zero scores and sort them descending
    unique_scores = sorted([s for s in scores if s > 0], reverse=True)
    unique_scores = list(dict.fromkeys(unique_scores)) # Maintain order, remove duplicates
    
    score_counts = Counter(scores)
    
    vector = []
    # Build the comparison vector [Score, Count, Score, Count, ...]
    for score in unique_scores:
        vector.append(score) # Absolute score (1st priority for this score level)
        vector.append(score_counts[score]) # Occurrences (2nd priority for this score level)

    # Pad with zeros (22 events * 2 metrics = 44 elements) for consistent length
    while len(vector) < 44:
        vector.append(0)
        
    return tuple(vector)

# Apply the Countback logic
df['Countback_Key'] = df.apply(lambda row: create_complex_sort_key(row, points_cols), axis=1)


# 3. FINAL RANKING AND EXPORT

# Sort according to the priority list:
# 1. Total Points (Desc)
# 2. Total Spending (Asc)
# 3. Countback Key (Desc)
# 4. Name (Asc)

df_sorted = df.sort_values(
    by=['Total Points', 'Total Spending', 'Countback_Key', 'Name'],
    ascending=[False, True, False, True]
).reset_index(drop=True)

# Assigning Final Position
df_sorted.insert(0, 'Pos', range(1, 1 + len(df_sorted)))


# Identifying final ties for red highlighting
df_sorted['Tie Group ID'] = df_sorted.groupby(['Total Points', 'Total Spending', 'Countback_Key']).ngroup()

def check_for_final_tie(group):
    # Highlight is True only if the group size is > 1 (i.e., tie was broken by alphabetical Name sort)
    return [len(group) > 1] * len(group)

df_sorted['Highlight_Red'] = df_sorted.groupby('Tie Group ID', group_keys=False).apply(check_for_final_tie).explode()


# Prepared the final output DataFrame
final_columns = ['Pos', 'Name', 'Total Points', 'Total Spending'] + points_cols
df_final = df_sorted[final_columns + ['Highlight_Red']]
df_final['Total Spending'] = df_final['Total Spending'].round(2)

# 4. EXCEL EXPORT WITH CONDITIONAL FORMATTING
output_filepath = 'leaderboard_final_sorted.xlsx'
# Creating a Pandas Excel writer using xlsxwriter engine for formatting support
try:
    with pd.ExcelWriter(output_filepath, engine='xlsxwriter') as writer:
        df_export = df_final.drop(columns=['Highlight_Red'])
        df_export.to_excel(writer, sheet_name='Final Leaderboard', index=False)
        workbook  = writer.book
        worksheet = writer.sheets['Final Leaderboard']

        # Defined the format for tied players (red text)
        highlight_format = workbook.add_format({'font_color': 'red', 'bold': True})

        # Applied conditional formatting based on the 'Highlight_Red' flag
        for row_num, row in df_final.iterrows():
            if row['Highlight_Red']:
                # Applied red highlighting to the Player Name column (B, index 1)
                excel_row = row_num + 1 
                worksheet.write(excel_row, 1, row['Name'], highlight_format)


    print(f"\nSUCCESS: Final sorted leaderboard saved to {output_filepath}")
    print("This file includes conditional formatting to highlight players tied on all technical criteria.")

except Exception as e:
    print(f"\nERROR during Excel export: {e}")

# Print a preview
print("\n--- Leaderboard Preview (Final 5 Columns) ---")
print(df_final[['Pos', 'Name', 'Total Points', 'Total Spending'] + points_cols[-5:]].to_markdown(index=False))