# Changelog

All notable changes to the methylong-gui project will be documented in this file.

## [3.1.0] - 2024-11-10

### Added - Nextflow Log Viewer

#### New Features
- **Live Log Viewer**: Real-time viewing of Nextflow execution logs
  - View logs for active runs with auto-refresh (every 3 seconds)
  - Review complete logs from completed or failed runs
  - Auto-scroll feature to follow execution
  - Dark theme optimized for log reading
  
- **Log Access Points**:
  - "📄 View Logs" button in Pipeline Controls for active runs
  - "📄 Log" button for each run in Recent Runs list
  
- **Log Viewer Controls**:
  - 🔄 Refresh: Manually reload log content
  - 💾 Download: Save complete log file
  - ▶️/⏸️ Auto-refresh toggle: Enable/disable automatic updates
  - Auto-scroll checkbox: Follow log output automatically
  
- **Log Information Display**:
  - Shows log file path
  - Displays total line count
  - Indicates run status (Running/Completed)

#### Technical Implementation
- Three new API endpoints:
  - `GET /api/run_log/<run_id>` - Fetch log content with optional tail/start parameters
  - `GET /api/run_log/<run_id>/stream` - Server-Sent Events for live streaming
  - `GET /api/run_log/<run_id>/download` - Download complete log file
  
- Enhanced NextflowMonitor:
  - Automatic log file discovery in multiple locations
  - Log path tracking and caching
  - Status reporting includes log file location
  
- Updated UI Components:
  - Full-screen log viewer modal
  - Dark-themed log container (#1e1e1e background)
  - Monospace font rendering (Courier New)
  - Responsive design with 60vh scrollable area
  
- Run List Enhancement:
  - Restructured layout to flex display
  - Added log button to each run item
  - Improved click handling with event propagation control

#### Documentation
- LOG_VIEWER_GUIDE.md - Comprehensive user guide
- LOG_VIEWER_QUICK_REFERENCE.md - Quick reference for users
- LOG_VIEWER_TESTING.md - Complete testing procedures
- LOG_VIEWER_IMPLEMENTATION.md - Technical implementation details
- LOG_VIEWER_FEATURE_SUMMARY.md - Complete feature overview

#### Files Modified
- app.py - Added log viewer API endpoints
- nextflow_monitor.py - Enhanced with log tracking
- templates/index.html - Added log viewer modal and buttons
- static/script.js - Added log viewer JavaScript functions
- static/style.css - Updated run-item styling for flex layout
- README.md - Added log viewer documentation references

### Improved
- Run list now displays with better layout and spacing
- Pipeline controls section includes log access
- Better error messaging for missing log files

## [1.0.0] - 2025-11-08

### Added - Initial Release

#### Core Features
- Flask web server with REST API
- Responsive HTML/CSS/JavaScript frontend
- Automatic samplesheet generation from folders
- Support for ONT (POD5, BAM) and PacBio (BAM) data
- Real-time pipeline execution monitoring
- Run history and management
- Command preview functionality

#### Parameters
- All nf-core/methylong parameters exposed
- Organized into logical tabs:
  - Mod Calling Options
  - Preprocessing Options
  - Alignment Options
  - Pileup Options
  - DMR Analysis Options
  - Fiber-seq Options
  - Other Options
- Default values from dev branch schema
- Parameter validation

#### User Interface
- Modern, clean design with gradient header
- Responsive layout for mobile and desktop
- Tab-based parameter organization
- Real-time status updates (5-second intervals)
- Visual status indicators (running, completed, failed)
- Alert system for user feedback
- File scanning preview

#### Documentation
- GETTING_STARTED.md - Comprehensive beginner guide
- QUICKSTART.md - Fast 3-step setup guide
- README.md - Complete documentation
- EXAMPLES.md - Configuration examples
- PARAMETERS.md - Full parameter reference
- PROJECT_OVERVIEW.md - Technical architecture
- SUMMARY.md - Project completion summary

#### Scripts
- start.sh - Easy server startup
- test_setup.sh - Setup verification with colored output

#### API Endpoints
- POST /api/scan_folder - Scan folders for raw files
- POST /api/generate_samplesheet - Generate samplesheet
- POST /api/run_pipeline - Start pipeline execution
- GET /api/run_status/<run_id> - Get run status
- GET /api/list_runs - List all runs
- GET /download_samplesheet/<filename> - Download samplesheet

#### Pipeline Integration
- Compatible with nf-core/methylong dev branch
- Targets version 2.0.0+
- Supports all execution profiles (Docker, Singularity, Conda, etc.)
- Automatic run ID generation
- Separate output directories per run

### Technical Details

#### Backend
- Flask 3.0.0
- Python 3.7+ compatible
- Threading for async pipeline execution
- JSON-based configuration
- File system operations for scanning

#### Frontend
- HTML5 semantic markup
- CSS3 with modern features (Grid, Flexbox, animations)
- Vanilla JavaScript (no dependencies)
- Responsive breakpoints for mobile
- Color-coded status system

#### File Support
- ONT: .bam, .pod5
- PacBio: .bam
- Reference: .fa, .fasta, .fna (optionally gzipped)

### Default Values (Dev Branch)

```yaml
dorado_model: sup
dorado_modification: 5mC_5hmC
ont_aligner: dorado
pacbio_aligner: pbmm2
pacbio_modcaller: jasmine
pileup_method: pbcpgtools
pileup_count: model
haplotype_dmrer: dss
population_dmrer: dss
publish_dir_mode: copy
```

### Known Limitations

1. Pipeline must be run locally or on accessible compute
2. Requires Nextflow installation
3. Requires container runtime (Docker/Singularity) or Conda
4. Single-user mode (no authentication)
5. No pipeline log streaming (shows final output only)

### Future Enhancements (Potential)

- [ ] User authentication and multi-user support
- [ ] Live log streaming during execution
- [ ] Pipeline result visualization
- [ ] Preset configuration templates
- [ ] Batch job submission
- [ ] Integration with compute clusters
- [ ] Pipeline version selection
- [ ] Advanced file validation
- [ ] Result file browser
- [ ] Email notification configuration

### Dependencies

```
Flask==3.0.0
```

External requirements:
- Nextflow (any recent version)
- Docker/Singularity/Conda (for pipeline)

### Compatibility

- **Pipeline**: nf-core/methylong dev branch
- **Python**: 3.7+
- **Browsers**: Modern browsers (Chrome, Firefox, Safari, Edge)
- **OS**: Linux, macOS, Windows (with WSL)

### Credits

- **Pipeline**: nf-core/methylong team
- **nf-core**: nf-core community
- **Documentation**: Based on nf-core/methylong official docs

### License

This web GUI is provided as-is for use with the nf-core/methylong pipeline.

---

## Version Format

[MAJOR.MINOR.PATCH] - YYYY-MM-DD

### Version Semantics

- **MAJOR**: Breaking changes or major feature additions
- **MINOR**: New features, backwards compatible
- **PATCH**: Bug fixes and minor improvements

### Release Notes

This is the initial release (v1.0.0) of methylong-gui, a complete web-based interface for the nf-core/methylong pipeline. All core features are implemented and tested.

For updates and improvements, check this changelog in future releases.
