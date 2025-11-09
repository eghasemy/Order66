# nf-core/methylong Web GUI

A comprehensive web-based graphical user interface for running the nf-core/methylong pipeline (dev branch).

## Features

- 🔍 **Automatic Samplesheet Generation**: Select a folder of raw files and automatically generate the input samplesheet
- ⚙️ **All Parameters Exposed**: Configure all pipeline parameters through an intuitive web interface
- 📊 **Real-time Monitoring**: Track pipeline execution status in real-time
- 📄 **Live Log Viewer**: View and stream Nextflow logs in real-time for active runs or review logs from completed runs
- 🗄️ **DuckDB Integration**: Store all pipeline metadata, steps, and results in a queryable database
- 🎛️ **Resource Profiles**: Create and manage custom resource allocation profiles
- 🖥️ **CPU/GPU Selection**: Choose between CPU and GPU for Dorado basecaller and alignment
- 📁 **File Browser**: Built-in file browser for easy path selection
- 🎨 **Modern UI**: Clean, responsive interface with University of Otago color scheme
- 💾 **Run History**: View and manage multiple pipeline runs
- ⏸️ **Pipeline Control**: Pause, resume, and cancel running pipelines

## Requirements

- Python 3.7+
- Nextflow
- nf-core/methylong pipeline
- Docker/Singularity/Conda (for pipeline execution)

## Installation

1. Clone or download this directory:
```bash
cd methylong-gui
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Make sure Nextflow is installed and accessible:
```bash
nextflow -version
```

## Usage

1. Start the web server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Use the web interface to:
   - Select a folder containing raw files (BAM or POD5 for ONT, BAM for PacBio)
   - Specify your reference genome
   - Choose sequencing method (ONT or PacBio)
   - Generate samplesheet automatically
   - Configure pipeline parameters across different categories
   - Run the pipeline and monitor progress

## Parameter Categories

The GUI organizes parameters into intuitive sections:

### Input/Output
- Input samplesheet generation or selection
- Output directory configuration
- Execution profile selection (Docker, Singularity, etc.)

### Mod Calling Options
- Dorado model and modification settings
- PacBio modification calling options
- CCSMeth model configurations

### Preprocessing Options
- Reset alignment information
- Skip trimming (ONT)

### Alignment Options
- ONT aligner selection (Dorado/Minimap2)
- PacBio aligner selection (pbmm2/Minimap2)

### Pileup Options
- Pileup method selection
- Mode configuration
- Context and motif options

### DMR Analysis
- SNV calling and phasing options
- Haplotype-level DMR analysis
- Population-scale DMR analysis with group comparisons

### Fiber-seq Options
- Enable Fiber-seq analysis for m6A calling

### Other Options
- Email notifications
- MultiQC customization
- Output publishing options

## Automatic Samplesheet Generation

The GUI can automatically generate samplesheets from a folder of raw files:

1. Enter the path to your folder containing raw sequencing files
2. Specify the reference genome path
3. Select the sequencing method (ONT or PacBio)
4. Click "Scan Folder" to preview files
5. Click "Generate Samplesheet" to create the input CSV

The samplesheet follows the required format:
- group: Sample group name (auto-generated from filename)
- sample: Sample identifier (auto-generated from filename)
- path: Full path to the input file
- ref: Path to reference genome
- method: Sequencing method (ont/pacbio)

## Pipeline Execution

### Running the Pipeline

1. Configure all desired parameters in the web interface
2. Click "Preview Command" to see the exact Nextflow command
3. Click "Run Pipeline" to start execution
4. Monitor progress in the "Pipeline Status" section

### Monitoring Runs

- Real-time status updates every 5 seconds
- View current step and progress percentage
- Pause, resume, or cancel running pipelines
- **View Nextflow logs in real-time** with the built-in log viewer
- Access run history and detailed step information

### Viewing Logs

The built-in log viewer provides:
- **Live streaming** of Nextflow logs for active runs
- **Historical logs** for completed or failed runs
- **Auto-refresh** mode (updates every 3 seconds)
- **Auto-scroll** to follow execution
- **Download** complete logs for sharing or analysis
- **Search** within logs using browser search (Ctrl+F)

To view logs:
1. For active runs: Click "📄 View Logs" in Pipeline Controls
2. For any run: Click "📄 Log" button in Recent Runs list

See [LOG_VIEWER_GUIDE.md](LOG_VIEWER_GUIDE.md) for detailed instructions.

### Output Location

Pipeline outputs are saved to:
```
results/<run-id>/
```

Each run gets a unique ID for organization and tracking.

## Default Parameter Values

The GUI uses defaults from the nf-core/methylong dev branch:

- Dorado model: `sup`
- Dorado modification: `5mC_5hmC`
- ONT aligner: `dorado`
- PacBio aligner: `pbmm2`
- PacBio modcaller: `jasmine`
- Pileup method: `pbcpgtools`
- Pileup mode: `model`
- Haplotype DMR method: `dss`
- Population DMR method: `dss`
- Publish mode: `copy`

## File Types Supported

### ONT (Oxford Nanopore)
- `.bam` - Unaligned modification-called BAM files
- `.pod5` - POD5 format files (for basecalling)

### PacBio
- `.bam` - Unaligned HiFi BAM files (with or without modifications)

Reference genomes:
- `.fa`, `.fasta`, `.fna` (optionally gzipped)

## Example Workflows

### Basic ONT Workflow
1. Select folder with POD5 or BAM files
2. Provide reference genome
3. Set method to "ONT"
4. Generate samplesheet
5. Keep default parameters or customize
6. Run pipeline with Docker profile

### PacBio with Modification Calling
1. Select folder with unmodified PacBio BAM files
2. Provide reference genome
3. Set method to "PacBio"
4. Enable "PacBio Modification Calling"
5. Generate samplesheet and run

### Fiber-seq Analysis
1. Prepare input data (ONT or PacBio)
2. Configure modification settings
3. Enable "Fiber-seq Analysis"
4. Set appropriate modification types (e.g., 5mCG_5hmCG 6mA for ONT)
5. Run pipeline

### Population-scale DMR Analysis
1. Prepare samplesheet with multiple groups
2. Enable "Population-Scale DMR Analysis"
3. Specify group names for comparison (Group A and Group B)
4. Select DMR method (DSS or modkit)
5. Run pipeline

## Troubleshooting

### Pipeline not starting
- Ensure Nextflow is installed and accessible
- Check that nf-core/methylong is available
- Verify input paths exist and are accessible

### Samplesheet generation fails
- Verify folder path exists and contains supported file types
- Check reference genome path is valid
- Ensure you have read permissions for the folder

### Status not updating
- Check browser console for errors
- Verify the Flask server is running
- Refresh the page to reconnect

## API Endpoints

The application provides REST API endpoints:

- `POST /api/scan_folder` - Scan folder for raw files
- `POST /api/generate_samplesheet` - Generate samplesheet
- `POST /api/run_pipeline` - Start pipeline execution
- `GET /api/run_status/<run_id>` - Get run status
- `GET /api/list_runs` - List all runs
- `GET /download_samplesheet/<filename>` - Download samplesheet

## Development

To run in development mode with auto-reload:

```bash
export FLASK_ENV=development
python app.py
```

## Additional Documentation

This GUI includes comprehensive documentation for various features:

- **[LOG_VIEWER_GUIDE.md](LOG_VIEWER_GUIDE.md)** - Complete guide to the Nextflow log viewer
- **[LOG_VIEWER_QUICK_REFERENCE.md](LOG_VIEWER_QUICK_REFERENCE.md)** - Quick reference for viewing logs
- **[LOG_VIEWER_TESTING.md](LOG_VIEWER_TESTING.md)** - Testing procedures for log viewer
- **[RESOURCE_PROFILES_GUIDE.md](RESOURCE_PROFILES_GUIDE.md)** - Guide to creating custom resource profiles
- **[FILE_BROWSER_GUIDE.md](FILE_BROWSER_GUIDE.md)** - Using the file browser feature
- **[DUCKDB_INTEGRATION.md](DUCKDB_INTEGRATION.md)** - Database schema and integration details

## License

This GUI is provided as-is for use with the nf-core/methylong pipeline.

## Links

- [nf-core/methylong Pipeline](https://github.com/nf-core/methylong)
- [nf-core/methylong Documentation](https://nf-co.re/methylong)
- [nf-core/methylong Usage Guide](https://nf-co.re/methylong/usage)
- [nf-core/methylong Parameters](https://nf-co.re/methylong/parameters)

## Support

For pipeline-specific questions, please refer to:
- [nf-core/methylong GitHub Issues](https://github.com/nf-core/methylong/issues)
- [nf-core Slack](https://nf-co.re/join/slack)

For GUI-specific issues, please check the application logs and browser console.
