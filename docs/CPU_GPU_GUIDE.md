# CPU/GPU Configuration Guide for Dorado

## Overview

The methylong-gui now allows you to select whether Dorado basecaller and aligner use CPU or GPU resources. This is done through the `ext.args` parameters that are passed directly to Dorado.

## Where to Find

### Dorado Basecaller Device
**Location:** Pipeline Parameters → Mod Calling tab → Dorado Device

**Options:**
- **Auto (default)** - Let Dorado automatically select the best device
- **CPU Only** - Force CPU usage
- **GPU (CUDA - All GPUs)** - Use all available CUDA GPUs
- **GPU (CUDA - GPU 0-3)** - Use specific GPU by ID

### Dorado Aligner Device
**Location:** Pipeline Parameters → Alignment tab → Dorado Aligner Device

**Options:**
- **Auto (default)** - Let Dorado automatically select the best device
- **CPU Only** - Force CPU usage
- **GPU (CUDA - All GPUs)** - Use all available CUDA GPUs
- **GPU (CUDA - GPU 0-3)** - Use specific GPU by ID

## Device Options Explained

### Auto (Default)
```bash
# No --device flag is added
# Dorado will automatically select GPU if available, otherwise CPU
```

**When to use:**
- You want Dorado to automatically detect and use GPU
- You're not sure what's available
- Standard workflow

### CPU Only
```bash
--dorado_ext_args "--device cpu"
--dorado_aligner_ext_args "--device cpu"
```

**When to use:**
- No GPU available
- GPU is being used by other processes
- Debugging or testing
- Small datasets where GPU overhead isn't worth it

**Performance:**
- Slower than GPU (10-50x depending on model)
- More consistent timing
- Lower memory usage
- Good for small datasets

### GPU (CUDA - All GPUs)
```bash
--dorado_ext_args "--device cuda:all"
--dorado_aligner_ext_args "--device cuda:all"
```

**When to use:**
- Multiple GPUs available
- Large datasets
- Maximum throughput needed
- Dorado will distribute work across all GPUs

**Performance:**
- Fastest option for large datasets
- Scales well with multiple GPUs
- High memory usage
- Requires CUDA-capable GPU(s)

### GPU (CUDA - GPU 0, 1, 2, 3)
```bash
--dorado_ext_args "--device cuda:0"
--dorado_aligner_ext_args "--device cuda:1"
```

**When to use:**
- Specific GPU selection needed
- Running multiple pipelines
- GPU 0 is busy with other tasks
- Debugging GPU-specific issues

**Example scenarios:**
- Use GPU 0 for basecalling, GPU 1 for alignment
- Reserve GPU 0 for another pipeline
- Test different GPUs for performance

## System Requirements

### For CPU
- No special requirements
- Any modern CPU works
- More CPU cores = better performance

### For GPU
**CUDA Support Required:**
- NVIDIA GPU with CUDA support
- CUDA toolkit installed
- Compatible drivers

**Check GPU availability:**
```bash
# Check NVIDIA GPU
nvidia-smi

# Check CUDA version
nvcc --version

# Test Dorado GPU access
dorado basecaller --list-devices
```

**Minimum GPU specs:**
- NVIDIA GPU with Compute Capability ≥ 7.0
- 8GB+ VRAM recommended
- 16GB+ VRAM for SUP models

## Performance Comparison

### Basecalling (typical values)

| Device | Speed (bases/sec) | Time for 10GB POD5 |
|--------|-------------------|---------------------|
| CPU (32 cores) | ~1-2M | ~24 hours |
| GPU (RTX 3090) | ~20-40M | ~2-3 hours |
| GPU (A100) | ~50-80M | ~1 hour |

### Alignment (typical values)

| Device | Speed (reads/sec) | Time for 5M reads |
|--------|-------------------|-------------------|
| CPU (32 cores) | ~5-10K | ~10-15 min |
| GPU (RTX 3090) | ~50-100K | ~1-2 min |

*Note: Actual performance varies by model, read length, and hardware*

## Configuration Examples

### Example 1: All CPU (No GPU Available)
```
Dorado Device: CPU Only
Dorado Aligner Device: CPU Only
```

**Command generated:**
```bash
nextflow run nf-core/methylong -r dev \
  --dorado_ext_args "--device cpu" \
  --dorado_aligner_ext_args "--device cpu"
```

### Example 2: Auto Detection (Recommended)
```
Dorado Device: Auto (default)
Dorado Aligner Device: Auto (default)
```

**Command generated:**
```bash
nextflow run nf-core/methylong -r dev
# No device flags - Dorado auto-selects
```

### Example 3: Use All GPUs
```
Dorado Device: GPU (CUDA - All GPUs)
Dorado Aligner Device: GPU (CUDA - All GPUs)
```

**Command generated:**
```bash
nextflow run nf-core/methylong -r dev \
  --dorado_ext_args "--device cuda:all" \
  --dorado_aligner_ext_args "--device cuda:all"
```

### Example 4: Separate GPUs for Each Task
```
Dorado Device: GPU (CUDA - GPU 0)
Dorado Aligner Device: GPU (CUDA - GPU 1)
```

**Command generated:**
```bash
nextflow run nf-core/methylong -r dev \
  --dorado_ext_args "--device cuda:0" \
  --dorado_aligner_ext_args "--device cuda:1"
```

### Example 5: GPU for Basecalling, CPU for Alignment
```
Dorado Device: GPU (CUDA - All GPUs)
Dorado Aligner Device: CPU Only
```

**Command generated:**
```bash
nextflow run nf-core/methylong -r dev \
  --dorado_ext_args "--device cuda:all" \
  --dorado_aligner_ext_args "--device cpu"
```

## Troubleshooting

### Issue: "CUDA out of memory"

**Solutions:**
1. Use CPU instead: `--device cpu`
2. Use single GPU: `--device cuda:0`
3. Reduce batch size (requires custom ext.args)
4. Close other GPU processes

### Issue: "No CUDA devices found"

**Check:**
```bash
nvidia-smi
# Should show GPU(s)

dorado basecaller --list-devices
# Should show cuda devices
```

**Solutions:**
1. Install NVIDIA drivers
2. Install CUDA toolkit
3. Use CPU: `--device cpu`
4. Check Docker/Singularity GPU support

### Issue: Slow Performance with GPU

**Possible causes:**
- GPU not actually being used
- Small dataset (GPU overhead)
- Old GPU model
- Insufficient VRAM

**Solutions:**
1. Check GPU usage: `nvidia-smi` while running
2. Verify device selection in logs
3. Try different GPU if multiple available
4. Use CPU for small datasets

### Issue: Multiple Pipelines Fighting for GPU

**Solution:**
Assign different GPUs:
- Pipeline 1: `--device cuda:0`
- Pipeline 2: `--device cuda:1`

Or run sequentially on same GPU

## Best Practices

### 1. For Large Datasets (>50GB)
✅ Use GPU (cuda:all)
✅ Use SUP model if quality is important
✅ Let basecalling and alignment share all GPUs

### 2. For Small Datasets (<10GB)
✅ Use Auto or CPU
✅ GPU overhead may not be worth it
✅ CPU is more consistent

### 3. For Multiple Simultaneous Runs
✅ Assign specific GPUs to each run
✅ Monitor GPU memory with nvidia-smi
✅ Consider staggering start times

### 4. For Debugging
✅ Use CPU for reproducibility
✅ Easier to debug without GPU complications
✅ Consistent timing

### 5. For Production
✅ Use Auto (default)
✅ Let Dorado optimize
✅ Monitor performance
✅ Adjust based on actual usage

## Docker/Singularity Considerations

### Docker
Ensure GPU support enabled:
```bash
docker run --gpus all ...
```

In GUI, profile should be:
```
docker,gpu  # or
singularity,gpu
```

### Singularity/Apptainer
GPU support should work by default:
```bash
singularity run --nv ...
```

## Verification

### Check if GPU is Being Used

**During run:**
```bash
# Watch GPU usage
watch -n 1 nvidia-smi

# Should show dorado process
# GPU usage should be high (80-100%)
```

**In logs:**
```bash
# Check Nextflow log
less .nextflow.log

# Look for:
# "Using device: cuda:0" or similar
```

**In work directory:**
```bash
# Find Dorado work directory
find work/ -name "dorado*"

# Check .command.log
cat work/xx/yy/.command.log | grep device
```

## Summary

**Quick Selection Guide:**

| Scenario | Basecaller | Aligner |
|----------|------------|---------|
| Default / Unsure | Auto | Auto |
| No GPU | CPU Only | CPU Only |
| Fast + Have GPU | cuda:all | cuda:all |
| Multiple GPUs | cuda:0 | cuda:1 |
| Small dataset | CPU Only | Auto |
| Debugging | CPU Only | CPU Only |

**Remember:**
- Auto is smart and usually best
- CPU works but is slower
- GPU requires CUDA-capable hardware
- Monitor with nvidia-smi when using GPU
- Different tasks can use different devices

**Need Help?**
1. Check GPU: `nvidia-smi`
2. List devices: `dorado basecaller --list-devices`
3. Check logs: `.nextflow.log` and work directories
4. Try CPU if GPU issues persist
