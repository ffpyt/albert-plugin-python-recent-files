# Search your recent file and folder history in Albert launcher

> An [Albert](https://albertlauncher.github.io/) extension

This Albert plugin implementation includes:
 
1. **Recent Files Access**: Uses to access recently used files (same as the Ulauncher plugin) `Gtk.RecentManager`
2. **Filter Modifiers**: Type these at the start of your query:
    - `d` - Directories only
    - `v` - Video files
    - `a` - Audio files
    - `i` - Image files
    - `f` - Files (excludes directories)

3. **Search Functionality**: Filter results by typing a search term
4. **Actions**:
    - Open the file
    - Copy file path to clipboard
    - Reveal in file manager

5. **Configuration**:
    - Default MIME type filter
    - Result limit

## Usage Examples

- `rf `- Show all recent files
- `rf d `- Show only recent directories
- `rf v movie` - Show recent video files containing "movie" in the path
- `rf i screenshot` - Show recent images with "screenshot" in the path

## TODO: Add Screenshots or GIFs


## Installation

### Requirements

This plugin requires PyGObject (the `gi` module) to access GTK's recent files manager:

```bash
python -m pip install PyGObject
```

# Credits

Credits to [cardoprimo](https://github.com/cardoprimo) for his [ulauncher equivalent](https://github.com/cardoprimo/ulauncher-recent-files) which served as the base for this plugin
