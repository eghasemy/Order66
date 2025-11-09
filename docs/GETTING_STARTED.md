# Getting Started with methylong-gui

Welcome! This guide will help you get up and running with the nf-core/methylong Web GUI.

## 🎯 What is This?

A user-friendly web interface for running the [nf-core/methylong](https://nf-co.re/methylong) pipeline, which performs:
- DNA methylation calling from long-read sequencing data
- Support for Oxford Nanopore (ONT) and PacBio HiFi data
- Differential methylation analysis (DMR)
- Fiber-seq analysis
- Quality control and reporting

## 🚀 Quick Setup (3 Steps)

### Step 1: Install Dependencies

```bash
# Install Flask
pip3 install -r requirements.txt

# Verify Nextflow is installed
nextflow -version
```

### Step 2: Start the Server

```bash
./start.sh
```

### Step 3: Open Browser

Navigate to: **http://localhost:5000**

That's it! You're ready to go. 🎉

## 📖 Basic Usage

### Scenario 1: I have a folder of raw sequencing files

1. **In the web GUI:**
   - Select "Generate from Folder"
   - Enter your folder path (e.g., `/data/my_samples/`)
   - Enter your reference genome path (e.g., `/refs/hg38.fa`)
   - Choose method (ONT or PacBio)
   - Click "Scan Folder" to preview
   - Click "Generate Samplesheet"

2. **Configure parameters (optional):**
   - Most parameters have sensible defaults
   - Browse tabs to customize if needed

3. **Run:**
   - Click "Preview Command" to verify
   - Click "Run Pipeline"
   - Monitor progress in the status section

### Scenario 2: I already have a samplesheet

1. **In the web GUI:**
   - Select "Use Existing Samplesheet"
   - Enter path to your CSV file
   - Configure parameters as needed
   - Click "Run Pipeline"

## 📁 File Requirements

### ONT Data
- **Input formats**: `.bam` (unaligned, mod-called) or `.pod5`
- **Reference**: `.fa`, `.fasta`, or `.fna` (optionally gzipped)

### PacBio Data
- **Input formats**: `.bam` (unaligned HiFi, with or without mods)
- **Reference**: `.fa`, `.fasta`, or `.fna` (optionally gzipped)

## 🎛️ Key Parameters to Know

### Must Configure
- **Input**: Your data folder or samplesheet
- **Reference genome**: Path to your reference FASTA
- **Method**: ONT or PacBio

### Commonly Adjusted
- **Execution profile**: Docker (easiest), Singularity, or Conda
- **Output directory**: Where results are saved
- **Email**: Get notified when done

### For Specific Analyses
- **PacBio mod calling**: Enable if your BAM lacks modifications
- **Fiber-seq**: Enable for Fiber-seq data analysis
- **DMR population**: Enable to compare groups (need group names)

## 📊 What You'll Get

Results are saved to `results/<run-id>/`:

```
results/<run-id>/
├── fastqc/              # Quality control
├── alignment/           # Aligned reads
├── methylation_calls/   # Methylation data
├── dmr/                 # DMR analysis (if enabled)
├── multiqc/            # Summary report
└── pipeline_info/       # Execution logs
```

**Key outputs:**
- **MultiQC Report**: `multiqc/multiqc_report.html`
- **Methylation Calls**: `.bed` files with methylation data
- **DMRs**: Differentially methylated regions (if analysis enabled)

## 💡 Common Workflows

### Basic Quality Check
```
1. Generate samplesheet from folder
2. Keep all defaults
3. Run pipeline
4. Check MultiQC report
```

### Full Analysis with DMR
```
1. Prepare samplesheet with group names
2. Enable haplotype DMR (default: on)
3. Optionally enable population DMR
4. Run pipeline
5. Check DMR results
```

### Fiber-seq Analysis
```
1. Set modifications to include 6mA
2. Enable "Fiber-seq Analysis"
3. Enable "m6A Pileup"
4. Run pipeline
```

## 🔧 Troubleshooting

### "No files found when scanning"
- Check folder path is correct
- Verify files have right extensions (.bam, .pod5)
- Ensure you have read permissions

### "Pipeline won't start"
- Run `./test_setup.sh` to check your setup
- Ensure Nextflow is installed
- Check Docker/Singularity is running
- Verify paths are absolute (start with `/`)

### "Out of memory errors"
- Increase memory in Nextflow config
- Use cluster execution instead of local
- Reduce parallel jobs

### "GUI not loading"
- Check Flask is installed: `python3 -c "import flask"`
- Verify port 5000 is not in use
- Check server terminal for errors

## 📚 Next Steps

Once you're comfortable with basics:

1. **Read full docs**: [README.md](README.md)
2. **Explore examples**: [EXAMPLES.md](EXAMPLES.md)
3. **Learn parameters**: [PARAMETERS.md](PARAMETERS.md)
4. **Check pipeline docs**: https://nf-co.re/methylong

## 🆘 Getting Help

- **Test your setup**: Run `./test_setup.sh`
- **Pipeline questions**: [nf-core Slack](https://nf-co.re/join/slack) #methylong
- **Pipeline issues**: [GitHub Issues](https://github.com/nf-core/methylong/issues)
- **General nf-core help**: https://nf-co.re/help

## ✅ Checklist for First Run

- [ ] Python 3 installed
- [ ] Flask installed (`pip3 install -r requirements.txt`)
- [ ] Nextflow installed
- [ ] Docker/Singularity available
- [ ] Raw data files ready
- [ ] Reference genome available
- [ ] Started web server (`./start.sh`)
- [ ] Opened browser to http://localhost:5000

## 🎓 Learning Resources

1. **This GUI**: Start with QUICKSTART.md
2. **Pipeline**: https://nf-co.re/methylong/usage
3. **Nextflow**: https://www.nextflow.io/docs/latest/
4. **nf-core**: https://nf-co.re/docs/usage/introduction

---

**Ready to analyze some methylation data? Open http://localhost:5000 and start exploring!** 🧬
