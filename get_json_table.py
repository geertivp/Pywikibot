#!/usr/bin/python3

"""
Convert a JSON file to a CSV file, or other data structures

It can handle regular and sparse matrices.

Parameters:

    P1: JSON tag to select (string or path)
        Default: list top JSON tags

    stdin: JSON text

Qualifiers:

    -F: Set separator (default ',')

Running the program:

    You can start the program via:
        python get_json_table.py
    or
        pwb get_slugget_json_table_data
    or
        chmod +x get_json_table.py
        ./get_json_table.py

Results:

    stdout: the result of the query; either a CSV table, a list, or a string.

Supported JSON structures:

    * str
    * dict
    * list (table)

Examples:

    * Get list of toplevel JSON tags

    pwb get_json_table < /users/Downloads/Geertivp_statistics.json
    username
    user_recent_uploads
    courses_details
    as_instructor
    by_students
    as_student
    articles_by_language
    max_project

    * Get data from JSON text

    pwb get_json_table top_path/second_path/third_path

    pwb get_json_table courses_details < /users/Downloads/Geertivp_statistics.json

    pwb get_json_table user_recent_uploads < /users/Downloads/Geertivp_statistics.json

    cat /users/Downloads/Geertivp_statistics.json |pwb get_json_table user_recent_uploads > /users/geertivp/tmp/courses.csv

Author:

	Geert Van Pamel, 2026-12-19, MIT License, User:Geertivp
    https://github.com/geertivp/Pywikibot/blob/main/get_json_table.py

Documentation:

    https://www.w3schools.com/python/python_json.asp

"""

import json
import pdb
import requests
import sys

# Global technical parameters
modnm = 'get_json_table'        # Module name
pgmid = '2026-12-23 (gvp)'	    # Program ID and version
pgmlic = 'MIT License'          # License
creator = 'User:Geertivp'       # Developer

separator = ','         # default separator


def json_to_csv(input_str: str, json_path: list):
    """Read a JSON file and write its records to a CSV file.
    
    :param input_str:   JSON text (string)
    :param json_path:   JSON tags to extract (string or path)
    
    The JSON text is parsed, and the selected data structure is extracted.
    Then the data is formatted, depending on the datatype (str, dict, list).
    It can transparently handle regular and sparse matrices.
    """

    table = json.loads(input_str)

    #pdb.set_trace()
    if json_path and json_path != ['']:
        # Get to the deepest level
        for json_id in json_path:
            table = table[json_id]
    else:
        # Get list of JSON tags, no path included
        for row in table:
            print(row)
        return

    # Print the results
    if isinstance(table, str):
        # Simple string
        print(table)
    elif isinstance(table, dict):
        # Generate a simple list
        for row in table:
            cell_value = table[row]
            print(f'{row}: {cell_value}')
    elif isinstance(table, list):
        # Generate column header list
        # For sparse tables we need to go twice through the list
        empty_row = {}
        for row in table:
            for col in row:
                empty_row[col] = ''

        # Generate the table header
        header = ''
        for col in empty_row: header += col.replace(separator, '_') + separator
        print(header)

        # Generate the table data
        row_count = 0
        for row in table:
            # Gather the data elements
            # We are creating kind of a pivot table
            cell_line = empty_row
            for col in row:
                cell_line[col] = row[col]
            
            # Print one line of data
            line = ''
            for col in cell_line:
                cell_value = str(cell_line[col])
                if separator in cell_value: cell_value = '"' + cell_value + '"'
                line += cell_value + separator
            print(line)
            row_count += 1

        print(f'{row_count} rows processed', file=sys.stderr)
    else:
        # Error message
        table_type = type(table)
        print(f'Unsupported type {table_type}', file=sys.stderr)


try:
    # P0 - Get program name
    pgmnm = sys.argv.pop(0)

    # Get options
    while sys.argv and sys.argv[0] and sys.argv[0][0] == '-':
        option = sys.argv.pop(0)
        if not option:
            continue
        elif option == '-F':
            separator = sys.argv.pop(0)
        else:
            print(f'Invalid option {option}')

    json_path = []
    if sys.argv:
        # P1 - Get JSON path
        json_path = sys.argv.pop(0).split('/')

    try:
        # Get stdin input
        input_str = sys.stdin.read()
    except:
        # Ctrl-c, or other error
        sys.exit(130)
        
    json_to_csv(input_str, json_path)

except Exception as error:
    print(error, file=sys.stderr)
    #raise
