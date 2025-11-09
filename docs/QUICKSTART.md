# Quick Start Guide

## Step 1: Installation

```bash
cd methylong-gui
pip install -r requirements.txt
```

## Step 2: Start the Server

```bash
./start.sh
```

Or manually:
```bash
python3 app.py
```

## Step 3: Open Browser

Navigate to: `http://localhost:5000`

## Step 4: Prepare Your Data

### Option A: Use Folder Scanner (Recommended)

1. **Select "Generate from Folder"**
2. **Enter paths:**
   - Raw Data Folder: `/path/to/your/raw/files`
   - Reference Genome: `/path/to/reference.fasta`
   - Sequencing Method: Choose ONT or PacBio

3. **Click "Scan Folder"** to preview files
4. **Click "Generate Samplesheet"** to create input CSV

### Option B: Use Existing Samplesheet

1. **Select "Use Existing Samplesheet"**
2. **Enter path:** `/path/to/samplesheet.csv`

## Step 5: Configure Parameters

### Essential Settings (Already have defaults)
- ✅ Dorado model: `sup`
- ✅ Dorado modification: `5mC_5hmC`
- ✅ Aligners: Pre-configured
- ✅ Output directory: `./results`

### Optional Customizations

**For PacBio unmodified BAM:**
- Enable "PacBio Modification Calling"

**For Fiber-seq:**
- Enable "Fiber-seq Analysis"
- Set appropriate modifications (e.g., `5mCG_5hmCG 6mA`)

**For Population DMR:**
- Enable "Population-Scale DMR Analysis"
- Enter Group A and Group B names

## Step 6: Run Pipeline

1. **Click "Preview Command"** to verify settings
2. **Click "Run Pipeline"** to start
3. **Monitor progress** in the Pipeline Status section

## Step 7: Check Results

Results are saved to:
```
results/<run-id>/
```

## Common Workflows

### Workflow 1: Basic ONT Analysis
```
1. Folder with .pod5 or .bam files
2. Reference genome
3. Method: ONT
4. Generate samplesheet
5. Run with defaults
```

### Workflow 2: PacBio with Mod Calling
```
1. Folder with .bam files (unmodified)
2. Reference genome
3. Method: PacBio
4. Enable "PacBio Modification Calling"
5. Generate samplesheet
6. Run pipeline
```

### Workflow 3: DMR Between Groups
```
1. Prepare samplesheet with groups
2. Enable "Population-Scale DMR"
3. Set Group A = "control"
4. Set Group B = "treatment"
5. Run pipeline
```

## Troubleshooting

### "No files found"
- Check folder path is correct
- Verify files have correct extensions (.bam, .pod5)
- Check read permissions

### "Pipeline not starting"
- Ensure Nextflow is installed: `nextflow -version`
- Check Docker/Singularity is running
- Verify input paths exist

### "Status not updating"
- Refresh the page
- Check browser console (F12)
- Verify Flask server is running

## Tips

1. **Use Preview Command** to verify parameters before running
2. **Save generated samplesheets** for future use
3. **Check Run History** to monitor multiple analyses
4. **Use Docker profile** for easiest setup (if available)

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [EXAMPLES.md](EXAMPLES.md) for more configuration examples
- Visit [nf-co.re/methylong](https://nf-co.re/methylong) for pipeline documentation

## Getting Help

- Pipeline issues: [GitHub Issues](https://github.com/nf-core/methylong/issues)
- Pipeline questions: [nf-core Slack](https://nf-co.re/join/slack)
- Check logs in browser console and server output
