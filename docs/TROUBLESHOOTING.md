# Troubleshooting Guide - methylong-gui v2.0

## Common Issues and Solutions

### 1. Database Lock Error

**Error:**
```
_duckdb.IOException: IO Error: Could not set lock on file
```

**Cause:** Multiple processes trying to access the database simultaneously or Flask debug mode with auto-reloader.

**Solution:** 
✅ **FIXED in v2.0** - The app now uses lazy database initialization and disables Flask auto-reloader.

If you still encounter this:
```bash
# Kill any running instances
pkill -f "python3 app.py"

# Remove lock if necessary
rm -f methylong_data.duckdb.wal

# Restart
python3 app.py
```

### 2. Nextflow Not Found Warning

**Warning:**
```
Warning: Nextflow is not installed or not in PATH
```

**Solution:**
```bash
# Install Nextflow
curl -s https://get.nextflow.io | bash
sudo mv nextflow /usr/local/bin/

# Or add to PATH if already installed
export PATH=$PATH:/path/to/nextflow

# Verify
nextflow -version
```

### 3. Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'duckdb'
```

**Solution:**
```bash
pip3 install -r requirements.txt
```

### 4. Permission Denied on Database

**Error:**
```
Permission denied: 'methylong_data.duckdb'
```

**Solution:**
```bash
# Check permissions
ls -la methylong_data.duckdb

# Fix if needed
chmod 644 methylong_data.duckdb
```

### 5. Pipeline Control Not Working

**Issue:** Pause/Resume/Cancel buttons don't work

**Possible Causes:**
- Pipeline not actually running
- Insufficient permissions to send signals
- Browser didn't load latest JavaScript

**Solutions:**
```bash
# Check if process exists
ps aux | grep nextflow

# Hard refresh browser (Ctrl+Shift+R or Cmd+Shift+R)

# Check browser console for errors (F12)
```

### 6. Data Not Appearing in Viewer

**Issue:** Run completed but no data in Data Viewer

**Possible Causes:**
- Output files not in expected location
- File format doesn't match parser expectations
- Parser encountered errors

**Solutions:**
```bash
# Check output directory structure
ls -R results/<run-id>/

# Check for BED/bedgraph files
find results/<run-id>/ -name "*.bed" -o -name "*.bedgraph"

# Check server logs for parser errors
# Look for "Error parsing" messages

# Manually trigger parsing
python3 -c "
from database import MethylongDB
from file_parser import FileParser

db = MethylongDB('methylong_data.duckdb')
FileParser.scan_and_parse_outputs('results/<run-id>', '<run-id>', db)
"
```

### 7. Steps Not Showing

**Issue:** Pipeline running but no steps displayed

**Possible Causes:**
- Trace file not found
- Nextflow version incompatibility
- Trace file format changed

**Solutions:**
```bash
# Check for trace file
ls -la results/<run-id>/pipeline_info/execution_trace.txt

# Or in work directory
ls -la pipeline_info/execution_trace*.txt

# Check Nextflow version
nextflow -version

# Manually enable trace (add to nextflow command)
nextflow run nf-core/methylong -with-trace
```

### 8. High Memory Usage

**Issue:** DuckDB consuming lots of memory

**Solutions:**
```python
# In database.py, you can limit memory
import duckdb

conn = duckdb.connect(db_path, config={'memory_limit': '2GB'})
```

### 9. Slow Queries

**Issue:** Data queries taking too long

**Solutions:**
```sql
-- Check if indexes exist
SELECT * FROM duckdb_indexes();

-- Recreate indexes if needed
-- (database.py already creates them on initialization)

-- For large datasets, limit results
SELECT * FROM modkit_pileup_results 
WHERE chromosome = 'chr1' 
LIMIT 1000;
```

### 10. Port Already in Use

**Error:**
```
Address already in use
```

**Solution:**
```bash
# Find process using port 5000
lsof -i :5000

# Kill it
kill -9 <PID>

# Or use different port
# Edit app.py, change: app.run(..., port=5001)
```

## Debug Mode

### Enable Verbose Logging

Add to app.py:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Database Contents

```bash
# Install DuckDB CLI
pip3 install duckdb

# Query database
python3 << EOF
import duckdb
conn = duckdb.connect('methylong_data.duckdb')

# List all runs
print(conn.execute("SELECT * FROM pipeline_runs").fetchall())

# Count records
print(conn.execute("SELECT COUNT(*) FROM modkit_pileup_results").fetchone())

# Check steps
print(conn.execute("SELECT run_id, step_name, status FROM pipeline_steps").fetchall())
EOF
```

### Browser Console

Open browser console (F12) to see:
- JavaScript errors
- Failed API calls
- Network issues
- Console.log messages

### Test API Endpoints

```bash
# Test status endpoint
curl http://localhost:5000/api/database_stats

# Test run list
curl http://localhost:5000/api/list_runs

# Test specific run
curl http://localhost:5000/api/run_status/<run-id>
```

## Performance Tips

### 1. Database Optimization

```sql
-- Analyze tables for query optimization
ANALYZE pipeline_runs;
ANALYZE pipeline_steps;
ANALYZE modkit_pileup_results;
```

### 2. Limit Data Display

Modify JavaScript to show fewer records:
```javascript
// In script.js, change:
displayPileupTable(data.data.slice(0, 100)); // Show first 100
// to:
displayPileupTable(data.data.slice(0, 50)); // Show first 50
```

### 3. Archive Old Runs

```sql
-- Export old runs
COPY (SELECT * FROM pipeline_runs WHERE start_time < '2024-01-01') 
TO 'archived_runs.parquet' (FORMAT PARQUET);

-- Delete archived runs
DELETE FROM pipeline_runs WHERE start_time < '2024-01-01';
```

## Getting Help

1. **Check logs:**
   - Browser console (F12)
   - Server terminal output
   - Nextflow logs in `work/` directory

2. **Verify setup:**
   ```bash
   ./test_setup.sh
   ```

3. **Review documentation:**
   - README_DUCKDB.md
   - DUCKDB_INTEGRATION.md
   - WHATS_NEW_V2.md

4. **GitHub Issues:**
   - nf-core/methylong: https://github.com/nf-core/methylong/issues

5. **Community:**
   - nf-core Slack: https://nf-co.re/join/slack

## Emergency Reset

If nothing works, reset everything:

```bash
# Stop all processes
pkill -f "python3 app.py"
pkill -f nextflow

# Backup current database
cp methylong_data.duckdb methylong_data.duckdb.backup

# Remove database
rm -f methylong_data.duckdb methylong_data.duckdb.wal

# Clear results
rm -rf results/*

# Reinstall dependencies
pip3 install -r requirements.txt --force-reinstall

# Start fresh
python3 app.py
```

## Contact

For persistent issues:
1. Check all documentation files
2. Review error messages carefully
3. Test with minimal configuration
4. Ask in nf-core Slack #methylong channel
