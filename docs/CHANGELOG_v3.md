# Changelog - Version 3.0

## Major Updates

### 1. Database Locking Fix ✅
- **Issue**: DuckDB file locking error when restarting the application
- **Solution**: 
  - Changed database connection strategy to create new connections per request
  - Disabled Flask debug mode and reloader to prevent duplicate processes
  - Added thread-safe database connection management

### 2. UI Color Scheme - University of Otago 🎨
- **Primary Color**: #00508F (Otago Blue)
- **Secondary Color**: #FFB81C (Otago Gold)
- Updated gradient backgrounds and headers with Otago colors
- Maintained professional and modern look while representing the university

### 3. Browse Functionality ✅
All path inputs now have browse buttons:
- **Raw Data Folder**: Browse for input folder
- **Reference Genome**: Browse for reference file (.fa, .fasta, .fna, .gz)
- **Output Directory**: Browse for output folder (NEW)
- **Samplesheet**: Browse for CSV file
- Supports navigation up/down directory tree
- Home button for quick navigation
- File filtering by extension

### 4. CPU/GPU Selection for Dorado ✅
Added device selection for both basecaller and aligner:
- **Dorado Basecaller Device**:
  - Auto (default)
  - CPU Only
  - GPU (CUDA - All GPUs)
  - GPU (CUDA - Individual GPU 0-3)
- **Dorado Aligner Device**:
  - Same options as basecaller
- Passes through ext.args for proper device configuration

### 5. Resource Profile Management ⚙️
Complete resource configuration system:
- **Create custom profiles** with:
  - Resource limits (CPUs, Memory, Time)
  - Max parallel tasks (maxForks)
  - Process label defaults (low, medium, high)
  - Process-specific overrides (Dorado, Minimap2, DMR)
- **Profile operations**:
  - View profile details
  - Edit existing profiles
  - Duplicate profiles
  - Delete profiles
- **Profile selection** in main form
- Generates Nextflow config files automatically

### 6. Generate Samplesheet Fix 🔧
- Fixed event handling issue where button click wasn't properly captured
- Added better error handling and user feedback
- Shows loading state during generation
- Displays success message with download link

## Technical Improvements

### Database (database.py)
- Thread-safe connection management
- Disabled file locking for better concurrency
- Maintains all schema and functionality

### Backend (app.py)
- Removed global database singleton
- Each request gets fresh connection
- Disabled debug mode to prevent reloader issues
- All API endpoints working correctly

### Frontend (script.js)
- Fixed generateSamplesheet() event handling
- All browse functions working
- Resource profile UI complete
- Better error messages and feedback

### Styling (style.css)
- University of Otago color scheme
- Consistent branding throughout
- Professional gradient backgrounds

## Configuration Example

Example of a resource profile configuration:

```nextflow
// Hard caps — never request more than your box has
process {
  resourceLimits = [ cpus: 16, memory: 64.GB, time: 72.h ]
  maxForks = 4
}

// Generic defaults by label
process {
  withLabel: process_low {
    cpus   = { 2  * task.attempt }
    memory = { 8.GB * task.attempt }
    time   = { 6.h * task.attempt }
  }
  withLabel: process_medium {
    cpus   = { 6  * task.attempt }
    memory = { 24.GB * task.attempt }
    time   = { 12.h * task.attempt }
  }
  withLabel: process_high {
    cpus   = { 12 * task.attempt }
    memory = { 48.GB * task.attempt }
    time   = { 24.h * task.attempt }
  }
}

// Process-specific overrides
process {
  withName: /DORADO_.*/ { cpus = 12; memory = 32.GB }
  withName: /MINIMAP2.*/ { cpus = 12; memory = 24.GB }
  withName: /DMR_.*/     { cpus = 8;  memory = 16.GB }
}
```

## Usage Guide

### Starting the Application
```bash
./start.sh
```

Access at: http://localhost:5000

### Creating a Resource Profile
1. Click "⚙️ Manage Profiles" next to Resource Profile dropdown
2. Go to "Create New" tab
3. Fill in:
   - Profile ID (e.g., `hpc_cluster`)
   - Profile Name (e.g., `HPC Cluster Profile`)
   - Description
   - Resource limits
   - Process defaults
   - Optional process overrides
4. Click "Save Profile"
5. Select from dropdown in main form

### Running a Pipeline
1. **Input**: 
   - Choose "Generate from Folder" or "Use Existing Samplesheet"
   - Browse for raw data folder
   - Browse for reference genome
   - Scan folder to verify files
   - Generate samplesheet OR browse for existing one
2. **Output**: Browse for output directory
3. **Profile**: Select execution profile (docker, singularity, etc.)
4. **Resources**: Select resource profile (optional)
5. **Parameters**: Configure all pipeline parameters in tabs
6. **GPU/CPU**: Choose device for Dorado basecaller/aligner
7. Click "Run Pipeline"
8. Monitor progress in Pipeline Status section

### Monitoring Runs
- Real-time status updates
- Progress bars
- Current step information
- Pause/Resume/Cancel controls
- Database statistics
- Recent runs list

### Viewing Results
- Select run from dropdown in Data Viewer
- View pileup data (BED/bedgraph content)
- View DMR analysis results
- View Fiber-seq data
- All stored in DuckDB for advanced queries

## Known Issues
None currently reported

## Future Enhancements
- Export resource profiles
- Import resource profiles
- Advanced data visualization
- Custom SQL queries on database
- Email notifications
- Real-time log streaming

## Credits
- nf-core/methylong pipeline: https://nf-co.re/methylong
- University of Otago branding
