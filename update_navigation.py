#!/usr/bin/env python3
"""
Update the offline Omarchy Manual with the correct Table of Contents order
from the live website.
"""

import re
from pathlib import Path

DOCS_DIR = Path("/home/glenn/Work/tries/2026-04-06-omarch-docs-offline")

# Correct page order from the live website Table of Contents (List view)
# Format: (filename, title, is_section)
CORRECT_ORDER = [
    ("welcome-to-omarchy", "Welcome to Omarchy", False),
    ("the-basics", "The Basics", True),  # section
    ("getting-started", "Getting Started", False),
    ("navigation", "Navigation", False),
    ("themes", "Themes", False),
    ("universal-clipboard", "Universal clipboard", False),
    ("hotkeys", "Hotkeys", False),
    ("the-applications", "The Applications", True),  # section
    ("terminal", "Terminal", False),
    ("neovim", "Neovim", False),
    ("ai", "AI", False),
    ("development-tools", "Development Tools", False),
    ("shell-tools", "Shell Tools", False),
    ("shell-functions", "Shell Functions", False),
    ("tuis", "TUIs", False),
    ("guis", "GUIs", False),
    ("commercial", "Commercial", False),
    ("filling-out-pdfs", "Filling out PDFs", False),
    ("web-apps", "Web Apps", False),
    ("gaming", "Gaming", False),
    ("windows-vm", "Windows VM", False),
    ("other-packages", "Other Packages", False),
    ("configuration", "Configuration", True),  # section
    ("updates", "Updates", False),
    ("dotfiles", "Dotfiles", False),
    ("monitors", "Monitors", False),
    ("keyboard-mouse-trackpad", "Keyboard, Mouse, Trackpad", False),
    ("system-sleep", "System sleep", False),
    ("fingerprint-fido2-authentication", "Fingerprint & Fido2 authentication", False),
    ("fonts", "Fonts", False),
    ("backgrounds", "Backgrounds", False),
    ("prompt", "Prompt", False),
    ("common-tweaks", "Common tweaks", False),
    ("extra-themes", "Extra themes", False),
    ("making-your-own-theme", "Making your own theme", False),
    ("the-rest", "The Rest", True),  # section
    ("manual-installation", "Manual installation", False),
    ("mac-support", "Mac Support", False),
    ("troubleshooting", "Troubleshooting", False),
    ("faq", "FAQ", False),
    ("system-snapshots", "System snapshots", False),
    ("security", "Security", False),
    ("omarchy-on", "Omarchy on...", False),
]

# Map filename to its position for prev/next links
PAGE_ORDER = {item[0]: idx for idx, item in enumerate(CORRECT_ORDER) if not item[2]}

def build_navigation(current_filename=None):
    """Build the sidebar navigation HTML with correct order"""
    nav = ['<div class="sidebar-header">',
           '<h1 class="sidebar-title">The Omarchy Manual</h1>',
           '<span class="sidebar-author">by DHH</span>',
           '</div>',
           '<ul class="nav-list">']
    
    for filename, title, is_section in CORRECT_ORDER:
        if is_section:
            nav.append(f'<li class="nav-section">{title}</li>')
        else:
            # Shorten long titles
            display_title = title if len(title) <= 35 else title[:32] + '...'
            active = ' active' if current_filename == filename else ''
            nav.append(f'<li class="nav-item"><a class="nav-link{active}" href="./{filename}.html">{display_title}</a></li>')
    
    nav.append('</ul>')
    return '\n'.join(nav)

def update_page_nav_links(content, current_filename):
    """Update prev/next navigation links for a page"""
    # Get list of pages only (not sections) in order
    pages_only = [(f, t) for f, t, is_sec in CORRECT_ORDER if not is_sec]
    
    # Find current page index
    current_idx = None
    for idx, (filename, title) in enumerate(pages_only):
        if filename == current_filename:
            current_idx = idx
            break
    
    if current_idx is None:
        return content
    
    # Get prev and next
    prev_link = pages_only[current_idx - 1] if current_idx > 0 else None
    next_link = pages_only[current_idx + 1] if current_idx < len(pages_only) - 1 else None
    
    # Build new page-nav HTML
    page_nav_html = '<div class="page-nav">'
    if prev_link:
        prev_filename, prev_title = prev_link
        display_prev = prev_title if len(prev_title) <= 30 else prev_title[:27] + '...'
        page_nav_html += f'<a href="./{prev_filename}.html" class="page-nav-prev">{display_prev}</a>'
    else:
        page_nav_html += '<span></span>'
    
    if next_link:
        next_filename, next_title = next_link
        display_next = next_title if len(next_title) <= 30 else next_title[:27] + '...'
        page_nav_html += f'<a href="./{next_filename}.html" class="page-nav-next">{display_next}</a>'
    else:
        page_nav_html += '<span></span>'
    
    page_nav_html += '</div>'
    
    # Replace existing page-nav
    content = re.sub(
        r'<div class="page-nav">.*?</div>',
        page_nav_html,
        content,
        flags=re.DOTALL
    )
    
    return content

def update_file(filename):
    """Update a single HTML file with correct navigation"""
    filepath = DOCS_DIR / f"{filename}.html"
    if not filepath.exists():
        print(f"  Warning: {filepath} not found")
        return False
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Build new navigation
    nav_html = build_navigation(filename)
    
    # Replace the navigation section
    # Find and replace the nav-list section
    content = re.sub(
        r'<div class="sidebar-header">.*?</div>\s*<ul class="nav-list">.*?</ul>',
        nav_html,
        content,
        flags=re.DOTALL
    )
    
    # Update prev/next links
    content = update_page_nav_links(content, filename)
    
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    print("Updating Omarchy Manual with correct Table of Contents order...")
    print()
    
    updated_count = 0
    
    # Update all content pages
    for filename, title, is_section in CORRECT_ORDER:
        if not is_section:
            if update_file(filename):
                print(f"  Updated: {filename}.html")
                updated_count += 1
    
    # Also update index.html with navigation but keep its content
    index_path = DOCS_DIR / "index.html"
    if index_path.exists():
        with open(index_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        nav_html = build_navigation()
        
        # Replace navigation in index.html
        content = re.sub(
            r'<div class="sidebar-header">.*?</div>\s*<ul class="nav-list">.*?</ul>',
            nav_html,
            content,
            flags=re.DOTALL
        )
        
        if content != original:
            with open(index_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  Updated: index.html")
            updated_count += 1
    
    print()
    print(f"Updated {updated_count} files with correct navigation order")
    print()
    print("Navigation structure:")
    for filename, title, is_section in CORRECT_ORDER:
        if is_section:
            print(f"\n  [{title}]")
        else:
            print(f"    - {title}")

if __name__ == '__main__':
    main()
