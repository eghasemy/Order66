# nf-core/methylong Web GUI - Project Overview

## 📋 Project Structure

```
methylong-gui/
├── app.py                 # Flask backend server
├── requirements.txt       # Python dependencies
├── start.sh              # Startup script
├── README.md             # Full documentation
├── QUICKSTART.md         # Quick start guide
├── EXAMPLES.md           # Configuration examples
├── templates/
│   └── index.html        # Main web interface
├── static/
│   ├── style.css         # Styling
│   └── script.js         # Frontend JavaScript
├── uploads/              # Generated samplesheets (created on first run)
└── results/              # Pipeline outputs (created on first run)
```

## 🎯 Key Features

### 1. Automatic Samplesheet Generation
- Scan folders for raw sequencing files
- Automatically detect file types (.bam, .pod5)
- Generate properly formatted CSV samplesheets
- Support for both ONT and PacBio data

### 2. Comprehensive Parameter Control
All nf-core/methylong parameters exposed through organized tabs:
- **Mod Calling**: Dorado models, modifications, PacBio calling
- **Preprocessing**: Trimming, alignment reset options
- **Alignment**: ONT and PacBio aligner selection
- **Pileup**: Method selection, contexts, de novo options
- **DMR Analysis**: Haplotype and population-scale analysis
- **Fiber-seq**: m6A calling for Fiber-seq data
- **Other**: Email notifications, MultiQC, publishing

### 3. Pipeline Execution & Monitoring
- Real-time status updates
- Run history tracking
- Command preview before execution
- Support for multiple concurrent runs

### 4. User-Friendly Interface
- Modern, responsive design
- Organized parameter sections with tabs
- Helpful tooltips and descriptions
- Visual status indicators

## 🚀 Getting Started

### Prerequisites
- Python 3.7+
- Nextflow
- Docker/Singularity/Conda (for pipeline execution)

### Installation
```bash
cd methylong-gui
pip install -r requirements.txt
```

### Launch
```bash
./start.sh
# or
python3 app.py
```

### Access
Open browser to: `http://localhost:5000`

## 📊 Parameter Defaults (Dev Branch)

The GUI uses defaults appropriate for the dev branch:

| Parameter | Default Value | Category |
|-----------|--------------|----------|
| dorado_model | sup | Mod Calling |
| dorado_modification | 5mC_5hmC | Mod Calling |
| ont_aligner | dorado | Alignment |
| pacbio_aligner | pbmm2 | Alignment |
| pacbio_modcaller | jasmine | Mod Calling |
| pileup_method | pbcpgtools | Pileup |
| pileup_count | model | Pileup |
| haplotype_dmrer | dss | DMR |
| population_dmrer | dss | DMR |
| publish_dir_mode | copy | Output |

## 📝 Samplesheet Format

The generated samplesheet follows the required format:

```csv
group,sample,path,ref,method
group1,sample1,/path/to/file.bam,/path/to/ref.fa,ont
```

**Columns:**
- `group`: Sample group identifier
- `sample`: Sample name
- `path`: Full path to sequencing file (.bam or .pod5)
- `ref`: Full path to reference genome (.fa, .fasta, .fna)
- `method`: Sequencing method (ont or pacbio)

## 🔧 Supported File Types

### ONT (Oxford Nanopore)
- `.bam` - Unaligned modification-called BAM
- `.pod5` - POD5 format files

### PacBio
- `.bam` - Unaligned HiFi BAM (with or without mods)

### Reference Genomes
- `.fa`, `.fasta`, `.fna` (optionally `.gz` compressed)

## 💡 Usage Examples

### Example 1: Basic ONT Run
1. Select folder with POD5/BAM files
2. Provide reference genome path
3. Select method: ONT
4. Click "Generate Samplesheet"
5. Click "Run Pipeline"

### Example 2: PacBio with Mod Calling
1. Select folder with unmodified BAM files
2. Provide reference genome path
3. Select method: PacBio
4. Enable "PacBio Modification Calling"
5. Generate samplesheet and run

### Example 3: Population DMR Analysis
1. Create/select samplesheet with multiple groups
2. Enable "Population-Scale DMR Analysis"
3. Enter Group A name (e.g., "control")
4. Enter Group B name (e.g., "treatment")
5. Run pipeline

### Example 4: Fiber-seq Analysis
1. Prepare input data (ONT or PacBio)
2. Set modifications: "5mCG_5hmCG 6mA" (for ONT)
3. Enable "Fiber-seq Analysis"
4. Enable "m6A Pileup"
5. Run pipeline

## 🔍 API Endpoints

The Flask backend provides REST API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/scan_folder` | POST | Scan folder for raw files |
| `/api/generate_samplesheet` | POST | Generate samplesheet |
| `/api/run_pipeline` | POST | Start pipeline execution |
| `/api/run_status/<run_id>` | GET | Get run status |
| `/api/list_runs` | GET | List all runs |
| `/download_samplesheet/<filename>` | GET | Download samplesheet |

## 🎨 Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Pipeline**: Nextflow (nf-core/methylong)
- **Execution**: Docker/Singularity/Conda support

## 📂 Output Structure

Pipeline results are organized by run ID:

```
results/
└── <run-id>/
    ├── pipeline_info/
    ├── fastqc/
    ├── alignment/
    ├── methylation_calls/
    ├── dmr/
    └── multiqc/
```

## 🐛 Troubleshooting

### Common Issues

**1. Pipeline not starting**
- Verify Nextflow is installed: `nextflow -version`
- Check Docker/Singularity is available
- Ensure input paths are absolute

**2. No files found**
- Check folder path exists
- Verify file extensions (.bam, .pod5)
- Check read permissions

**3. Samplesheet generation fails**
- Verify reference genome exists
- Check file paths are accessible
- Ensure method matches file types

**4. Status not updating**
- Refresh browser page
- Check Flask server is running
- View browser console (F12) for errors

## 📚 Documentation

- [README.md](README.md) - Full documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [EXAMPLES.md](EXAMPLES.md) - Configuration examples
- [nf-core/methylong](https://nf-co.re/methylong) - Pipeline docs

## 🔗 Links

- **Pipeline Repository**: https://github.com/nf-core/methylong
- **Pipeline Documentation**: https://nf-co.re/methylong
- **Usage Guide**: https://nf-co.re/methylong/usage
- **Parameters**: https://nf-co.re/methylong/parameters
- **nf-core Slack**: https://nf-co.re/join/slack

## 📄 License

This web GUI is provided as-is for use with the nf-core/methylong pipeline.

## 🤝 Contributing

For pipeline issues or questions:
- GitHub Issues: https://github.com/nf-core/methylong/issues
- nf-core Slack: #methylong channel

## 📈 Version

- GUI Version: 1.0.0
- Target Pipeline: nf-core/methylong (dev branch)
- Compatible with: methylong 2.0.0+

## ✨ Features Checklist

- ✅ Automatic samplesheet generation from folders
- ✅ All pipeline parameters exposed
- ✅ Real-time pipeline monitoring
- ✅ Run history and management
- ✅ Command preview
- ✅ Multi-run support
- ✅ Responsive design
- ✅ Parameter validation
- ✅ File type detection
- ✅ Default values from schema
- ✅ Dev branch support
- ✅ DMR population analysis
- ✅ Fiber-seq support
- ✅ Multiple execution profiles
