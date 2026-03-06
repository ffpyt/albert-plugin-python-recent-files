# -*- coding: utf-8 -*-
from pathlib import Path, PurePath
from typing import List, Optional, Generator
import fnmatch
import os
import sys
from albert import *


try:
    import gi

    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
except ImportError as e:
    critical(f"Failed to import PyGObject: {e}")
    critical(f"Python version: {sys.version}")
    critical(f"Python executable: {sys.executable}")
    critical(f"Python path: {sys.path}")

    raise ImportError("PyGObject (gi) is required. Install it with: pip install PyGObject")

md_iid = "5.0"
md_version = "0.0.1"
md_name = "Recent-Files"
md_description = "Access recent files"
md_license = "MIT"
md_url = "TODO"
md_readme_url = "TODO"
md_authors = ["@TODO"]
md_maintainers = ["@TODO"]
md_credits = ["@cardoprimo"]
md_platforms = ["Linux"]


def get_mime_type_icon(mime_type: str) -> Icon:
    """Get an appropriate icon based on MIME type"""
    if mime_type in [None, ""]:
        return Icon.theme("text-x-generic")

    # Map MIME types to icon themes
    if mime_type.startswith("image/"):
        return Icon.theme("image-x-generic")
    elif mime_type.startswith("video/"):
        return Icon.theme("video-x-generic")
    elif mime_type.startswith("audio/"):
        return Icon.theme("audio-x-generic")
    elif mime_type.startswith("text/"):
        return Icon.theme("text-x-generic")
    elif "pdf" in mime_type:
        return Icon.theme("application-pdf")
    elif mime_type.startswith("application/"):
        return Icon.theme("application-x-generic")
    elif "directory" in mime_type or "folder" in mime_type:
        return Icon.theme("folder")
    else:
        return Icon.theme("text-x-generic")


def is_path_excluded(path: PurePath, excluded_patterns: List[str]) -> bool:
    """Check if path matches any of the excluded patterns."""
    path_str = str(path)
    for pattern in excluded_patterns:
        # Convert glob pattern to regex and match against full path
        if fnmatch.fnmatch(path_str, pattern) or \
                fnmatch.fnmatch(path_str, f"{pattern}/*") or \
                any(fnmatch.fnmatch(str(p), pattern) for p in path.parents):
            return True
    return False


def search_recent_files(search_term: str = "", mime_type: Optional[str] = None) -> List:
    """
    Search recent files using Gtk.RecentManager

    :param search_term: Search term to filter files by URI
    :param mime_type: MIME type filter (supports wildcards like 'image/*')
    :return: List of recent file items sorted by visit date
    """
    recent_manager = Gtk.RecentManager.get_default()
    recent_files = recent_manager.get_items()  # type: List[Gtk.RecentItem]

    if not recent_files:
        return []

    # Filter by MIME type if specified
    if mime_type is not None:
        type_part, _, subtype_part = mime_type.partition('/')
        filtered_files = []
        for file in recent_files:
            # e.g. "image/png", "application/pdf", "text/plain""
            file_mime = file.get_mime_type()

            if file_mime:
                # Exact match or wildcard match
                if mime_type == file_mime or (subtype_part == '*' and file_mime.startswith(f"{type_part}/")):
                    filtered_files.append(file)
        recent_files = filtered_files

    # Filter by search term
    if search_term:
        search_lower = search_term.lower()
        recent_files = [f for f in recent_files if search_lower in f.get_uri().lower()]

    # Sort by most recently visited
    return sorted(recent_files, key=lambda x: x.get_visited(), reverse=True)


class Plugin(PluginInstance, GeneratorQueryHandler):
    """Albert plugin to access recently used files"""

    def __init__(self):
        PluginInstance.__init__(self)
        GeneratorQueryHandler.__init__(self)

        # Exclusion patterns configuration
        self._exclude_patterns = self.readConfig('exclude_patterns', str)
        if self._exclude_patterns is None:
            self._exclude_patterns = []
            self.writeConfig('exclude_patterns', "")

        # Result limit configuration
        self._limit = self.readConfig('limit', int)
        if self._limit is None:
            self._limit = 50
            self.writeConfig('limit', 50)

    def defaultTrigger(self):
        return "rf "

    @property
    def exclude_patterns(self):
        return self._exclude_patterns

    @exclude_patterns.setter
    def exclude_patterns(self, value):
        excluded_patterns = []
        if value not in [None, ""]:
            excluded_patterns = [
                pattern.strip()
                for pattern in value.split(",")
                if pattern.strip() != ""
            ]
            # Expand user home directory in patterns
            excluded_patterns = [
                os.path.expanduser(pattern)
                for pattern in excluded_patterns
            ]
        self._exclude_patterns = excluded_patterns
        self.writeConfig('exclude_patterns', value)

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        self._limit = value
        self.writeConfig('limit', value)

    def items(self, context: QueryContext) -> Generator[List[Item]]:
        """Generate items for the query"""
        items = []

        try:
            # Parse filter modifiers from query
            query = context.query.strip()
            info(f"Query:{query}")
            mime_filter = None

            # Check for filter modifiers at the start of query
            if query.startswith('d '):
                mime_filter = 'inode/directory'
                query = query[2:].strip()
            elif query.startswith('v '):
                mime_filter = 'video/*'
                query = query[2:].strip()
            elif query.startswith('a '):
                mime_filter = 'audio/*'
                query = query[2:].strip()
            elif query.startswith('i '):
                mime_filter = 'image/*'
                query = query[2:].strip()
            elif query.startswith('f '):
                mime_filter = 'text/*'
                query = query[2:].strip()

            if mime_filter is not None:
                warning(f"Filtering by MIME type: {mime_filter}")

            recent_files = search_recent_files(search_term=query, mime_type=mime_filter)

            if not recent_files:
                items.append(
                    StandardItem(
                        id=self.id(),
                        text="No recent files found",
                        subtext="Try a different search or filter",
                        icon_factory=lambda: Icon.theme("dialog-information"),
                    )
                )
                yield items
                return

            # Filter and limit results
            for recent_file in recent_files:
                if len(items) >= self.limit:
                    break

                uri = recent_file.get_uri()
                display_name = recent_file.get_display_name()
                mime_type = recent_file.get_mime_type()

                # Convert URI to path for local files
                if uri.startswith('file://'):
                    file_path = uri[7:]  # Remove 'file://' prefix
                else:
                    file_path = uri

                # Check if path should be excluded
                if is_path_excluded(PurePath(file_path), self.exclude_patterns):
                    continue

                path_obj = Path(file_path)

                # Create icon factory with proper closure
                def make_icon_factory(mt):
                    return lambda: get_mime_type_icon(mt)

                # Create action callbacks with proper closure
                def make_open_action(p):
                    return lambda: openUrl(f"file://{p}")

                def make_copy_action(p):
                    return lambda: setClipboardText(p)

                def make_reveal_action(p):
                    return lambda: runDetachedProcess(["xdg-open", str(Path(p).parent)])

                # Create item
                items.append(
                    StandardItem(
                        id=uri,
                        text=display_name if display_name else path_obj.name,
                        subtext=f"{file_path} ({mime_type})" if mime_type else file_path,
                        icon_factory=make_icon_factory(mime_type),
                        actions=[
                            Action("open", "Open file", make_open_action(file_path)),
                            Action("copy", "Copy path", make_copy_action(file_path)),
                            Action("reveal", "Show in file manager", make_reveal_action(file_path)),
                        ],
                    )
                )

        except FileNotFoundError as e:
            items.append(
                StandardItem(
                    id=self.id(),
                    text="No recent files found",
                    subtext=str(e),
                    icon_factory=lambda: Icon.theme("dialog-warning"),
                )
            )
        except Exception as e:
            critical(f"Error accessing recent files: {str(e)}")
            items.append(
                StandardItem(
                    id=self.id(),
                    text="Error accessing recent files",
                    subtext=str(e),
                    icon_factory=lambda: Icon.theme("dialog-error"),
                )
            )

        yield items

    def configWidget(self):
        return [
            {
                "type": "lineedit",
                "property": "exclude_patterns",
                "label": "Glob Pattern Exclusion",
                "widget_properties": {
                    "toolTip": "Comma separated list of glob patterns to exclude from the search, e.g. */tmp, ~/dev, *.txt",
                    "placeholderText": "e.g., */tmp, ~/dev, *.txt"
                },
            },
            {
                "type": "spinbox",
                "property": "limit",
                "label": "Maximum number of results",
                "widget_properties": {
                    "toolTip": "Maximum number of recent files to display",
                    "minimum": 1,
                    "maximum": 200,
                },
            },
        ]