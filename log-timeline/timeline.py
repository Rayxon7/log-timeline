# Log Timeline
# Reads a log file, sorts events by time and shows what happened
# in the seconds before the first error.
import argparse
import csv
import json
from datetime import datetime

LEVELS = ["INFO", "WARNING", "ERROR"]


def parse_line(line):
    """Turn one log line into a dictionary, or return None if it is broken."""
    parts = [part.strip() for part in line.split("|")]
    if len(parts) != 4:
        return None
    time_text, source, level, message = parts
    try:
        time = datetime.strptime(time_text, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    if level not in LEVELS:
        return None
    return {"time": time, "source": source, "level": level, "message": message}


def read_log(path):
    events, broken = [], 0
    with open(path, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            event = parse_line(line)
            if event is None:
                broken += 1
            else:
                events.append(event)
    events.sort(key=lambda event: event["time"])
    return events, broken


def before_first_error(events, seconds):
    """Events in the time window that ends at the first error."""
    errors = [event for event in events if event["level"] == "ERROR"]
    if not errors:
        return None, []
    first = errors[0]
    window = [event for event in events
              if 0 <= (first["time"] - event["time"]).total_seconds() <= seconds
              and event is not first]
    return first, window


def count_by(events, key):
    counts = {}
    for event in events:
        counts[event[key]] = counts.get(event[key], 0) + 1
    return counts


def save(events, path):
    rows = [{**event, "time": event["time"].isoformat(sep=" ")} for event in events]
    if path.endswith(".json"):
        with open(path, "w", encoding="utf-8") as file:
            json.dump(rows, file, indent=2)
    else:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["time", "source", "level", "message"])
            writer.writeheader()
            writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Sort a log and look at the events before the first error.")
    parser.add_argument("log", help="path to the log file")
    parser.add_argument("--window", type=int, default=5, help="seconds before the first error (default 5)")
    parser.add_argument("--save", help="save the sorted events to a .csv or .json file")
    args = parser.parse_args()

    try:
        events, broken = read_log(args.log)
    except FileNotFoundError:
        print("File not found:", args.log)
        return

    print(f"Read {len(events)} events ({broken} broken lines skipped)")
    print("By level:", count_by(events, "level"))
    print("By source:", count_by(events, "source"))

    first, window = before_first_error(events, args.window)
    if first is None:
        print("No errors found.")
    else:
        print(f"\nFirst error: {first['time']:%H:%M:%S} {first['source']} - {first['message']}")
        print(f"Events in the {args.window} seconds before it:")
        for event in window:
            print(f"  {event['time']:%H:%M:%S} {event['level']:7} {event['source']:7} {event['message']}")

    if args.save:
        save(events, args.save)
        print("\nSaved to", args.save)


if __name__ == "__main__":
    main()
