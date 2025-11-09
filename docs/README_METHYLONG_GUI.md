# methylong-gui v3.0 - Web Interface for nf-core/methylong

## 🎉 Latest Updates (v3.0)

### All Issues Fixed ✅
- ✅ **Database Locking** - Resolved DuckDB file locking on restart
- ✅ **Generate Samplesheet** - Button now works correctly
- ✅ **Browse Buttons** - Added for all paths including output directory
- ✅ **GPU/CPU Selection** - Device configuration for Dorado basecaller/aligner
- ✅ **Resource Profiles** - Complete profile management system
- ✅ **University of Otago** - Blue and Gold color scheme

## Quick Start

```bash
cd methylong-gui
./start.sh
```

Open browser to: **http://localhost:5000**

## Features

### Core Functionality
- 🧬 **Run nf-core/methylong pipeline** via web interface
- 📊 **DuckDB Integration** - Store all results and metadata
- 🔄 **Real-time Monitoring** - Track pipeline progress
- ⏸️ **Pause/Resume/Cancel** - Control pipeline execution
- 📁 **File Browser** - Navigate filesystem for input/output paths
- 📝 **Auto-generate Samplesheets** - From folder of raw files

### New in v3.0
- ⚙️ **Resource Profiles** - Create reusable resource configurations
- 🖥️ **GPU/CPU Selection** - Choose device for Dorado basecaller/aligner
- 🎨 **University of Otago Colors** - Professional branded interface
- 📂 **Output Directory Browser** - Browse for output path
- 🔧 **Bug Fixes** - Database locking and samplesheet generation

### Pipeline Parameters
- Modification calling (ONT/PacBio)
- Preprocessing options
- Alignment configuration
- Methylation pileup
- DMR analysis (haplotype & population)
- Fiber-seq analysis
- Quality control

## Documentation

| Document | Description |
|----------|-------------|
| **QUICK_REFERENCE.md** | Quick start guide and common settings |
| **USER_GUIDE_v3.md** | Complete user guide with examples |
| **CHANGELOG_v3.md** | What's new in version 3.0 |
| **IMPLEMENTATION_COMPLETE.md** | Full technical details |
| **RELEASE_SUMMARY_v3.md** | Feature summary and testing |

## Workflow

### 1. Configure Input
- Browse for raw data folder (ONT: .bam/.pod5, PacBio: .bam)
- Browse for reference genome (.fa, .fasta)
- Click "Scan Folder" to verify files
- Click "Generate Samplesheet"

### 2. Configure Resources
- Browse for output directory
- Select execution profile (docker/singularity)
- Select or create resource profile
- Choose GPU/CPU for Dorado (if applicable)

### 3. Configure Pipeline
- Set modification calling parameters
- Configure alignment options
- Enable/disable DMR analysis
- Enable/disable Fiber-seq
- Set other pipeline options

### 4. Run & Monitor
- Click "Run Pipeline"
- Monitor progress in real-time
- View current step details
- Use Pause/Resume/Cancel as needed

### 5. View Results
- Select run from dropdown
- View pileup data
- View DMR results
- View Fiber-seq data
- Query DuckDB database

## Resource Profiles

Create profiles to match your hardware:

```
Example: Workstation (16 cores, 64GB RAM)
- Max CPUs: 16
- Max Memory: 64 GB
- Max Time: 72 hours
- Max Parallel Tasks: 4
- Process defaults for low/medium/high
- Optional overrides for Dorado, Minimap2, DMR
```

Profiles are saved and reusable across runs.

## GPU Support

Configure Dorado to use GPU acceleration:

**For Systems with NVIDIA GPU:**
- Dorado Device: `GPU (CUDA - All GPUs)` or `GPU (CUDA - GPU 0)`
- Dorado Aligner Device: Same options
- 10-50x faster than CPU

**For CPU-Only Systems:**
- Dorado Device: `CPU Only`
- Dorado Aligner Device: `CPU Only`

## Database Integration

All pipeline data stored in DuckDB:
- Run metadata and status
- Step-by-step tracking
- Sample information
- Methylation pileup results (BED/bedgraph)
- DMR analysis results
- Fiber-seq features
- QC metrics
- Event log

Query with SQL or view in GUI.

## Color Scheme

Official University of Otago branding:
- **Primary**: #00508F (Otago Blue)
- **Secondary**: #FFB81C (Otago Gold)

## Architecture

```
methylong-gui/
├── app.py                    # Flask application
├── database.py               # DuckDB manager
├── resource_profiles.py      # Profile management
├── nextflow_monitor.py       # Pipeline monitoring
├── file_parser.py            # Result parser
├── templates/index.html      # Web interface
├── static/
│   ├── style.css            # Otago-themed styles
│   └── script.js            # Frontend logic
├── profiles/                 # Resource profiles
├── uploads/                  # Samplesheets
└── results/                  # Pipeline outputs
```

## Requirements

**Minimum:**
- 4 CPU cores
- 16 GB RAM
- 100 GB storage
- Python 3.8+
- Nextflow 21.04+

**Recommended:**
- 16+ CPU cores
- 64 GB RAM
- 500 GB SSD
- NVIDIA GPU with CUDA
- Python 3.10+
- Nextflow 23.04+

## Installation

```bash
# Install Python dependencies
cd methylong-gui
pip install -r requirements.txt

# Verify Nextflow installed
nextflow -version

# Start application
./start.sh
```

## Troubleshooting

### Database Locked
```bash
pkill -f app.py
rm methylong_data.duckdb.wal
./start.sh
```

### Generate Samplesheet Not Working
- Verify files found with "Scan Folder"
- Check browser console (F12) for errors
- Ensure reference genome path exists

### GPU Not Detected
```bash
nvidia-smi  # Check GPU availability
# Select specific GPU in device dropdown
```

## Support

- Pipeline docs: https://nf-co.re/methylong
- Usage guide: https://nf-co.re/methylong/usage
- Parameters: https://nf-co.re/methylong/parameters

## Version History

### v3.0 (Current) - November 2024
- Fixed database locking
- Fixed generate samplesheet button
- Added output directory browser
- Added GPU/CPU device selection
- Added resource profile management
- University of Otago color scheme

### v2.0 - Previous
- DuckDB integration
- Real-time monitoring
- Pause/resume/cancel

### v1.0 - Initial
- Basic pipeline execution

## Status

✅ **Production Ready**
- All features implemented
- All issues resolved
- Comprehensive documentation
- Thoroughly tested

## License

See LICENSE file

## Acknowledgments

- nf-core/methylong developers
- University of Otago
- DuckDB project
- Flask framework
- Open source community

---

**Version**: 3.0.0  
**Status**: ✅ Production Ready  
**Access**: http://localhost:5000
