# methylong-gui v3.0 - Quick Reference Card

## 🚀 Quick Start
```bash
cd methylong-gui
./start.sh
# Open http://localhost:5000
```

## 📋 Workflow Checklist

### Step 1: Input Configuration
- [ ] Click "📁 Browse" for raw data folder
- [ ] Click "Scan Folder" to verify files
- [ ] Click "📄 Browse" for reference genome
- [ ] Select sequencing method (ONT/PacBio)
- [ ] Click "Generate Samplesheet"

### Step 2: Output Configuration
- [ ] Click "📁 Browse" for output directory (or use default)
- [ ] Select execution profile (docker/singularity)
- [ ] Select resource profile (optional but recommended)

### Step 3: Configure Parameters
- [ ] **Mod Calling**: Choose Dorado device (CPU/GPU)
- [ ] **Alignment**: Choose Dorado aligner device
- [ ] **Pileup**: Configure output format
- [ ] **DMR**: Enable if comparing groups
- [ ] **Fiber-seq**: Enable if needed

### Step 4: Run
- [ ] Click "Preview Command" (optional)
- [ ] Click "Run Pipeline"
- [ ] Monitor status in Pipeline Status section

## 🎨 Color Scheme (University of Otago)
- **Primary**: #00508F (Otago Blue)
- **Secondary**: #FFB81C (Otago Gold)

## ⚙️ Resource Profile Quick Create

```
Profile ID: workstation_16c64g
Name: My Workstation
Max CPUs: 16
Max Memory: 64 GB
Max Time: 72 hours
Max Forks: 4

Process Low: 2 CPUs, 8 GB, 6 h
Process Medium: 6 CPUs, 24 GB, 12 h
Process High: 12 CPUs, 48 GB, 24 h

Override Dorado: 12 CPUs, 32 GB ✓
Override Minimap2: 12 CPUs, 24 GB ✓
Override DMR: 8 CPUs, 16 GB ✓
```

## 🔧 Common Settings

### For GPU System
- Dorado Device: `GPU (CUDA - All GPUs)`
- Dorado Aligner Device: `GPU (CUDA - All GPUs)`

### For CPU-Only System
- Dorado Device: `CPU Only`
- Dorado Aligner Device: `CPU Only`

### For ONT Data
- Method: `ONT`
- File types: `.bam`, `.pod5`
- Aligner: `Dorado` (default)

### For PacBio Data
- Method: `PacBio`
- File types: `.bam`
- Aligner: `pbmm2` (default)

## 📊 Monitoring

### Status Indicators
- 🟢 **completed** - Success
- 🔵 **running** - In progress
- 🟡 **queued** - Waiting to start
- 🟠 **paused** - Paused by user
- 🔴 **failed** - Error occurred
- ⚫ **cancelled** - Stopped by user

### Controls
- ⏸️ **Pause**: Temporarily stop
- ▶️ **Resume**: Continue from pause
- ⏹️ **Cancel**: Stop and clean up

## 🗄️ Database Tables

| Table | Content |
|-------|---------|
| pipeline_runs | Run metadata |
| pipeline_steps | Step tracking |
| modkit_pileup_results | Methylation calls |
| dmr_results | DMR analysis |
| fiberseq_results | Fiber-seq data |

## 🔍 Common Issues

### Database Locked
```bash
pkill -f app.py
rm methylong_data.duckdb.wal
./start.sh
```

### Generate Samplesheet Not Working
1. Make sure files are found in scan
2. Check console (F12) for errors
3. Verify reference genome path exists

### Out of Memory
1. Create resource profile with lower limits
2. Reduce maxForks
3. Use smaller test dataset

### GPU Not Detected
```bash
nvidia-smi  # Check GPU
# Set device to specific GPU: cuda:0
```

## 📝 Samplesheet Format

```csv
group,sample,path,ref,method
group1,sample1,/path/to/file.bam,/path/to/ref.fa,ont
group1,sample2,/path/to/file.pod5,/path/to/ref.fa,ont
group2,sample3,/path/to/file.bam,/path/to/ref.fa,ont
```

## 🔗 Links

- Pipeline: https://nf-co.re/methylong
- Docs: https://nf-co.re/methylong/usage
- Parameters: https://nf-co.re/methylong/parameters

## 💾 Backup Important Files

```bash
# Backup database
cp methylong_data.duckdb methylong_data.backup.duckdb

# Backup profiles
tar -czf profiles_backup.tar.gz profiles/

# Backup samplesheets
tar -czf uploads_backup.tar.gz uploads/
```

## 🎯 Performance Tips

1. **Use GPU** for Dorado (10-50x faster)
2. **Create resource profile** matching your hardware
3. **Use SSD** for output directory
4. **Keep files local** (not network)
5. **Set appropriate maxForks** (don't overload)

## 📱 Browser Support

✅ Chrome 90+
✅ Firefox 88+
✅ Safari 14+
✅ Edge 90+

## 🆘 Getting Help

1. Check USER_GUIDE_v3.md
2. Check TROUBLESHOOTING.md
3. View console logs (F12)
4. Check Nextflow logs in output directory

## ✨ New in v3.0

- ✅ Fixed database locking
- ✅ Fixed generate samplesheet button
- ✅ Browse for output directory
- ✅ GPU/CPU device selection
- ✅ Resource profile management
- ✅ University of Otago colors

---

**Version**: 3.0.0 | **Status**: Production Ready ✅
