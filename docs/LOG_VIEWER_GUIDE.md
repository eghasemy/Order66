# Nextflow Log Viewer Guide

## Overview

The Log Viewer feature allows you to view Nextflow execution logs for any pipeline run, including live streaming for active runs.

## Features

### 1. View Logs for Any Run
- **From Active Run**: Click the "📄 View Logs" button in the Pipeline Controls section
- **From Run List**: Click the "📄 Log" button next to any run in the Recent Runs list

### 2. Live Log Streaming
For active runs (status: running or queued):
- Logs are automatically refreshed every 3 seconds
- Auto-scroll keeps you at the bottom of the log
- Real-time updates as Nextflow generates new log entries

### 3. Log Viewer Controls

#### Refresh Button
- Manually reload the log content
- Useful for checking updates without waiting for auto-refresh

#### Download Button
- Download the complete log file
- Saved as `nextflow_log_{run_id}.log`

#### Auto-refresh Toggle
- ▶️ = Auto-refresh is OFF
- ⏸️ = Auto-refresh is ON (refreshes every 3 seconds)
- Click to toggle on/off

#### Auto-scroll Checkbox
- When checked: automatically scrolls to the bottom when new content arrives
- When unchecked: maintains your current scroll position

## Log File Locations

The system searches for Nextflow logs in the following locations (in order):
1. `{output_directory}/.nextflow.log`
2. `{output_directory}/pipeline_info/nextflow.log`
3. `./.nextflow.log` (current working directory)
4. `./.nextflow.log.{run_id}`

## API Endpoints

### Get Log Content
```
GET /api/run_log/<run_id>
```

Query parameters:
- `tail`: Return only last N lines
- `start`: Start from line number

Response:
```json
{
  "log": "log content...",
  "log_file": "/path/to/log",
  "total_lines": 1234,
  "start_line": 0,
  "is_running": true
}
```

### Stream Log (Server-Sent Events)
```
GET /api/run_log/<run_id>/stream
```

Returns a stream of log updates for active runs.

### Download Log File
```
GET /api/run_log/<run_id>/download
```

Downloads the complete log file.

## Usage Examples

### Example 1: Monitor Active Run
1. Start a pipeline run
2. Click "📄 View Logs" in the Pipeline Controls
3. Log viewer opens with auto-refresh enabled
4. Watch as Nextflow processes execute in real-time

### Example 2: Review Completed Run
1. Go to the Recent Runs section
2. Find the completed run you want to review
3. Click "📄 Log" button
4. Browse through the complete execution log
5. Use Ctrl+F to search for specific errors or messages

### Example 3: Debugging Failed Run
1. Identify the failed run in the Recent Runs list
2. Click "📄 Log" to open the log viewer
3. Scroll to the end to see error messages
4. Use the Download button to save the log for analysis
5. Share the log with your team for troubleshooting

## Log Content

The Nextflow log contains:
- Pipeline execution timeline
- Process submissions and completions
- Resource usage information
- Error messages and stack traces
- Workflow event details
- Cache information

## Tips

1. **For Active Runs**: Enable auto-refresh and auto-scroll to follow execution in real-time
2. **For Completed Runs**: Disable auto-refresh to save resources
3. **Searching**: Use browser search (Ctrl+F or Cmd+F) to find specific errors or processes
4. **Large Logs**: Download the log file and use a text editor with better search capabilities
5. **Sharing Logs**: Use the Download button to get a file you can share with others

## Troubleshooting

### "Log file not found"
- The Nextflow process may not have started yet
- Wait a few seconds and refresh
- Check that the output directory exists
- Verify Nextflow is actually running

### Log Not Updating
- Check if auto-refresh is enabled (⏸️ icon)
- Verify the run is still active
- Manually click Refresh to check for updates
- Check browser console for errors

### Large Log Files
- Very large logs (>100MB) may be slow to load
- Consider using the `tail` parameter to view only recent lines
- Download the log and use external tools for analysis

## Integration with DuckDB

All pipeline events, including log file paths, are tracked in the DuckDB database:
- Run status includes reference to log location
- Pipeline events log major milestones
- Log viewing is linked to run monitoring

## Color Scheme

The log viewer uses a dark theme optimized for reading logs:
- Background: `#1e1e1e` (dark gray)
- Text: `#d4d4d4` (light gray)
- Monospace font: Courier New
- Line height: 1.4 for readability
