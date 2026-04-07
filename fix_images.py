#!/usr/bin/env python3
"""
Fix broken image links in the offline Omarchy Manual.
Converts remote URLs and fixes relative paths.
"""

import re
from pathlib import Path

DOCS_DIR = Path("/home/glenn/Work/tries/2026-04-06-omarch-docs-offline")

def fix_image_links_in_file(html_file):
    """Fix image links in a single HTML file"""
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # Pattern 1: Remote URLs https://learn.omacom.io/u/filename
    # Replace with ./u/filename
    content = re.sub(
        r'https://learn\.omacom\.io/u/([^"\'\s]+)',
        r'./u/\1',
        content
    )

    # Pattern 2: Relative paths with too many parent directories ../../../../u/
    # These were correct for the original deep directory structure but wrong now
    # Replace with ./u/filename
    content = re.sub(
        r'\.\./\.\./\.\./\.\./u/([^"\'\s]+)',
        r'./u/\1',
        content
    )

    # Pattern 3: Any other relative path to u/ directory should be ./u/
    # Handle cases like ../../u/ or ../../../u/
    content = re.sub(
        r'(?:\.\./)+u/([^"\'\s]+)',
        r'./u/\1',
        content
    )

    # Also fix absolute paths starting with /u/
    content = re.sub(
        r'"/u/([^"\'\s]+)"',
        r'"./u/\1"',
        content
    )

    if content != original_content:
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    print("Fixing image links in all HTML files...")

    html_files = list(DOCS_DIR.glob("*.html"))
    fixed_count = 0

    for html_file in sorted(html_files):
        if fix_image_links_in_file(html_file):
            print(f"  Fixed: {html_file.name}")
            fixed_count += 1

    print(f"\nFixed images in {fixed_count} files")

    # Verify by checking remaining remote URLs
    print("\nVerifying...")
    remaining_remote = 0
    for html_file in html_files:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'learn.omacom.io/u/' in content:
            remaining_remote += 1
            print(f"  Still has remote URLs: {html_file.name}")

    if remaining_remote == 0:
        print("  All remote image URLs have been fixed!")
    else:
        print(f"  {remaining_remote} files still have remote URLs")

if __name__ == '__main__':
    main()
