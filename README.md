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
    - Global exclude patterns
    - Result limit

## Usage Examples

- `rf `- Show all recent files
- `rf d `- Show only recent directories
- `rf v movie` - Show recent video files containing "movie" in the path
- `rf i screenshot` - Show recent images with "screenshot" in the path

## Installation

1. This plugin requires PyGObject (the `gi` module) to access GTK's recent files manager:

```bash
# Activate Albert's virtual environment
source ~/.local/share/albert/python/venv/bin/activate

# Install PyGObject in Albert's venv
pip install PyGObject

# Deactivate the venv
deactivate
```

2. Git clone this repository into your Albert extensions folder:

```bash
git clone https://github.com/ffpyt/albert-plugin-python-recent-files.git ~/.local/share/albert/python/plugins/recent-files
```

3. Restart Albert
4. Enable the plugin under Settings -> Plugins -> Recent-Files 

As of now, this plugin was only tested on Linux (specifically CachyOS 6.19.3-2 running GNOME 49.4 (Wayland)).

# Credits

Credits to [cardoprimo](https://github.com/cardoprimo) for his [ulauncher equivalent](https://github.com/cardoprimo/ulauncher-recent-files) which served as the base for this plugin
