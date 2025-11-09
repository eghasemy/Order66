# File/Folder Browser Feature

## Overview

Version 2.0 now includes a built-in file and folder browser, eliminating the need to manually type paths.

## Features

✅ **Folder Browser** - Browse and select directories
✅ **File Browser** - Browse and select specific files  
✅ **File Type Filtering** - Automatically filters by relevant extensions
✅ **Navigation** - Easy navigation with up/home buttons
✅ **Visual Interface** - Clean, intuitive modal dialog

## Usage

### Browsing for Raw Data Folder

1. In the "Input Samplesheet" section
2. Under "Generate from Folder"
3. Click the **📁 Browse** button next to "Raw Data Folder"
4. Navigate through directories by clicking folder names
5. Click **⬆️ Up** to go up one level
6. Click **🏠 Home** to go to your home directory
7. The current folder is automatically selected
8. Click **Select** to confirm

### Browsing for Reference Genome

1. Click the **📄 Browse** button next to "Reference Genome"
2. Navigate to your reference directory
3. **Only** `.fa`, `.fasta`, `.fna`, and `.gz` versions are shown
4. Click on a file to select it (it will highlight)
5. Click **Select** to confirm

### Browsing for Samplesheet

1. Select "Use Existing Samplesheet" input method
2. Click the **📄 Browse** button next to "Samplesheet Path"
3. Navigate to your samplesheet location
4. **Only** `.csv` files are shown
5. Click on the file to select it
6. Click **Select** to confirm

## Features

### Auto-Filtering

The file browser automatically filters files based on context:

- **Reference Genome**: Shows only `.fa`, `.fasta`, `.fna`, `.fa.gz`, `.fasta.gz`
- **Samplesheet**: Shows only `.csv` files
- **Folders**: Always shows all folders for navigation

### Smart Defaults

- Opens to current path if one is set in the input field
- Otherwise opens to your home directory
- For files, opens to the parent directory if a file path is set

### Visual Indicators

- 📁 Folders are marked with folder icon
- 📄 Files are marked with document icon
- File sizes are shown for regular files
- Selected files/folders are highlighted in blue

## Navigation

- **Click Folder**: Navigate into that folder
- **⬆️ Up Button**: Go up one directory level
- **🏠 Home Button**: Jump to home directory
- **Current Path**: Shows where you are (read-only)
- **Selected**: Shows what you've selected

## Tips

### Quick Selection

- For folders: The current directory is always selected by default
- For files: Click any visible file to select it

### Keyboard Shortcuts

While the modal is open:
- **Esc**: Close browser (cancel)
- **Enter** (when file selected): Confirm selection

### Security

By default, you can browse your entire file system. To restrict to home directory only, uncomment the security check in `app.py` line ~220:

```python
home = os.path.expanduser('~')
if not os.path.abspath(path).startswith(home):
    return jsonify({'error': 'Access denied'}), 403
```

### Hidden Files

To show/hide hidden files (files starting with `.`), uncomment in `app.py` line ~235:

```python
if item.startswith('.'):
    continue
```

## API Endpoint

The browser uses a new API endpoint:

```
POST /api/list_directory
Body: {"path": "/some/path"}

Response: {
    "current_path": "/some/path",
    "parent_path": "/some",
    "items": [
        {
            "name": "folder1",
            "path": "/some/path/folder1",
            "is_dir": true,
            "size": null,
            "modified": "2024-01-01T12:00:00"
        },
        {
            "name": "file.txt",
            "path": "/some/path/file.txt",
            "is_dir": false,
            "size": 1024,
            "modified": "2024-01-01T12:00:00"
        }
    ]
}
```

## Example Workflow

### Complete Workflow with Browser

1. Click **📁 Browse** for raw data folder
2. Navigate to `/data/nanopore_runs/experiment1/`
3. Click **Select**
4. Click **📄 Browse** for reference genome
5. Navigate to `/references/genomes/`
6. Click on `hg38.fasta.gz`
7. Click **Select**
8. Click **Scan Folder** to verify files
9. Continue with pipeline as normal

## Troubleshooting

### Can't See Any Files

- Check you're in the right directory
- For file browsers, check file extensions match
- Try refreshing by clicking into a folder and back

### Permission Denied

- Some system directories require elevated permissions
- Navigate to a directory you own (e.g., home directory)
- Check file/folder permissions with `ls -la`

### Modal Won't Close

- Click the **X** in the top-right
- Click **Cancel** button
- Press **Esc** key
- Refresh the page if stuck

### Path Not Working After Selection

- Verify the selected path is correct
- Check file/folder actually exists
- Try typing the path manually if browser fails

## Benefits Over Manual Entry

✅ **No Typos** - Click instead of type
✅ **Visual Navigation** - See folder structure  
✅ **File Discovery** - Browse to find files
✅ **Auto-Filtering** - Only see relevant files
✅ **Path Validation** - Only select what exists
✅ **Faster** - Navigate quickly with clicks

## Technical Details

### Frontend

- Pure JavaScript (no dependencies)
- Modal overlay with backdrop
- Responsive design
- Keyboard accessible

### Backend

- Flask endpoint for directory listing
- Security checks (optional)
- Error handling for permissions
- Sorts folders before files

### Styling

- Matches existing GUI theme
- Hover effects for items
- Selection highlighting
- Responsive sizing

## Future Enhancements

Potential improvements:
- Search within directories
- Recent paths dropdown
- Bookmarks/favorites
- Breadcrumb navigation
- Multi-file selection
- Drag-and-drop support

## Summary

The file/folder browser makes it easy to:
- Select input folders without typing
- Choose reference genomes from your collection
- Pick samplesheets from previous runs
- Navigate your file system visually
- Avoid path entry errors

**Try it now - click any 📁 Browse or 📄 Browse button!**
