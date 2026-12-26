# Log Timeline

Log lines are often written out of order, and the first error is easier to understand when we see what happened just before it. This Python program sorts a log by time and shows the events before the first error.

## What it does
- Reads a log file in the format `date time | source | level | message`
- Skips broken lines and counts them
- Sorts events by time and counts them by level and source
- Shows the events in the seconds before the first error
- Saves the sorted events to CSV or JSON

## Example
```
python timeline.py sample.log --window 5 --save sorted.csv

Read 7 events (1 broken lines skipped)
By level: {'WARNING': 1, 'INFO': 2, 'ERROR': 4}
By source: {'system': 2, 'network': 1, 'app': 4}

First error: 10:00:03 system - disk usage 100 percent
Events in the 5 seconds before it:
  10:00:01 WARNING system  disk usage 95 percent
  10:00:02 INFO    network connection opened
```

## Programming topics
Functions, dictionaries and lists, sorting with a key, `datetime`, file handling, CSV and JSON, error handling and command-line arguments with `argparse`.

## Run
```
python timeline.py sample.log
python -m unittest
```
