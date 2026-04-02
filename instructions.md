This project uses python.
This project is about a lottery.
Each lottery draw consists of seven numbers randomly selected from a set of 1 - 49.
The numbers itself are meaningless, those are just labels or categorical labels.

I have lottery results is in a csv file "data/data_all_l649.csv".
The file has columns headings in the first row.
The column names are 'date', 'd1', 'd2','d3','d4','d5','d6','bonus'
Each row after the headings represent a result set from a single draw.
All values in a row are unique, meaning each of seven results in a a draw can appear only once, no repetitions.
The results in a draw are sorted in ascending order except column 'bonus'.
Don't change data_all_l649.csv file.

First, create or resue a file process_lottery.py with a code to read the data into a panda dataframe. Use 'date' as index and sort the data based on 'date' column in descendng order, so the newset draw is on top.

Add columns 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7'
Start with the latest draw.
For each result in the draw find the last time that result was drawn in the past an dcalculate the number of days since that happened. Write the number of days in th erespective pcolumn - for the result in 'd1' write the numbers of days in 'p1', for 'd2' write in 'p2', and so on.
After processing all results in a draw, move to the next one below.

When there is no previous appearance for a draw value, insert 0.

You may also use other parameter variables instead of hardcoding values for column names, file name, etc.

