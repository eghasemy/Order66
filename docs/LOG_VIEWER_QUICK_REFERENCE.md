# Quick Reference: Viewing Nextflow Logs

## How to View Logs

### For the Current Active Run
1. Look at the **Pipeline Status** section
2. Click the **"📄 View Logs"** button (next to Pause/Resume/Cancel)
3. The log viewer will open and start auto-refreshing

### For Any Previous Run
1. Scroll down to the **Recent Runs** section
2. Find the run you want to inspect
3. Click the **"📄 Log"** button on the right side of the run
4. The log viewer will open with the complete log

## Log Viewer Controls

| Button | Icon | Function |
|--------|------|----------|
| Refresh | 🔄 | Manually reload the log |
| Download | 💾 | Save the log file to your computer |
| Auto-refresh | ▶️/⏸️ | Toggle automatic updates (every 3 seconds) |
| Auto-scroll | ☑️ | Keep scrolling to the bottom as new logs appear |

## Understanding Log Status

**At the top of the log viewer**, you'll see information like:
```
Log file: /path/to/.nextflow.log | Total lines: 1234 | Status: Running
```

- **Log file**: Where the log is stored
- **Total lines**: Number of lines in the log
- **Status**: Whether the pipeline is still running or completed

## Common Log Messages

### Process Started
```
[XXXX-XX-XX XX:XX:XX] Submitted process > PROCESS_NAME (sample_1)
```

### Process Completed
```
[XXXX-XX-XX XX:XX:XX] Completed process > PROCESS_NAME (sample_1)
```

### Error Messages
Look for lines containing:
- `ERROR`
- `Failed`
- `Exception`
- `exit status 1` (or other non-zero numbers)

## Tips

✅ **DO**:
- Use auto-refresh for active runs to see progress in real-time
- Use auto-scroll to follow execution as it happens
- Download logs for failed runs to share with colleagues
- Search (Ctrl+F) for error messages or specific process names

❌ **DON'T**:
- Keep auto-refresh enabled for completed runs (unnecessary load)
- Close the log viewer if you need to investigate an error (open it again from Recent Runs)

## Keyboard Shortcuts

- **Ctrl+F** (or Cmd+F): Search within the log
- **Space**: Scroll down one page
- **Home**: Jump to the beginning
- **End**: Jump to the end

## Troubleshooting

### "Log file not found"
- The pipeline may not have started yet - wait a few seconds
- The log file might be in a different location
- Check that Nextflow is actually running

### Log viewer opens but shows nothing
- Click the **Refresh** button
- Check if auto-refresh is enabled (should show ⏸️)
- The log might actually be empty (very early in execution)

### Log is too large to view
- Use the **Download** button to save it
- Open with a text editor that handles large files
- Or use command-line tools like `tail`, `less`, or `grep`

## Example: Debugging a Failed Run

1. Go to **Recent Runs**
2. Find the failed run (status will be "FAILED")
3. Click **"📄 Log"**
4. Press **End** to jump to the bottom
5. Scroll up to find error messages
6. Look for lines with "ERROR", "Failed", or "exit status"
7. Click **Download** to save the log
8. Share with your team or use for troubleshooting

## Example: Monitoring Active Run

1. Start your pipeline
2. In **Pipeline Status**, click **"📄 View Logs"**
3. Make sure **Auto-refresh** is ON (⏸️)
4. Check **Auto-scroll** checkbox
5. Watch as processes execute in real-time
6. Look for your sample names to track progress

## Getting Help

If you need help interpreting logs:
1. Download the log file
2. Share it with your bioinformatics team
3. Check the nf-core/methylong documentation
4. Visit: https://nf-co.re/methylong/usage
