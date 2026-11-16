# AI Usage Disclosure

<!--
Fill in this file before you submit. Submissions without it are not graded.
If you used no AI tools, delete everything below and write only:
No AI tools were used.
-->

## Tools used

- Gemini pro 3.1

## Conversation links

- Link 1: https://share.gemini.google/miiWhk6AwCuV

## What I used them for

Figuring out how to strictly validate datetime strings without allowing missing leading zeros.
Finding the best way to parse a CSV file line-by-line while keeping track of the physical line numbers for my error logs.
Debugging an issue where my errors.log was getting duplicate entries because the autograder runs main() multiple times without closing the logger.

## Which parts of the code were AI-generated or substantially AI-assisted

| File | Function or part | How (generated / modified / explained) |
| --- | --- | --- |
| validator.py | `validate_row` | Explained how to catch malformed dates by re-formatting the parsed datetime object and comparing it to the original string. |
| csv_loader.py | `parse_files` | Suggested combining `enumerate()` with passing a single array string to `csv.reader`. |
| flight_parser.py | `main` | Provided the `try/finally` structure for the `logging.FileHandler` cleanup. |

## Key prompts

1.I need to validate a date string in Python. It has to be exactly 'YYYY-MM-DD HH:MM'. How can I prevent datetime.strptime from accepting missing leading zeros (like 2025-1-5)?
2.I need to parse a CSV file. I have to skip blank lines and lines starting with '#', but I must keep the exact physical line number to write into an error log later. what's the best way to do this? enumerate()? and how do I safely pass just a single string to csv.reader() inside a loop?
3.im putting together the main script for my project and the autograder runs my main() function multiple times in the same process. because of this, my errors.log keeps getting duplicate lines since the logging.FileHandler stays active between runs. how do I properly remove and close the handler using a try/finally block so it cleans up even if my main function returns early?
## What I changed or verified myself
I wrote the core validation rules (validator.py) and the duplicate flight checking algorithm myself.
I wrote the entire filtering and sorting logic in query.py from scratch.
I structured the argparse CLI, integrated the AI snippets into my existing codebase, and ran all the public tests to ensure everything works correctly according to the assignment requirements.
