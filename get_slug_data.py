#!/usr/bin/python3

"""
Extract the results from a Wikimedia Outreach dashboard: campaign, program, or session

Parameters:

    P1: The program or session slug (mandatory) consists of "Your_Institution/Your_Course_Name_(Term)".
        You could include the full URL of the campaign, program or session, or a short notation (spaces or underscores allowed).
        When using "stdin", slugs are read from stdin, one per line.
    P2: Type of data to extract (default: articles).
        One of: articles, users, uploads, course, courses.
    P3: Type of level (default: courses, or campaigns for courses).

    stdin: list of programs or sessions (requires P1 == stdin)

Qualifiers:

    -d: dashboard (default https://outreachdashboard.wmflabs.org)
    -F: separator (default ',')
    -t: timeout (default 30 s)

Running the program:

    You can start the program via:
        python get_slug_data.py
    or
        pwb get_slug_data
    or
        chmod +x get_slug_data.py
        ./get_slug_data.py

Results:

    Either CSV tabel on stdout. Can be redirected to a file, or piped.
    Or a JSON result.
    Or a unique URL to download a CSV table (paste the URL into a browser; authentiation required).

Column results for programs: CSV table on stdout (public read access)

    The list of columns depends on the selected target.

    articles: articles_course_id, character_sum, references_count, view_count
        new_article, tracked, user_ids, id, namespace, deleted, mw_page_id
        url, average_views, title, language, project
        scoreable, rating_num, pretty_rating, rating

    users: character_sum_ms, character_sum_us, character_sum_draft, references_count,
        role, role_description,
        recent_revisions, content_expert, program_manager,
        contribution_url, sandbox_url, global_contribution_url,
        total_uploads, id, username, global_id,
        enrolled_at, admin, registered_at
    
    uploads: id, uploaded_at, usage_count
        url, thumburl, deleted
        thumbwidth, thumbheight
        file_name, uploader

Column results for campaigns: via a download link in a browser (requires authentication to login)

    For privacy reasons, you need to login with a browser to download session details.
    In the downloaded file, you will find the following:

    courses: course_slug, title, institution, term
        home_wiki, created_at, start_date, end_date
        new_or_returning, editors, new_editors
        articles_edited, articles_created
        bytes_added, references_added
        total_edits, mainspace_edits, article_talk_edits, userspace_edits
        article_views, upload_count, uploads_used_in_articles, upload_usage_count_across_all_wikis
        training_completion_rate

JSON output for data that can't be represented as a table

Examples:

    * Get the list of articles for one program on stdout:

        pwb get_slug_data 'https://outreachdashboard.wmflabs.org/courses/Wikimedia_Belgium/Literair_Gent_(2026-12-17)'
            python get_slug_data.py Wikimedia_Belgium/Literair_Gent_\(2026-12-17\)

    * Get the list of articles for one program in a pseudo-Excel file:

        python get_slug_data.py 'Wikimedia_Belgium/Literair Gent (2026-12-17)' > articles.csv

    * Get the list of users for one program:
    
        python get_slug_data.py Wikimedia_Belgium/Literair_Gent_\(2026-12-17\) users

    * Show all uploads for a list of programs: (first generate course list using python get_slug_data.py literair_gent courses)
    
        python get_slug_data.py stdin uploads

    * Show list of files uploaded for a program:
    
        python get_slug_data.py 'Wikimedia_Belgium/Literair_Gent_(2025-09-26)' uploads |awk '{print $4}'

    * Show list of files uploaded for a list of programs:
    
        python get_slug_data.py stdin uploads |awk '{print $5}'

    * Get the list of program courses for the campaign Literair Gent:

        python get_slug_data.py literair_gent courses

    * Get the course details (JSON, not a table):
    
        python get_slug_data.py 'Wikimedia_Belgium/Literair_Gent_(2026-11-19)' course

Author:

	Geert Van Pamel, 2026-12-19, MIT License, User:Geertivp
    https://github.com/geertivp/Pywikibot/blob/main/get_slug_data.py

Documentation:

    Gemini is a great programming assistent.
    It can generate a prototype within a minute.
    Just using the rignt prompt.

    https://meta.wikimedia.org/wiki/Complete_list_of_Wikimedia_projects

    https://be.wikimedia.org/wiki/Manage_Wiki_projects_using_Wikidata
    https://be.wikimedia.org/wiki/Campaign_dashboard
    https://be.wikimedia.org/wiki/JSON

    https://github.com/wikieducationfoundation/wikiedudashboard
    https://github.com/WikiEducationFoundation/WikiEduDashboardTools

    https://meta.wikimedia.org/wiki/Programs_%26_Events_Dashboard/Using_the_Dashboard/Metrics_and_tracking
    https://meta.wikimedia.org/wiki/Programs_%26_Events_Dashboard/Using_the_Dashboard/Metrics_and_tracking/Campaign_Feature
    https://meta.wikimedia.org/wiki/Programs_%26_Events_Dashboard/Using_the_Dashboard/Metrics_and_tracking/Running_data_on_historical_events
    
Known problems:

    pwb get_slug_data
    Error: pop from empty list
    Solution: add a mandatory P1 slug

    pwb get_slug_data unkown_slug
    404 Client Error: Not Found for url: https://outreachdashboard.wmflabs.org/courses/unkown_slug/articles.json

    python get_slug_data.py literair_gent courses
    401 Client Error: Unauthorized for url: https://outreachdashboard.wmflabs.org/campaigns/literair_gent/courses.json
    You need a logged-in browser session to get the download link (privacy).
    Once you have the unique link, you can publicly download the statistics ("everyone with the link"). How long will this link be available?
    wget https://object.eqiad1.wikimediacloud.org/globaleducation:reports/literair_gent-campaign_courses-2026-12-19-c47ffd716506af1b1ceaf62f2c43d1b7.csv

Debug:

    python get_slug_data.py 'Wikimedia_Belgium/Literair Gent (2026-12-17)' |head -2

    wget -O - 'https://outreachdashboard.wmflabs.org/courses/Wikimedia_Belgium/Literair_Gent_(2026-12-17)/users.json' |head -2

Security and privacy:

    Statistics are available publicly, or using a logged in account.

    * Programs data is public.
    * For campaigns one need to be logged in to get the program or session details.

"""

import json
import pdb
import requests
import sys

# Global technical parameters
modnm = 'get_slug_data'         # Module name
pgmid = '2026-12-23 (gvp)'	    # Program ID and version
pgmlic = 'MIT License'          # License
creator = 'User:Geertivp'       # Developer

HEADERS = {
    "User-Agent": f"{modnm}/{pgmid} ({creator})"
}

base_url = "https://outreachdashboard.wmflabs.org"
level = 'courses'       # default reporting level
target = 'articles'     # default results type
separator = ','         # default separator
timeout = 30            # default timeout


def export_dashboard_summary(level: str, slug_list, target: str):
    """Extract selective data from the Outreach dashboard.
    
    :param level:       program or campaign
    :param slug_list:   list of programs (list or set), or program (string)
    :param target:      Type of data to extract (articles, courses, uploads, users)

    For  a list of programs, the slug is listed in the first column.
    """

    # Convert string to list
    line_prefix = True
    if isinstance(slug_list, str):
        slug_list = [slug_list]
        line_prefix = False

    slug_count = 0
    row_count = 0
    for slug in slug_list:
        # The Outreach platform expects underscores
        slug_path = slug.replace(' ', '_')
        url = f"{base_url}/{level}/{slug_path}/{target}.json"
        
        # Get output from URL
        json_data = requests.get(url, headers=HEADERS, timeout=timeout)
        json_data.raise_for_status()    # Trigger error trapping
        data = json_data.json()

        # Print the CSV table, or get the data
        #pdb.set_trace()
        if 'status' in data:
            # Print the URL to download the results, using a browser with credentials
            # This is with parameter 'courses' for campaigns
            # Actually this code is never executed, because a privacy error is triggered.
            print(data['url'])
        elif 'course' in data and target in data['course']:
            # Print the table
            # For parameter 'articles', 'users', 'uploads' for programs
            table = data.get("course", {}).get(target, [])
            
            if not (line_prefix or slug_count):
                # Only print the header once
                # Assume regular table
                # For sparse tables we would need to go twice through the list
                header = ''     # Include extra column with multiple slugs
                if line_prefix: header = 'slug_path' + separator
                for col in table[0]: header += col.replace(separator, '_') + separator
                print(header)

            for row in table:
                line = ''       # Include extra column with multiple slugs
                if line_prefix: line = slug_path + separator
                for col in row:
                    cell_value = str(row[col])
                    if separator in cell_value: cell_value = '"' + cell_value + '"'
                    line += cell_value + separator
                print(line)
                row_count += 1
        else:
            # Show JSON results that can't be represented as a table
            # For parameter 'course' for programs
            print(data)
        slug_count += 1
    print(f'{slug_count} slugs, and {row_count} rows processed', file=sys.stderr)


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
        elif option == '-d':
            base_url = sys.argv.pop(0)
        elif option == '-t':
            timeout = int(sys.argv.pop(0))
        else:
            print(f'Invalid option {option}', file=sys.stderr)

    # P1 - Get program slug
    # A full https URL is accepted, and parsed
    slug = sys.argv.pop(0)
    slug = slug.strip("/")
    slug = slug.split('/campaigns/')

    if len(slug) > 1:
        base_url = slug[0]
        level = 'campaigns'
    
    slug = slug.pop()
    slug = slug.split('/courses/')
    if len(slug) > 1: base_url = slug[0]
    slug = slug.pop().split("/")
    
    if len(slug) > 1:
        # Omit redundant suffixes
        # Program slug, possibly with session
        slug = f'{slug[0]}/{slug[1]}'
    else:
        # Campaign courses
        slug = slug[0]
        
    # P2 - Get the results type
    if sys.argv:
        target = sys.argv.pop(0)
        if target == 'courses':
            # Campaign courses
            level = 'campaigns'

    # P3 - Get the reporting level
    if sys.argv:
        # One of articles, users, uploads, course
        level = sys.argv.pop(0)

    if slug == 'stdin':
        # Get sorted list of program slugs
        inputfile = sys.stdin.read()
        slug = sorted(set(inputfile.splitlines()))
 
    export_dashboard_summary(level, slug, target)

except Exception as error:  
    print(error, file=sys.stderr)
    #raise
