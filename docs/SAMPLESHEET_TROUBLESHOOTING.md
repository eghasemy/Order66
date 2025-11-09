# Generate Samplesheet - Troubleshooting Guide

## Common Issues

### 1. Button Does Nothing

**Symptoms:** Click "Generate Samplesheet" but nothing happens

**Causes & Solutions:**

#### Missing Reference Path
- **Check:** Is the "Reference Genome" field filled in?
- **Solution:** Enter or browse for your reference genome file
- **Look for:** Warning message "⚠️ Please enter or browse for the reference genome path"

#### Missing Folder Path
- **Check:** Is the "Raw Data Folder" field filled in?
- **Solution:** Enter or browse for your raw data folder
- **Look for:** Warning message "⚠️ Please enter or browse for the raw data folder path"

#### JavaScript Error
- **Check:** Open browser console (F12) and look for errors
- **Solution:** Refresh page or clear cache (Ctrl+Shift+R)

### 2. Error: "No files found"

**Symptoms:** Error message saying no .bam or .pod5 files found

**Causes & Solutions:**

#### Wrong Folder
- **Check:** Does the folder actually contain sequencing files?
- **Solution:** Navigate to the correct folder with .bam or .pod5 files
- **Verify:** Click "Scan Folder" first to see if files are detected

#### Wrong Method Selected
- **Check:** ONT method needs .bam or .pod5 files
- **Check:** PacBio method needs .bam files
- **Solution:** Select the correct sequencing method

#### Files in Subdirectories
- **Note:** The function searches recursively
- **If still not found:** Check file permissions

### 3. Error: "Path does not exist"

**Symptoms:** Error about folder or reference path not existing

**Solutions:**

1. **Check for typos** in the path
2. **Use Browse button** instead of typing
3. **Verify path exists:** Run `ls /your/path` in terminal
4. **Check permissions:** Make sure you can access the folder

### 4. Reference File Error

**Symptoms:** Error about reference path

**Common Issues:**

- **Wrong file type:** Must be .fa, .fasta, .fna, or .gz compressed versions
- **File doesn't exist:** Check the path
- **Permissions:** Make sure file is readable

**Solution:**
```bash
# Verify reference file exists
ls -lh /path/to/reference.fasta

# Check it's readable
cat /path/to/reference.fasta | head
```

## Step-by-Step Checklist

Use this checklist to ensure successful samplesheet generation:

- [ ] 1. Enter or browse for **Raw Data Folder**
- [ ] 2. Click **Scan Folder** to verify files are found
- [ ] 3. Confirm file count in scan results
- [ ] 4. Enter or browse for **Reference Genome**
- [ ] 5. Select correct **Sequencing Method** (ONT or PacBio)
- [ ] 6. Click **Generate Samplesheet**
- [ ] 7. Wait for success message
- [ ] 8. Download or use the generated samplesheet

## Expected Behavior

### Normal Workflow

1. **Click Button:**
   - Button text changes to "⏳ Generating..."
   - Button becomes disabled

2. **Success:**
   - Button returns to normal
   - Green success message appears: "✓ Samplesheet generated successfully!"
   - Scan results section shows download link
   - Input method automatically switches to "Use Existing Samplesheet"
   - Path field is automatically filled

3. **Failure:**
   - Button returns to normal
   - Red error message appears with specific problem
   - Review error and fix issue
   - Try again

## Debug Mode

Enable console logging to see what's happening:

1. Open browser developer tools (F12)
2. Go to Console tab
3. Click "Generate Samplesheet"
4. Look for these messages:
   ```
   Generate samplesheet clicked
   Folder: /path/to/folder Reference: /path/to/ref Method: ont
   Sending request to /api/generate_samplesheet
   Response status: 200
   Response data: {...}
   ```

5. If you see errors, note them and check causes above

## Server-Side Debugging

Check server terminal output for messages like:

```
[DEBUG] Generate samplesheet request: folder=..., ref=..., method=...
[DEBUG] Generating samplesheet at: ...
[DEBUG] Samplesheet generated successfully
```

If you see errors in server output:
- Note the full error message
- Check file/folder permissions
- Verify paths are correct

## Still Not Working?

1. **Check browser console** (F12) for JavaScript errors
2. **Check server terminal** for Python errors
3. **Verify prerequisites:**
   - Flask server running
   - Uploads folder exists and is writable
   - Python dependencies installed
4. **Test manually:**
   ```bash
   cd methylong-gui
   python3 test_samplesheet.py
   ```

## Quick Fixes

### Clear and Retry
```bash
# Stop server
Ctrl+C

# Clear any locks
rm -f methylong_data.duckdb.wal

# Restart
python3 app.py
```

### Browser Cache
```
# Hard refresh
Ctrl + Shift + R (Linux/Windows)
Cmd + Shift + R (Mac)
```

### Check Permissions
```bash
# Check folder permissions
ls -ld /path/to/raw/folder

# Check file permissions
ls -l /path/to/reference.fasta

# Fix if needed
chmod 755 /path/to/folder
chmod 644 /path/to/reference.fasta
```

## Success Indicators

You know it worked when:
- ✓ Success message appears in green
- ✓ Download link shows in scan results
- ✓ Input method switches automatically
- ✓ Samplesheet path field is filled
- ✓ No errors in console or terminal

## Contact

If none of these solutions work:
1. Note exact error messages
2. Check browser console (F12)
3. Check server terminal output
4. Review README_DUCKDB.md
5. Check TROUBLESHOOTING.md
