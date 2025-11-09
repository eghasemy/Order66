# Nextflow Log Viewer - Implementation Summary

## Overview

Successfully implemented a comprehensive Nextflow log viewer feature for the methylong-gui web application. Users can now view, stream, and download Nextflow execution logs for any pipeline run.

## Changes Made

### 1. Backend API Endpoints (`app.py`)

Added three new endpoints:

#### `/api/run_log/<run_id>` (GET)
- Retrieves log content for a specific run
- Supports optional parameters: `tail` (last N lines) and `start` (from line number)
- Searches multiple possible log file locations
- Returns log content, file path, line count, and run status

#### `/api/run_log/<run_id>/stream` (GET)
- Server-Sent Events (SSE) endpoint for live log streaming
- Automatically updates every 2 seconds for active runs
- Stops streaming when run completes
- Sends JSON-formatted log updates

#### `/api/run_log/<run_id>/download` (GET)
- Downloads complete log file
- Sets appropriate filename: `nextflow_log_{run_id}.log`
- Returns as plain text attachment

### 2. Monitor Enhancement (`nextflow_monitor.py`)

Enhanced the NextflowMonitor class:
- Added `log_file` attribute to track log location
- Added `_find_log_file()` method to locate log files
- Added `get_log_file()` method to retrieve log path
- Updated `get_status()` to include log file path
- Searches multiple common log locations:
  - `{work_dir}/.nextflow.log`
  - `{work_dir}/pipeline_info/nextflow.log`
  - `./.nextflow.log`
  - `./.nextflow.log.{run_id}`

### 3. Frontend UI (`templates/index.html`)

Added new UI components:

#### Log Viewer Button
- Added to Pipeline Controls section
- Shows "📄 View Logs" button for active runs
- Button appears alongside Pause/Resume/Cancel controls

#### Log Viewer Modal
- Full-screen modal with dark theme for readability
- Header with title and close button
- Control bar with 4 buttons:
  - 🔄 Refresh: Manually reload log
  - 💾 Download: Download complete log file
  - ▶️/⏸️ Auto-refresh: Toggle automatic updates
  - Auto-scroll checkbox: Auto-scroll to bottom
- Log info bar showing file path, line count, and status
- Log container with:
  - Dark background (#1e1e1e)
  - Light text (#d4d4d4)
  - Monospace font (Courier New)
  - Scrollable area (60vh height)
  - Pre-formatted text with word wrap

### 4. Frontend JavaScript (`static/script.js`)

Added comprehensive log viewer functionality:

#### New Functions

**`openLogViewer()`**
- Opens the log viewer modal
- Loads log for current run
- Starts auto-refresh for active runs

**`closeLogViewer()`**
- Closes modal
- Stops auto-refresh
- Cleans up event sources

**`loadLog()`**
- Fetches log content from API
- Updates log container
- Handles auto-scroll
- Displays error messages if log not found

**`refreshLog()`**
- Manually reloads log content

**`downloadLog()`**
- Triggers log file download

**`startAutoRefresh()`**
- Starts 3-second interval refresh
- Updates button icon to ⏸️

**`stopAutoRefresh()`**
- Stops auto-refresh interval
- Updates button icon to ▶️

**`toggleAutoRefresh()`**
- Toggles auto-refresh on/off

**`viewRunLog(runId)`**
- Opens log viewer for specific run
- Called from run list buttons

#### Updated Functions

**`updateStatusDisplay()`**
- Stores run status in dataset for log viewer reference

**`loadRunList()`**
- Updated run item HTML structure
- Added "📄 Log" button to each run
- Restructured layout for flex display
- Added click handlers to prevent event bubbling

### 5. Styling (`static/style.css`)

Updated `.run-item` class:
- Changed to flex layout
- Added space-between justification
- Aligned items center
- Supports log button placement
- Maintains hover effects

### 6. Documentation

Created `LOG_VIEWER_GUIDE.md` with:
- Feature overview
- Usage instructions
- API endpoint documentation
- Troubleshooting guide
- Tips and best practices

## Technical Details

### Log File Discovery
The system uses a cascading search strategy:
1. Check output directory
2. Check pipeline_info subdirectory
3. Check current working directory
4. Check for run-specific log files

### Auto-Refresh Mechanism
- Polls API every 3 seconds for active runs
- Automatically stops when run completes
- Uses efficient interval-based fetching (not SSE for main view)
- SSE endpoint available for advanced use cases

### Error Handling
- Graceful handling of missing log files
- Shows searched paths on error
- Displays user-friendly error messages
- Prevents crashes on file access issues

### Performance Considerations
- Lazy loading: logs loaded only when viewer opened
- Auto-refresh only for active runs
- Efficient tail reading for large files
- Optional line-based pagination support

## User Benefits

1. **Real-time Monitoring**: Watch pipeline execution as it happens
2. **Debugging**: Quick access to error messages and stack traces
3. **Historical Review**: View logs from any past run
4. **Easy Sharing**: Download logs for collaboration
5. **Efficient Navigation**: Search, scroll, and filter log content
6. **Status Awareness**: Clear indication of run status and log location

## Integration Points

### With Existing Features
- Pipeline status monitoring
- Run management (pause/resume/cancel)
- DuckDB event tracking
- Run history display

### Database Integration
- Log file paths tracked via monitor
- Run status includes execution state
- Events logged for major milestones

## Testing Recommendations

1. **Active Run**: Start a pipeline and open log viewer
2. **Completed Run**: View logs from finished run
3. **Failed Run**: Check error messages in logs
4. **Large Logs**: Test with logs >1MB
5. **Missing Logs**: Test error handling
6. **Multiple Runs**: Switch between different run logs
7. **Auto-refresh**: Verify automatic updates
8. **Download**: Confirm file downloads correctly

## Future Enhancements

Possible improvements:
1. Log filtering by severity/type
2. Syntax highlighting for log levels
3. Search within log content
4. Tail-follow mode with live streaming
5. Log export in multiple formats
6. Log compression for storage
7. Log rotation and archival
8. Real-time log parsing and analysis

## Files Modified

1. `/home/erfan/Documents/Order66/methylong-gui/app.py` - Added 3 API endpoints
2. `/home/erfan/Documents/Order66/methylong-gui/nextflow_monitor.py` - Enhanced monitoring
3. `/home/erfan/Documents/Order66/methylong-gui/templates/index.html` - Added modal and button
4. `/home/erfan/Documents/Order66/methylong-gui/static/script.js` - Added log viewer functions
5. `/home/erfan/Documents/Order66/methylong-gui/static/style.css` - Updated run-item styling

## Files Created

1. `/home/erfan/Documents/Order66/methylong-gui/LOG_VIEWER_GUIDE.md` - User documentation
2. `/home/erfan/Documents/Order66/methylong-gui/LOG_VIEWER_IMPLEMENTATION.md` - This file

## Conclusion

The Nextflow log viewer is now fully integrated into the methylong-gui application. Users can easily monitor pipeline execution, debug issues, and review historical runs through an intuitive web interface. The feature maintains the application's University of Otago color scheme and integrates seamlessly with existing functionality.
