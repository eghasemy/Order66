# methylong-gui v2.0 - DuckDB Integration Guide

## 🎉 What's New

Version 2.0 adds comprehensive DuckDB database integration for storing ALL pipeline data:

- ✅ Complete pipeline run metadata
- ✅ Step-by-step execution tracking with dependencies
- ✅ Modkit pileup results (full BED/bedgraph content)
- ✅ DMR analysis results
- ✅ Fiber-seq results
- ✅ QC metrics
- ✅ Resource usage per step (CPU, memory)
- ✅ Event audit log
- ✅ **Pipeline control: Pause, Resume, Cancel**

## 🚀 Quick Start

```bash
cd methylong-gui
pip3 install -r requirements.txt
python3 app.py
```

Access at: http://localhost:5000

## 📊 New Features

### 1. Pipeline Control

**Pause Pipeline**
- Click "Pause" button during execution
- Uses SIGSTOP to pause Nextflow process
- Resume anytime

**Resume Pipeline**
- Click "Resume" to continue
- Uses SIGCONT to resume execution

**Cancel Pipeline**
- Click "Cancel" to terminate
- Graceful shutdown (SIGTERM) with force-kill fallback
- Status updated to "cancelled"

### 2. Real-time Step Tracking

View current pipeline step with:
- Step name and type
- Duration
- Resource usage
- Status (pending, running, completed, failed)

### 3. Progress Visualization

- Visual progress bar
- Completed/total steps counter
- Current step display
- Step dependency tracking

### 4. Data Storage

All output files are parsed and stored in DuckDB:

**Modkit Pileup**
- Chromosome, position, methylation %
- Coverage depth
- Modified/unmodified counts
- Queryable by genomic region

**DMR Results**
- Group comparisons
- Methylation differences
- P-values and Q-values
- Statistical significance

**Fiber-seq Data**
- Nucleosome positions
- m6A modifications
- Feature classifications
- Occupancy scores

### 5. Advanced Queries

SQL queries on methylation data:

```sql
-- High methylation regions
SELECT * FROM modkit_pileup_results
WHERE percent_modified > 80 AND coverage > 10
ORDER BY percent_modified DESC;

-- Significant DMRs
SELECT * FROM dmr_results
WHERE pvalue < 0.05 AND ABS(methylation_difference) > 20;

-- Step performance
SELECT step_name, duration_seconds, memory_usage_gb
FROM pipeline_steps
ORDER BY duration_seconds DESC;
```

## 📁 Database Schema

### Core Tables

**pipeline_runs**
- Complete run information
- Status, progress, current step
- Nextflow PID for control
- Parameters as JSON

**pipeline_steps**
- Individual step tracking
- Parent-child relationships
- Resource metrics
- Input/output files

**modkit_pileup_results**
- BED/bedgraph content
- Genomic positions
- Methylation data
- Coverage information

**dmr_results**
- DMR analysis
- Group comparisons
- Statistical values

**fiberseq_results**
- Fiber-seq data
- Nucleosome positions
- m6A modifications

**pipeline_events**
- Audit log
- All events timestamped
- Start, pause, resume, cancel, complete

### Indexes

All tables are indexed for fast queries:
- Genomic position queries
- Run/sample lookups
- Status filtering
- Time-series queries

## 🎯 Using the GUI

### Start a Run

1. Generate or select samplesheet
2. Configure parameters
3. Click "Run Pipeline"
4. Monitor real-time progress

### Control Execution

During execution:
- **Pause**: Temporarily halt (useful for debugging)
- **Resume**: Continue from pause
- **Cancel**: Terminate completely

### View Results

1. Select run from dropdown
2. Choose data type (Pileup/DMR/Fiber-seq)
3. Browse tabular results
4. Filter and analyze

### Monitor Performance

- View step-by-step execution
- Track resource usage
- Identify bottlenecks
- Analyze timing

## 🔍 API Endpoints

### Pipeline Control
```
POST /api/pause_pipeline/<run_id>
POST /api/resume_pipeline/<run_id>
POST /api/cancel_pipeline/<run_id>
```

### Status & Steps
```
GET /api/run_status/<run_id>
GET /api/run_steps/<run_id>
```

### Data Queries
```
GET /api/pileup_data/<run_id>?sample_id=X&chromosome=chr1&start=1000&end=2000
GET /api/dmr_data/<run_id>?dmr_type=population
GET /api/fiberseq_data/<run_id>?sample_id=X
```

### Database
```
GET /api/database_stats
```

## 💡 Python Access

Direct database queries:

```python
from database import MethylongDB

db = MethylongDB('methylong_data.duckdb')

# Query pileup data
data = db.get_pileup_data(
    run_id='xxx',
    chromosome='chr1',
    start_pos=1000000,
    end_pos=2000000
)

# Get pipeline progress
progress = db.get_pipeline_progress('xxx')
print(f"Progress: {progress['progress_percentage']}%")

# Find current step
current = db.get_current_step('xxx')
print(f"Current: {current['step_name']}")

# Query DMRs
dmrs = db.get_dmr_data(run_id='xxx', dmr_type='population')

# Complex SQL query
results = db.conn.execute("""
    SELECT 
        chromosome,
        start_position,
        percent_modified
    FROM modkit_pileup_results
    WHERE percent_modified > 80
    AND coverage > 20
    ORDER BY percent_modified DESC
    LIMIT 10
""").fetchall()
```

## 📈 Performance

- **Indexed queries**: Fast genomic lookups
- **Bulk inserts**: Efficient data loading
- **In-memory option**: Use `:memory:` for testing
- **Parallel safe**: Multiple readers supported

## 🔧 Configuration

### Database Location
Set in `app.py`:
```python
app.config['DB_PATH'] = 'methylong_data.duckdb'
```

### Custom Location
```python
from database import MethylongDB
db = MethylongDB('/custom/path/data.duckdb')
```

## 🐛 Troubleshooting

### Pipeline Won't Pause
- Check PID exists
- Ensure proper permissions
- Verify signal handling

### Data Not Appearing
- Check output directory structure
- Verify file formats match expected
- Check parser logs

### Database Locked
- Only one writer at a time
- Multiple readers OK
- Check for orphaned connections

## 📊 Example Analyses

### Find Highly Methylated CpGs
```sql
SELECT 
    chromosome,
    start_position,
    percent_modified,
    coverage
FROM modkit_pileup_results
WHERE percent_modified > 90
AND coverage >= 10
ORDER BY percent_modified DESC;
```

### Compare DMR Effect Sizes
```sql
SELECT 
    dmr_type,
    AVG(ABS(methylation_difference)) as avg_diff,
    COUNT(*) as dmr_count
FROM dmr_results
WHERE pvalue < 0.05
GROUP BY dmr_type;
```

### Step Performance Analysis
```sql
SELECT 
    step_type,
    COUNT(*) as count,
    AVG(duration_seconds) as avg_duration,
    AVG(memory_usage_gb) as avg_memory
FROM pipeline_steps
WHERE status = 'completed'
GROUP BY step_type
ORDER BY avg_duration DESC;
```

## 🎓 Best Practices

1. **Regular Backups**: Backup `.duckdb` file periodically
2. **Query Optimization**: Use indexes for large datasets
3. **Resource Limits**: Set appropriate memory limits
4. **Data Archival**: Export old runs to free space
5. **Concurrent Access**: Use read-only connections for queries

## 📚 Additional Resources

- [DuckDB Documentation](https://duckdb.org/docs/)
- [nf-core/methylong](https://nf-co.re/methylong)
- [DUCKDB_INTEGRATION.md](DUCKDB_INTEGRATION.md) - Technical details
- [Nextflow Documentation](https://www.nextflow.io/docs/)

## 🆘 Support

Issues or questions:
1. Check logs in browser console (F12)
2. Check server terminal output
3. Review database with DuckDB CLI
4. Check GitHub issues

## 🎉 Summary

You now have:
- ✅ Complete pipeline history in database
- ✅ Real-time monitoring and control
- ✅ Full result data storage
- ✅ Advanced query capabilities
- ✅ Step dependency tracking
- ✅ Resource usage monitoring
- ✅ Event audit trail

**Start analyzing methylation data with full control and persistence!** 🧬
