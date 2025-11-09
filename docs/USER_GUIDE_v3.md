# methylong-gui v3.0 - Complete User Guide

## Overview
Web-based GUI for running nf-core/methylong pipeline with comprehensive DuckDB integration for storing and analyzing results.

## Quick Start

### Prerequisites
- Python 3.8+
- Nextflow
- Docker/Singularity/Conda
- nf-core/methylong pipeline

### Installation
```bash
cd methylong-gui
pip install -r requirements.txt
./start.sh
```

Access at: **http://localhost:5000**

## Features

### ✅ All Issues Fixed in v3.0
1. **Database Locking** - Resolved DuckDB file locking on restart
2. **Generate Samplesheet** - Button now works correctly
3. **Browse Buttons** - Added for all path inputs including output directory
4. **GPU/CPU Selection** - Dorado basecaller and aligner device configuration
5. **Resource Profiles** - Complete resource management system
6. **University of Otago Colors** - Blue (#00508F) and Gold (#FFB81C) theme

## Detailed Feature Guide

### 1. Input Configuration

#### Generate from Folder (Recommended)
1. **Raw Data Folder**
   - Click "📁 Browse" to navigate file system
   - Or type path manually
   - Click "Scan Folder" to verify files
   - Supports: .bam, .pod5 (ONT) or .bam (PacBio)

2. **Reference Genome**
   - Click "📄 Browse" to find reference file
   - Supports: .fa, .fasta, .fna, .fa.gz, .fasta.gz
   - Or type path manually

3. **Sequencing Method**
   - ONT (Oxford Nanopore)
   - PacBio (HiFi)

4. **Generate Samplesheet**
   - Click button after scanning folder
   - Automatically switches to samplesheet mode
   - Downloads samplesheet via link

#### Use Existing Samplesheet
1. Select "Use Existing Samplesheet" from dropdown
2. Click "📄 Browse" or type path
3. Samplesheet format:
```csv
group,sample,path,ref,method
group1,sample1,/path/to/file.bam,/path/to/ref.fa,ont
group1,sample2,/path/to/file.pod5,/path/to/ref.fa,ont
```

### 2. Output Configuration

**Output Directory**
- Click "📁 Browse" to select output folder
- Or type path manually
- Default: `./results`

**Execution Profile**
- docker (recommended)
- singularity
- conda
- apptainer
- podman

### 3. Resource Profile Management

#### Why Use Resource Profiles?
- Prevent overloading your system
- Optimize for HPC clusters
- Reuse configurations
- Control parallel execution

#### Creating a Profile
1. Click "⚙️ Manage Profiles"
2. Go to "Create New" tab
3. Fill in details:

**Basic Information**
- Profile ID: `my_workstation` (unique identifier)
- Profile Name: "My Workstation" (display name)
- Description: Brief description

**Resource Limits** (Hard caps for your system)
- Max CPUs: e.g., 16
- Max Memory: e.g., 64 GB
- Max Time: e.g., 72 hours
- Max Parallel Tasks: e.g., 4

**Process Label Defaults**
| Label | CPUs | Memory | Time | Use Case |
|-------|------|--------|------|----------|
| process_low | 2 | 8 GB | 6 h | QC, small tools |
| process_medium | 6 | 24 GB | 12 h | Alignment |
| process_high | 12 | 48 GB | 24 h | Heavy analysis |

**Process Overrides** (Optional, for known heavy processes)
- ✅ Dorado (basecalling/alignment): 12 CPUs, 32 GB
- ✅ Minimap2 (alignment): 12 CPUs, 24 GB
- ✅ DMR Analysis: 8 CPUs, 16 GB

4. Click "Save Profile"

#### Example Profiles

**Workstation (16 cores, 64GB RAM)**
```
Profile ID: workstation_16c64g
Max CPUs: 16
Max Memory: 64 GB
Max Time: 72 h
Max Forks: 4
```

**HPC Node (48 cores, 256GB RAM)**
```
Profile ID: hpc_node_48c256g
Max CPUs: 48
Max Memory: 256 GB
Max Time: 168 h
Max Forks: 12
```

**Laptop (8 cores, 32GB RAM)**
```
Profile ID: laptop_8c32g
Max CPUs: 8
Max Memory: 32 GB
Max Time: 48 h
Max Forks: 2
```

#### Managing Profiles
- **Select**: Choose from "Select Profile" tab or main dropdown
- **Edit**: Select from "Edit Profile" tab
- **Duplicate**: Click "Duplicate" on existing profile
- **Delete**: Click "Delete" (cannot be undone)

### 4. Pipeline Parameters

#### Modification Calling Tab

**Dorado Device** (NEW in v3.0)
- Auto (default - let Dorado choose)
- CPU Only (for CPU-only systems)
- GPU CUDA All (use all available GPUs)
- GPU CUDA 0/1/2/3 (specific GPU)

**Dorado Model**
- sup (super-accurate, default)
- hac (high-accuracy)
- fast

**Dorado Modification**
- 5mC_5hmC (default for CpG methylation)
- 6mA (for m6A)
- 5mC (5-methylcytosine only)

**PacBio Options**
- Enable modification calling
- Modcaller: Jasmine (default) or CCSMeth
- Custom model paths for CCSMeth

#### Preprocessing Tab
- **Reset**: Remove alignment info from BAM files
- **Skip Trimming**: Skip trimming in ONT workflow

#### Alignment Tab

**Dorado Aligner Device** (NEW in v3.0)
- Same options as basecaller device
- Independent setting for alignment step

**ONT Aligner**
- Dorado (default, uses GPU if available)
- Minimap2

**PacBio Aligner**
- pbmm2 (default)
- Minimap2

#### Pileup Tab
- **Method** (PacBio): pb-CpG-tools or modkit
- **Mode**: Model or Count
- **De Novo**: Reference-free CG identification
- **BedGraph**: Output in BedGraph format
- **All Contexts**: Include non-CpG contexts
- **m6A**: Include m6A motif pileup

#### DMR Analysis Tab
- **Skip SNVs**: Skip SNV calling and phasing
- **Haplotype DMR Method**: DSS or modkit
- **Population-Scale DMR**: Enable population comparison
  - DMR Group A: First group name
  - DMR Group B: Second group name
  - Population Method: DSS or modkit

#### Fiber-seq Tab
- Enable Fiber-seq analysis (m6A calling)

#### Other Tab
- Email notification
- MultiQC report title
- Publish directory mode

### 5. Running the Pipeline

1. **Configure all settings**
2. **Preview Command** (optional)
   - Click "Preview Command" to see Nextflow command
3. **Run Pipeline**
   - Click "Run Pipeline"
   - Unique Run ID generated
   - Status updates automatically

### 6. Monitoring Runs

**Pipeline Status Section**
- Run ID
- Status: queued, running, paused, completed, failed, cancelled
- Progress bar
- Current step information
- Time stamps

**Pipeline Controls**
- ⏸️ Pause: Pause execution
- ▶️ Resume: Resume from pause
- ⏹️ Cancel: Stop and cancel run

**Current Step Details**
- Step name
- Step type
- Start time
- Resource usage

**Pipeline Steps Visualization**
- All steps with status
- Duration for completed steps
- Color-coded status

**Database Statistics**
- Number of runs
- Number of steps
- Pileup records
- DMR records
- Fiber-seq records
- Events logged

**Recent Runs**
- List of all runs
- Click to view details
- Status and progress

### 7. Viewing Results

**Data Viewer Section**

1. **Select Run**: Choose from dropdown
2. **Choose Data Type**:

**Pileup Data**
- Modification calls from modkit
- Chromosome positions
- Coverage information
- Methylation percentages
- First 100 records shown

**DMR Data**
- Differentially methylated regions
- Group comparisons
- P-values and Q-values
- CpG counts

**Fiber-seq Data**
- Nucleosome positions
- m6A calls
- Feature types
- Occupancy scores

All data stored in DuckDB for:
- Fast querying
- Advanced analysis
- Long-term storage
- SQL access

## File Browser Usage

### Browsing Folders
1. Click "📁 Browse" button
2. Navigate using folder list
3. Click "⬆️ Up" to go up one level
4. Click "🏠 Home" for home directory
5. Click folder name to enter
6. Click "Select" to choose current folder

### Browsing Files
1. Click "📄 Browse" button
2. Navigate to folder containing file
3. Only matching file extensions shown
4. Click file name to select
5. Click "Select" to confirm

## Advanced Features

### DuckDB Integration

All pipeline data stored in DuckDB:
- Relational database
- Fast queries
- Embedded (no server needed)
- SQL interface

**Schema Overview**
- `pipeline_runs`: Run metadata
- `pipeline_steps`: Individual steps
- `samples`: Sample information
- `modkit_pileup_results`: BED/bedgraph data
- `dmr_results`: DMR analysis
- `fiberseq_results`: Fiber-seq data
- `qc_metrics`: Quality control
- `pipeline_events`: Event log
- `step_dependencies`: Step relationships

### Direct Database Access

```python
import duckdb
conn = duckdb.connect('methylong_data.duckdb', read_only=True)

# Query pileup data
result = conn.execute("""
    SELECT chromosome, start_position, percent_modified
    FROM modkit_pileup_results
    WHERE run_id = 'your-run-id'
    AND chromosome = 'chr1'
    AND percent_modified > 80
""").fetchall()
```

## Troubleshooting

### Database Locking Error (FIXED in v3.0)
If you still see locking errors:
1. Stop all running instances: `pkill -f app.py`
2. Remove lock: `rm methylong_data.duckdb.wal`
3. Restart: `./start.sh`

### Generate Samplesheet Not Working (FIXED in v3.0)
- Make sure to click "Scan Folder" first
- Verify files are found
- Check console for errors (F12)

### Browse Buttons Not Appearing
- Clear browser cache
- Hard refresh (Ctrl+F5)

### GPU Not Detected
- Set Dorado Device to specific CUDA device
- Check: `nvidia-smi`
- Verify CUDA drivers installed

### Resource Profile Not Applied
- Check profile is selected in dropdown
- Verify config file created in `profiles/` folder
- Check Nextflow command in preview

### Out of Memory
- Create/use resource profile with lower limits
- Reduce max_forks
- Reduce process memory allocations

## Performance Tips

1. **Use GPU for Dorado**
   - Set device to `cuda:all` or specific GPU
   - 10-50x faster than CPU

2. **Resource Profiles**
   - Match profile to your hardware
   - Don't over-allocate
   - Use maxForks to control parallelism

3. **Storage**
   - Use fast SSD for output directory
   - Ensure sufficient space (100s of GB)

4. **Network**
   - Local reference files (not NFS/network)
   - Local input files when possible

## University of Otago Branding

The GUI uses official University of Otago colors:
- **Primary Blue**: #00508F (headers, primary buttons)
- **Gold**: #FFB81C (accents, secondary elements)

## Support

- nf-core/methylong docs: https://nf-co.re/methylong
- Report issues: Create GitHub issue
- Pipeline questions: nf-core Slack

## Version History

### v3.0 (Current)
- Fixed database locking issue
- Fixed generate samplesheet button
- Added output directory browser
- Added GPU/CPU device selection
- Added resource profile management
- University of Otago color scheme

### v2.0
- DuckDB integration
- Real-time monitoring
- Pause/resume/cancel
- Data viewer

### v1.0
- Initial release
- Basic pipeline execution

## License

See LICENSE file

## Acknowledgments

- nf-core community
- University of Otago
- DuckDB project
- Flask framework
