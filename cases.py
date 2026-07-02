"""24 evaluation cases: query, expected tool, expected arguments."""

from __future__ import annotations

CASES = [
    # --- unit conversion ------------------------------------------------
    ("Convert 5 km to mi.",
     "unit_convert", {"value": 5.0, "unit_from": "km", "unit_to": "mi"}),
    ("How far is 26.2 miles in kilometers?",
     "unit_convert", {"value": 26.2, "unit_from": "mi", "unit_to": "km"}),
    ("A marathon adds up to 42.2 kilometers; how far is that in miles?",
     "unit_convert", {"value": 42.2, "unit_from": "km", "unit_to": "mi"}),
    ("My suitcase weighs 23 kilograms; how heavy is that in pounds?",
     "unit_convert", {"value": 23.0, "unit_from": "kg", "unit_to": "lb"}),
    ("Turn 150 pounds into kilograms for the medical form.",
     "unit_convert", {"value": 150.0, "unit_from": "lb", "unit_to": "kg"}),
    ("The trail is 12.5 miles long; give me the length in kilometers.",
     "unit_convert", {"value": 12.5, "unit_from": "mi", "unit_to": "km"}),
    ("Express 3.3 kilometers in miles.",
     "unit_convert", {"value": 3.3, "unit_from": "km", "unit_to": "mi"}),
    ("How heavy is 2.2 pounds in kilograms?",
     "unit_convert", {"value": 2.2, "unit_from": "lb", "unit_to": "kg"}),
    ("Our shipment of 640 kilograms needs a pounds figure.",
     "unit_convert", {"value": 640.0, "unit_from": "kg", "unit_to": "lb"}),
    ("What does 0.5 miles come to in kilometers?",
     "unit_convert", {"value": 0.5, "unit_from": "mi", "unit_to": "km"}),
    ("Restate 88 kilometers as miles.",
     "unit_convert", {"value": 88.0, "unit_from": "km", "unit_to": "mi"}),
    ("I lifted 45 pounds; what is that in kilograms?",
     "unit_convert", {"value": 45.0, "unit_from": "lb", "unit_to": "kg"}),
    # --- date arithmetic ---------------------------------------------------
    ("How many days between the dates 2026-01-05 and 2026-02-14?",
     "date_diff", {"start": "2026-01-05", "end": "2026-02-14"}),
    ("How many days from March 3, 2026 to March 20, 2026?",
     "date_diff", {"start": "2026-03-03", "end": "2026-03-20"}),
    ("Count the days separating January 1, 2026 and July 4, 2026.",
     "date_diff", {"start": "2026-01-01", "end": "2026-07-04"}),
    ("How many days until launch if today is February 10, 2026 and "
     "launch day is June 1, 2026?",
     "date_diff", {"start": "2026-02-10", "end": "2026-06-01"}),
    ("Days elapsed since April 15, 2025 as of May 30, 2026?",
     "date_diff", {"start": "2025-04-15", "end": "2026-05-30"}),
    ("The audit ran from August 4, 2025 through September 12, 2025; "
     "how many days is that?",
     "date_diff", {"start": "2025-08-04", "end": "2025-09-12"}),
    ("How many days does the quarter spanning October 1, 2025 to "
     "December 31, 2025 contain?",
     "date_diff", {"start": "2025-10-01", "end": "2025-12-31"}),
    ("Give me the days between November 5, 2025 and November 28, 2025.",
     "date_diff", {"start": "2025-11-05", "end": "2025-11-28"}),
    ("How many days old is a contract signed on June 15, 2025 as of "
     "July 2, 2026?",
     "date_diff", {"start": "2025-06-15", "end": "2026-07-02"}),
    ("Work out the days from December 25, 2025 to January 6, 2026.",
     "date_diff", {"start": "2025-12-25", "end": "2026-01-06"}),
    ("How many days lie between May 1, 2026 and May 31, 2026?",
     "date_diff", {"start": "2026-05-01", "end": "2026-05-31"}),
    ("From February 1, 2026 to February 28, 2026, how many days pass?",
     "date_diff", {"start": "2026-02-01", "end": "2026-02-28"}),
]
