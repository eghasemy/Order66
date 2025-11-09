# Testing the Nextflow Log Viewer

## Prerequisites

Before testing, ensure:
1. The application is running: `./start.sh`
2. Nextflow is installed and in PATH
3. You have access to test data or can generate a samplesheet

## Test Scenarios

### Test 1: View Logs for Active Run ✅

**Steps:**
1. Start the application
2. Configure a pipeline run with test data
3. Click "Run Pipeline"
4. Wait for the run to start (status: "running")
5. Click the **"📄 View Logs"** button in Pipeline Controls
6. Verify the log viewer modal opens
7. Confirm you can see Nextflow log output
8. Check that auto-refresh is ON (⏸️ icon)
9. Verify auto-scroll works (new lines appear at bottom)

**Expected Result:**
- Modal opens with dark-themed log viewer
- Log content is visible and updating every 3 seconds
- Auto-scroll keeps view at bottom
- Status shows "Running"

### Test 2: Manual Refresh ✅

**Steps:**
1. With log viewer open for active run
2. Click the **🔄 Refresh** button
3. Observe the log content

**Expected Result:**
- Log content updates immediately
- Latest entries appear
- Scroll position maintained (unless auto-scroll is on)

### Test 3: Download Log ✅

**Steps:**
1. With log viewer open
2. Click the **💾 Download** button
3. Check your downloads folder

**Expected Result:**
- File downloads: `nextflow_log_{run_id}.log`
- File contains complete log content
- File is readable in text editor

### Test 4: Toggle Auto-Refresh ✅

**Steps:**
1. With log viewer open for active run
2. Click **Auto-refresh** button (should show ⏸️)
3. Wait 5 seconds, observe log
4. Click **Auto-refresh** again (should show ▶️)
5. Wait 5 seconds, observe log

**Expected Result:**
- When ⏸️: log updates automatically
- When ▶️: log does NOT update automatically
- Icon changes correctly with each toggle

### Test 5: Auto-Scroll Toggle ✅

**Steps:**
1. With log viewer open for active run
2. Scroll to middle of log
3. Uncheck **Auto-scroll** checkbox
4. Wait for log to update
5. Check **Auto-scroll** checkbox
6. Wait for log to update

**Expected Result:**
- Unchecked: scroll position stays where you left it
- Checked: scroll jumps to bottom when new content arrives

### Test 6: View Log from Recent Runs ✅

**Steps:**
1. Complete a pipeline run (or wait for one to finish)
2. Scroll to **Recent Runs** section
3. Find the completed run
4. Click the **"📄 Log"** button
5. Verify log viewer opens

**Expected Result:**
- Modal opens with complete log
- All log content is visible
- Auto-refresh is OFF (▶️)
- Status shows "Completed"

### Test 7: View Log for Failed Run ✅

**Steps:**
1. Trigger a pipeline failure (e.g., invalid reference path)
2. Wait for run to fail
3. Click **"📄 Log"** in Recent Runs
4. Scroll to bottom of log
5. Look for error messages

**Expected Result:**
- Modal opens with failed run log
- Error messages visible at end
- Can identify cause of failure
- Download button works

### Test 8: Multiple Run Logs ✅

**Steps:**
1. Complete at least 2 pipeline runs
2. View log for first run
3. Close log viewer
4. View log for second run
5. Verify correct log is shown

**Expected Result:**
- Each run shows its own log
- No mixing of log content
- Run ID displayed correctly in info bar

### Test 9: Large Log File ✅

**Steps:**
1. Run a pipeline that generates large log (>10MB)
2. Open log viewer
3. Test scrolling performance
4. Test download

**Expected Result:**
- Log loads (may take a few seconds)
- Scrolling is smooth
- Download works correctly
- No browser crashes

### Test 10: Log Not Found Error ✅

**Steps:**
1. Manually delete a run's log file
2. Try to view that run's log
3. Observe error message

**Expected Result:**
- Error message: "Log file not found"
- Lists searched paths
- No application crash

### Test 11: Close and Reopen ✅

**Steps:**
1. Open log viewer
2. Close it (X button)
3. Reopen log viewer
4. Verify it works

**Expected Result:**
- Modal closes completely
- Auto-refresh stops
- Reopening works normally
- Previous state doesn't interfere

### Test 12: Browser Search ✅

**Steps:**
1. Open log viewer with substantial log
2. Press Ctrl+F (or Cmd+F)
3. Search for "ERROR" or process name
4. Navigate through results

**Expected Result:**
- Browser search works normally
- Can find text in log
- Highlighting works
- Can navigate matches

## Performance Tests

### Large Log (>100MB)
- Use `tail` parameter: `/api/run_log/{run_id}?tail=1000`
- Should load quickly
- Shows last 1000 lines only

### Many Runs (>50)
- Recent Runs list should scroll
- Log buttons work for all runs
- No performance degradation

### Long-Running Pipeline (>24 hours)
- Auto-refresh continues working
- Memory usage stays reasonable
- Can view at any time during execution

## Edge Cases

### No Nextflow Log Yet
- Pipeline just started
- Log file not created
- Should show "Log file not found" initially
- Refresh button allows retry

### Pipeline Paused
- Log viewer should still work
- Shows log up to pause point
- Auto-refresh continues (for resume)

### Network Issues
- Failed fetch shows error
- Retry with refresh button works
- No data loss

## Browser Compatibility

Test in:
- ✅ Chrome/Chromium
- ✅ Firefox
- ✅ Safari
- ✅ Edge

## Mobile Testing (Optional)

While primarily for desktop:
- Modal should be responsive
- Buttons should be tappable
- Log should be scrollable

## Command Line Verification

You can also test the API directly:

```bash
# Get log for a run
curl http://localhost:5000/api/run_log/{run_id}

# Get last 50 lines
curl http://localhost:5000/api/run_log/{run_id}?tail=50

# Download log
curl http://localhost:5000/api/run_log/{run_id}/download -o test.log
```

## Troubleshooting Tests

If tests fail:

1. **Check Console**: Open browser DevTools (F12), check Console tab for errors
2. **Check Network**: Look at Network tab to see API responses
3. **Check Backend**: Look at Flask terminal output for Python errors
4. **Check File System**: Verify log files actually exist in expected locations
5. **Check Permissions**: Ensure application can read log files

## Reporting Issues

When reporting issues, include:
- Test scenario that failed
- Browser and version
- Error messages (console and backend)
- Run ID
- Expected vs actual behavior
- Screenshots if applicable

## Success Criteria

All tests should pass with:
- ✅ No JavaScript errors
- ✅ No Python exceptions
- ✅ Correct log content displayed
- ✅ All buttons functional
- ✅ Smooth user experience
- ✅ Responsive UI
- ✅ Accurate status information

## Next Steps After Testing

1. Document any issues found
2. Test with real methylong pipeline runs
3. Gather user feedback
4. Consider additional features based on usage patterns
