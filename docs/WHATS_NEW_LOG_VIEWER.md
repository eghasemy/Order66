# 🎉 What's New: Nextflow Log Viewer

## New in Version 3.1

We're excited to introduce the **Nextflow Log Viewer** - a powerful new feature that lets you monitor and debug your pipeline runs directly from the web interface!

## 📄 What Can You Do?

### 1. Watch Your Pipeline in Real-Time
No more switching to the terminal! Now you can:
- See exactly what Nextflow is doing **right now**
- Watch processes start and complete
- Monitor resource usage
- Catch errors as they happen

### 2. Review Any Run's Logs
- Check logs from **completed runs** to see what happened
- Debug **failed runs** to find out what went wrong
- Compare logs between different runs
- Learn from successful runs

### 3. Easy Access
- **For active runs**: Click "📄 View Logs" next to Pause/Resume buttons
- **For any run**: Click "📄 Log" in the Recent Runs list

## 🎨 What Does It Look Like?

The log viewer features:
- **Dark theme** - Easy on the eyes for long analysis sessions
- **Monospace font** - Perfect for reading technical logs
- **Large viewing area** - See lots of log content at once
- **Smooth scrolling** - Navigate through logs effortlessly

## 🚀 Key Features

### Auto-Refresh (for Active Runs)
- Updates every 3 seconds automatically
- No need to click refresh constantly
- Toggle on/off with one click

### Auto-Scroll
- Automatically follows new log output
- Like `tail -f` but in your browser
- Can be disabled if you want to look at earlier logs

### Download
- Save the complete log file to your computer
- Share with colleagues or support team
- Keep for your records

### Manual Refresh
- Update the log content on demand
- Useful for completed runs
- One click to see latest content

## 💡 Common Uses

### "Is My Pipeline Still Running?"
✅ Open the log viewer and check if new lines are appearing

### "Why Did My Pipeline Fail?"
✅ Open the log viewer, scroll to the bottom, and read the error message

### "How Long Will This Take?"
✅ Watch the log to see which step is running and how many are left

### "What Samples Are Being Processed?"
✅ The log shows each sample as it starts processing

### "Did the Pipeline Use My Settings Correctly?"
✅ Check the log for parameter confirmation messages

## 📱 How to Use It

### Monitoring an Active Run:
1. Start your pipeline run
2. Click **"📄 View Logs"** in Pipeline Status section
3. Check **Auto-scroll** checkbox
4. Watch your pipeline execute in real-time!

### Debugging a Failed Run:
1. Find the failed run in **Recent Runs**
2. Click **"📄 Log"** button
3. Press **End** key to jump to the bottom
4. Read the error messages
5. Click **Download** to save the log
6. Share with your team for help

### Reviewing a Completed Run:
1. Go to **Recent Runs**
2. Find the completed run
3. Click **"📄 Log"**
4. Use **Ctrl+F** to search for specific information
5. Review what happened during execution

## 🎓 Learning Tips

### Understanding Nextflow
The logs show you:
- How Nextflow manages workflow execution
- The order processes run in
- How work directories are organized
- Resource allocation for each process

### Finding Process Names
Look for lines like:
```
[XXXX-XX-XX XX:XX:XX] Submitted process > DORADO_BASECALL (sample1)
```

### Identifying Errors
Search for:
- `ERROR`
- `Failed`
- `exit status 1`
- `Exception`

## 🔧 Troubleshooting

### "Log file not found"
- Wait a few seconds after starting the pipeline
- Click **Refresh** to check again
- The pipeline might not have started yet

### "Log isn't updating"
- Check that **Auto-refresh** is enabled (⏸️ icon)
- Verify the pipeline is still running
- Click **Refresh** manually

### "Log is too long to view"
- Use the **Download** button
- Open in your favorite text editor
- Or use command-line tools like `less` or `grep`

## ⚡ Pro Tips

1. **For overnight runs**: Check the log before leaving to ensure everything started correctly
2. **For debugging**: Download the log and use `grep ERROR` to find all errors
3. **For learning**: Watch a successful run to understand the workflow
4. **For sharing**: Download logs to attach to support requests
5. **For comparisons**: Open logs from multiple runs in separate windows

## 🎯 Quick Actions

| I Want To... | What To Do |
|--------------|------------|
| See what's happening right now | Click "📄 View Logs" and enable Auto-scroll |
| Find an error message | Open log, press End key, scroll up |
| Save a log for later | Click the 💾 Download button |
| Check if pipeline is stuck | Watch for new log lines (should update every few seconds) |
| Search for specific text | Open log, press Ctrl+F, type search term |
| Stop watching active run | Click X to close, or disable Auto-refresh |

## 🆕 What This Replaces

### Before (Old Way):
```bash
# Had to use terminal commands
tail -f .nextflow.log
# Or check files manually
less .nextflow.log
```

### Now (New Way):
- Click a button 🖱️
- Watch in your browser 🌐
- Download with one click 💾
- Share easily with anyone 🤝

## 🎊 Benefits for Your Team

### For Bioinformaticians
- Debug faster with easy log access
- No need to SSH into servers
- Share logs easily with colleagues

### For Lab Managers
- Check run status without technical knowledge
- Monitor progress from anywhere
- Verify runs completed successfully

### For IT Support
- Users can send you complete logs
- Easier to diagnose issues remotely
- Better collaboration on problems

### For Students/Trainees
- Learn how Nextflow works
- See pipeline execution in action
- Understand error messages better

## 📚 Want to Learn More?

Check out these guides:
- **LOG_VIEWER_GUIDE.md** - Complete detailed guide
- **LOG_VIEWER_QUICK_REFERENCE.md** - Quick lookup reference
- **README.md** - Updated with log viewer info

## 🎉 Give It a Try!

The next time you run the methylong pipeline:
1. Click "📄 View Logs"
2. Watch your pipeline execute
3. Experience the convenience!

---

**Have feedback?** Let us know what you think of the new log viewer feature!

**Found a bug?** Check the troubleshooting guide or report it to your administrator.

**Want more features?** See LOG_VIEWER_FEATURE_SUMMARY.md for potential future enhancements.
