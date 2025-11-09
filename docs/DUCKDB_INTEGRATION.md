# DuckDB Integration Update - methylong-gui v2.0

## Overview

The methylong-gui has been significantly enhanced with DuckDB integration for comprehensive data storage and analysis capabilities.

## What Was Added

### 1. Database Integration (`database.py`)
- Comprehensive DuckDB schema for storing:
  - Pipeline runs metadata
  - Step-by-step execution tracking
  - Sample information
  - Modkit pileup results (BED/bedgraph content)
  - DMR analysis results
  - Fiber-seq results
  - QC metrics
  - Step dependencies and relationships
  - Pipeline events log

### 2. File Parser (`file_parser.py`)
- Automatic parsing of pipeline outputs:
  - Modkit pileup BED/bedgraph files
  - DSS DMR results
  - Fiber-seq BED files
- Bulk insertion into DuckDB
- Metadata extraction from filenames

### 3. Pipeline Monitor (`nextflow_monitor.py`)
- Real-time pipeline monitoring
- Nextflow trace file parsing
- Step tracking with dependencies
- Resource usage monitoring (CPU, memory)
- **Pipeline control features:**
  - Pause pipeline (SIGSTOP)
  - Resume pipeline (SIGCONT)
  - Cancel pipeline (SIGTERM/SIGKILL)

### 4. Enhanced Web Application (`app.py`)
- Integration with all new modules
- New API endpoints for:
  - Pipeline control (pause/resume/cancel)
  - Step information retrieval
  - Pileup data queries
  - DMR data queries
  - Fiber-seq data queries
  - Database statistics

## Database Schema

### Key Tables

#### pipeline_runs
- Stores overall run information
- Tracks status, progress, current step
- Links to Nextflow PID for control

#### pipeline_steps
- Individual step tracking
- Parent-child relationships via `parent_step_id`
- Resource usage metrics
- Input/output files

#### modkit_pileup_results
- Stores content of BED/bedgraph files
- Genomic positions with methylation data
- Coverage and modification percentages
- Indexed for fast queries by region

#### dmr_results
- DMR analysis results
- Group comparisons (A vs B)
- Statistical values (p-value, q-value)
- Methylation differences

#### fiberseq_results
- Fiber-seq specific data
- Nucleosome positions
- m6A modifications
- Feature classifications

#### pipeline_events
- Audit log of all events
- Start, pause, resume, cancel, complete events
- Timestamped for timeline reconstruction

### Step Linking

Steps are linked through:
1. **parent_step_id**: Direct parent-child relationship
2. **step_dependencies table**: Explicit dependency tracking
3. **step_order**: Sequential ordering within a run

This allows querying the complete dependency graph for each run.

## New API Endpoints

### Pipeline Control
```
POST /api/pause_pipeline/<run_id>
POST /api/resume_pipeline/<run_id>
POST /api/cancel_pipeline/<run_id>
```

### Data Queries
```
GET /api/run_steps/<run_id>
GET /api/pileup_data/<run_id>?sample_id=X&chromosome=chr1&start=1000&end=2000
GET /api/dmr_data/<run_id>?dmr_type=population
GET /api/fiberseq_data/<run_id>?sample_id=X
GET /api/database_stats
```

## GUI Enhancements Needed

To complete the integration, update `static/script.js` with:

### 1. Pipeline Control Functions
```javascript
async function pausePipeline() {
    const response = await fetch(`/api/pause_pipeline/${currentRunId}`, {method: 'POST'});
    const data = await response.json();
    if (data.success) {
        showAlert('Pipeline paused', 'success');
        checkRunStatus(currentRunId);
    }
}

async function resumePipeline() {
    const response = await fetch(`/api/resume_pipeline/${currentRunId}`, {method: 'POST'});
    const data = await response.json();
    if (data.success) {
        showAlert('Pipeline resumed', 'success');
        checkRunStatus(currentRunId);
    }
}

async function cancelPipeline() {
    if (!confirm('Are you sure you want to cancel this pipeline?')) return;
    const response = await fetch(`/api/cancel_pipeline/${currentRunId}`, {method: 'POST'});
    const data = await response.json();
    if (data.success) {
        showAlert('Pipeline cancelled', 'warning');
        checkRunStatus(currentRunId);
    }
}
```

### 2. Step Visualization
```javascript
async function loadSteps(runId) {
    const response = await fetch(`/api/run_steps/${runId}`);
    const data = await response.json();
    
    const container = document.getElementById('steps-container');
    container.innerHTML = data.steps.map(step => `
        <div class="step-item ${step.status}">
            <div>
                <span class="step-name">${step.step_name}</span>
                <small> (${step.step_type})</small>
            </div>
            <span class="step-status ${step.status}">${step.status.toUpperCase()}</span>
        </div>
    `).join('');
}
```

### 3. Data Loading Functions
```javascript
async function loadDataForRun() {
    const runId = document.getElementById('data-run-select').value;
    if (!runId) return;
    
    await loadPileupData(runId);
    await loadDMRData(runId);
    await loadFiberseqData(runId);
}

async function loadPileupData(runId) {
    const response = await fetch(`/api/pileup_data/${runId}`);
    const data = await response.json();
    displayPileupTable(data.data);
}
```

### 4. Database Stats Display
```javascript
async function loadDatabaseStats() {
    const response = await fetch('/api/database_stats');
    const stats = await response.json();
    
    const container = document.getElementById('db-stats');
    container.innerHTML = Object.entries(stats).map(([table, count]) => `
        <div class="db-stat">
            <span class="db-stat-label">${table.replace(/_/g, ' ')}</span>
            <span class="db-stat-value">${count.toLocaleString()}</span>
        </div>
    `).join('');
}
```

### 5. Enhanced Status Display
```javascript
function updateStatusDisplay(runData) {
    const statusBox = document.getElementById('run-status');
    const controlsDiv = document.getElementById('pipeline-controls');
    const stepDiv = document.getElementById('current-step');
    const stepsProgressDiv = document.getElementById('steps-progress');
    
    // Show controls if running or paused
    if (runData.status === 'running' || runData.status === 'paused') {
        controlsDiv.style.display = 'block';
        stepDiv.style.display = 'block';
        stepsProgressDiv.style.display = 'block';
    } else {
        controlsDiv.style.display = 'none';
    }
    
    // Display progress bar
    if (runData.progress && runData.progress.total_steps > 0) {
        const progress = runData.progress.progress_percentage;
        statusBox.innerHTML += `
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${progress}%">
                    ${progress.toFixed(1)}%
                </div>
            </div>
            <p>Steps: ${runData.progress.completed_steps}/${runData.progress.total_steps} completed</p>
        `;
    }
    
    // Load steps
    if (runData.status === 'running') {
        loadSteps(runData.run_id);
    }
}
```

## Usage

### Starting the Enhanced GUI
```bash
cd methylong-gui
pip3 install -r requirements.txt
python3 app.py
```

### Querying Data from Python
```python
from database import MethylongDB

db = MethylongDB('methylong_data.duckdb')

# Get all pileup data for a specific region
data = db.get_pileup_data(
    run_id='xxx',
    chromosome='chr1',
    start_pos=1000000,
    end_pos=2000000
)

# Get DMR results
dmrs = db.get_dmr_data(run_id='xxx', dmr_type='population')

# Get pipeline progress
progress = db.get_pipeline_progress('xxx')
print(f"Progress: {progress['progress_percentage']}%")
```

### Advanced Queries

DuckDB supports SQL queries for complex analysis:

```sql
-- Find highly methylated regions
SELECT chromosome, start_position, end_position, percent_modified
FROM modkit_pileup_results
WHERE percent_modified > 80 AND coverage > 10
ORDER BY percent_modified DESC;

-- Compare methylation between groups
SELECT 
    d.chromosome,
    d.start_position,
    d.methylation_difference,
    d.pvalue
FROM dmr_results d
WHERE d.pvalue < 0.05 AND ABS(d.methylation_difference) > 20
ORDER BY d.pvalue;

-- Get step execution times
SELECT 
    step_name,
    step_type,
    duration_seconds,
    memory_usage_gb
FROM pipeline_steps
WHERE run_id = 'xxx' AND status = 'completed'
ORDER BY duration_seconds DESC;
```

## Benefits

1. **Complete History**: All run data persists in database
2. **Fast Queries**: Indexed for genomic region searches
3. **Step Tracking**: Full dependency graph for each run
4. **Resource Monitoring**: CPU and memory usage per step
5. **Pipeline Control**: Pause, resume, cancel capabilities
6. **Reproducibility**: All parameters and steps recorded
7. **Advanced Analysis**: SQL queries on methylation data
8. **Event Audit**: Complete timeline of pipeline events

## File Structure

```
methylong-gui/
├── app.py                      # Enhanced Flask app
├── database.py                 # DuckDB schema and queries
├── file_parser.py              # Output file parser
├── nextflow_monitor.py         # Pipeline monitoring
├── methylong_data.duckdb       # Database file (auto-created)
├── templates/index.html        # Enhanced UI
├── static/
│   ├── style.css               # Enhanced styles
│   └── script.js               # Enhanced JavaScript (needs update)
└── requirements.txt            # Updated dependencies
```

## Next Steps

1. Update `static/script.js` with new functions (see sections above)
2. Test pipeline control features
3. Verify data parsing from output files
4. Add data visualization (charts, plots)
5. Export functionality for database queries

## Notes

- Database file `methylong_data.duckdb` is created automatically
- All results are persisted even after GUI restart
- Pipeline control requires proper signal handling
- Trace file parsing may need adjustment based on Nextflow version
- File parsing occurs after pipeline completion
- For long-running pipelines, consider periodic result parsing

## Future Enhancements

1. Real-time result visualization
2. IGV-style genome browser integration
3. Statistical analysis tools
4. Batch comparison tools
5. Export to standard formats (BigWig, etc.)
6. Integration with visualization libraries (Plotly, etc.)
