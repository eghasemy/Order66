# Resource Profiles Guide

## Overview

Resource profiles allow you to configure CPU, memory, and time limits for your methylong pipeline runs. Instead of manually setting these parameters every time, you can create reusable profiles tailored to different machines or use cases.

## Quick Start

### Using Default Profiles

The GUI comes with 3 pre-configured profiles:

1. **Laptop / Small Desktop** - 8 cores, 16GB RAM
2. **Workstation / Mid-range Server** - 16 cores, 64GB RAM (Recommended)
3. **HPC / High-end Server** - 64+ cores, 256GB+ RAM

**To use a profile:**
1. In the "Configuration" section, find "Resource Profile"
2. Select a profile from the dropdown
3. Run your pipeline as normal

### Creating Custom Profiles

**To create a new profile:**
1. Click "⚙️ Manage Profiles" button
2. Click "Create New" tab
3. Fill in the form:
   - Profile ID (unique identifier)
   - Profile Name (display name)
   - Resource limits (CPUs, memory, time)
   - Process label defaults
   - Optional process overrides
4. Click "Save Profile"

## Profile Structure

### Resource Limits (Hard Caps)

These are the maximum resources Nextflow will **never** exceed:

```groovy
process {
  resourceLimits = [ 
    cpus: 16,       // Maximum CPUs to use
    memory: 64.GB,  // Maximum memory to allocate
    time: 72.h      // Maximum time for any process
  ]
  maxForks = 4      // Max parallel tasks
}
```

**Important:** Set these based on your actual machine capabilities!

### Process Labels

nf-core pipelines label processes as `low`, `medium`, or `high`. Your profile defines defaults for each:

| Label | Use Case | Example Processes |
|-------|----------|-------------------|
| `process_low` | Quick, light tasks | File format conversion, stats |
| `process_medium` | Moderate tasks | Quality control, filtering |
| `process_high` | Heavy tasks | Alignment, calling mods |

**Retry Mechanism:**
Each label uses `task.attempt` multiplier. If a process fails due to resources, Nextflow automatically retries with 2x, then 3x resources:
- Attempt 1: `cpus = 6`
- Attempt 2: `cpus = 12` 
- Attempt 3: `cpus = 18`

### Process Overrides

Override specific process requirements by name pattern:

```groovy
process {
  withName: /DORADO_.*/ { cpus = 12; memory = 32.GB }   // Basecalling/alignment
  withName: /MINIMAP2.*/ { cpus = 12; memory = 24.GB }  // Long-read mapping
  withName: /DMR_.*/     { cpus = 8;  memory = 16.GB }  // DMR analysis
}
```

These override the label defaults for matching processes.

## Default Profiles Explained

### 1. Laptop Profile

**Best for:**
- Laptops and small workstations
- Development and testing
- Small datasets

**Specs:**
- 8 CPUs, 16GB RAM max
- 2 parallel tasks
- Conservative resource allocation

**Configuration:**
```groovy
resourceLimits = [ cpus: 8, memory: 16.GB, time: 48.h ]
maxForks = 2

process_low:    2 CPUs,  4GB,  6h
process_medium: 4 CPUs,  8GB, 12h
process_high:   6 CPUs, 12GB, 24h

Overrides:
  DORADO:   6 CPUs, 12GB
  MINIMAP2: 6 CPUs,  8GB
  DMR:      4 CPUs,  8GB
```

### 2. Workstation Profile (Recommended)

**Best for:**
- Typical workstations
- Mid-range servers
- Production runs on medium datasets

**Specs:**
- 16 CPUs, 64GB RAM max
- 4 parallel tasks
- Balanced resource allocation

**Configuration:**
```groovy
resourceLimits = [ cpus: 16, memory: 64.GB, time: 72.h ]
maxForks = 4

process_low:    2 CPUs,  8GB,  6h
process_medium: 6 CPUs, 24GB, 12h
process_high:  12 CPUs, 48GB, 24h

Overrides:
  DORADO:   12 CPUs, 32GB
  MINIMAP2: 12 CPUs, 24GB
  DMR:       8 CPUs, 16GB
```

### 3. HPC Profile

**Best for:**
- HPC clusters
- High-end servers
- Large datasets

**Specs:**
- 64 CPUs, 256GB RAM max
- 8 parallel tasks
- Aggressive resource allocation

**Configuration:**
```groovy
resourceLimits = [ cpus: 64, memory: 256.GB, time: 168.h ]
maxForks = 8

process_low:    4 CPUs,  16GB,  6h
process_medium: 16 CPUs,  64GB, 12h
process_high:   32 CPUs, 128GB, 24h

Overrides:
  DORADO:   24 CPUs, 64GB
  MINIMAP2: 24 CPUs, 48GB
  DMR:      16 CPUs, 32GB
```

## Creating Custom Profiles

### Example: Moderate Server (24 cores, 96GB RAM)

**Step 1: Open Profile Manager**
- Click "⚙️ Manage Profiles"
- Go to "Create New" tab

**Step 2: Basic Info**
```
Profile ID: moderate_server
Profile Name: Moderate Server (24 cores)
Description: For servers with 24 cores and 96GB RAM
```

**Step 3: Resource Limits**
```
Max CPUs: 24
Max Memory: 96 GB
Max Time: 96 hours
Max Parallel Tasks: 6
```

**Step 4: Process Labels**
```
process_low:    4 CPUs, 12GB,  6h
process_medium: 12 CPUs, 36GB, 12h
process_high:   20 CPUs, 72GB, 24h
```

**Step 5: Process Overrides** (Optional)
```
☑ Override Dorado:   CPUs: 18, Memory: 48GB
☑ Override Minimap2: CPUs: 18, Memory: 36GB
☑ Override DMR:      CPUs: 12, Memory: 24GB
```

**Step 6: Save**
- Click "Save Profile"
- Profile is now available in dropdown

## Managing Profiles

### View Profiles
- Click "⚙️ Manage Profiles"
- "Select Profile" tab shows all profiles
- Click "View" to see configuration

### Use a Profile
- Select profile from dropdown in main interface
- Or click "Use" button in profile manager

### Duplicate a Profile
- Click "Duplicate" on any profile
- Enter new ID and name
- Edit as needed

### Edit Custom Profiles
- Go to "Edit Profile" tab
- Select profile from dropdown
- Make changes and save
- **Note:** Cannot edit default profiles

### Delete Custom Profiles
- Click "Delete" button (red)
- Confirm deletion
- **Note:** Cannot delete default profiles

## Profile Files

Profiles are stored in two places:

### 1. Profile Database
`profiles/resource_profiles.json` - Stores all profile metadata

### 2. Config Files
`profiles/configs/<profile_id>.config` - Nextflow config files

**Example:** When you select "workstation" profile, the pipeline uses:
```bash
nextflow run nf-core/methylong \
  -c profiles/configs/workstation.config \
  <other parameters>
```

## Best Practices

### 1. Start Conservative
- Begin with a profile slightly under your machine's capacity
- Leave ~20% headroom for system processes
- Example: 32 core machine → use 24-28 cores max

### 2. Set Appropriate Forks
- `maxForks` controls parallel tasks
- More forks = faster but more memory usage
- Rule of thumb: `maxForks = total_cpus / high_cpus`
- Example: 16 CPUs, high=12 → maxForks=2-3

### 3. Consider Memory Carefully
- Dorado basecalling: 2-3GB per CPU
- Alignment: 1.5-2GB per CPU
- DMR analysis: 2GB per CPU
- Always leave 4-8GB for system

### 4. Balance CPU and Memory
Bad example:
```groovy
process_high { cpus = 16; memory = 8.GB }  // ❌ 0.5GB per CPU - too little
```

Good example:
```groovy
process_high { cpus = 12; memory = 24.GB }  // ✓ 2GB per CPU - reasonable
```

### 5. Use Process Overrides
Known heavy processes should get extra resources:
```groovy
withName: /DORADO_.*/ {
  cpus = { Math.min(12, task.attempt * 8) }
  memory = { Math.min(32.GB, 16.GB * task.attempt) }
}
```

### 6. Test Before Large Runs
- Create test profile
- Run small dataset
- Monitor with `top` or `htop`
- Adjust if needed

## Common Scenarios

### Scenario 1: Out of Memory Errors

**Problem:** Process killed with "out of memory"

**Solutions:**
1. Increase memory for that process label
2. Add process override for specific process
3. Reduce `maxForks` to run fewer tasks in parallel
4. Let retry mechanism handle it (2x, 3x memory)

### Scenario 2: Too Slow

**Problem:** Pipeline runs but very slowly

**Solutions:**
1. Increase `maxForks` if you have spare resources
2. Increase CPUs for heavy processes
3. Check if GPU is being used (see CPU_GPU_GUIDE.md)

### Scenario 3: System Freezes

**Problem:** Machine becomes unresponsive

**Solutions:**
1. Decrease resource limits
2. Reduce `maxForks`
3. Leave more headroom (use 60-70% of capacity)

### Scenario 4: Multiple Pipelines

**Problem:** Running multiple pipelines simultaneously

**Solutions:**
1. Create separate profiles with reduced resources
2. Example: 32 core machine, 2 pipelines
   - Profile 1: 16 cores, maxForks=3
   - Profile 2: 16 cores, maxForks=3
3. Or run sequentially

## Advanced: Process-Specific Overrides

### By Process Name Pattern

```groovy
// All Dorado processes
withName: /DORADO_.*/ { cpus = 12 }

// Specific process
withName: 'DORADO_BASECALLER' { cpus = 16 }

// Multiple patterns
withName: /DORADO_.*|MINIMAP2.*/ { memory = 32.GB }
```

### By Label

```groovy
// All high-labeled processes
withLabel: process_high {
  cpus = { 12 * task.attempt }
  memory = { 48.GB * task.attempt }
}

// Custom label
withLabel: 'gpu_process' {
  cpus = 8
  memory = 16.GB
  clusterOptions = '--gres=gpu:1'
}
```

### Conditional Resources

```groovy
process {
  withName: /DORADO_.*/ {
    cpus = { params.use_gpu ? 8 : 16 }
    memory = { params.use_gpu ? 16.GB : 32.GB }
  }
}
```

## Monitoring Resources

### During Run

Check resource usage:
```bash
# CPU and memory
top
htop

# GPU
nvidia-smi

# Nextflow report
# After run completes, check:
# - timeline.html (timing)
# - trace.txt (resource usage)
```

### After Run

Check Nextflow reports:
- `timeline.html` - Visual timeline of all processes
- `trace.txt` - Detailed resource usage per task
- `report.html` - Overall statistics

Look for:
- Processes at resource limits
- Failed tasks
- Long queue times

## Troubleshooting

### Profile Not Applied

**Check:**
1. Profile selected in dropdown?
2. Config file exists: `ls profiles/configs/<profile>.config`
3. Nextflow command shows `-c` flag?

### Processes Use Wrong Resources

**Check:**
1. Process name pattern matches
2. Label assignment correct
3. Override vs label priority (overrides win)

### Out of Memory Despite Limits

**Possible causes:**
1. Multiple tasks running simultaneously
2. Java heap size too large
3. Nextflow itself using memory

**Solutions:**
```bash
# Reduce parallel tasks
maxForks = 2

# Limit Nextflow memory
export NXF_OPTS='-Xms512m -Xmx4g'
```

### Config Syntax Errors

**Check:**
- Missing commas
- Missing closing braces
- Correct units (GB, MB, h, m)
- Quote strings if needed

View generated config:
```bash
cat profiles/configs/<profile>.config
```

## API Access

Programmatically manage profiles:

```bash
# List profiles
curl http://localhost:5000/api/resource_profiles

# Get specific profile
curl http://localhost:5000/api/resource_profiles/workstation

# Create profile
curl -X POST http://localhost:5000/api/resource_profiles \
  -H "Content-Type: application/json" \
  -d '{"profile_id": "test", "profile_data": {...}}'

# Delete profile
curl -X DELETE http://localhost:5000/api/resource_profiles/test
```

## Summary

**Quick checklist for choosing/creating a profile:**

- [ ] Know your machine specs (CPUs, RAM)
- [ ] Choose default profile or create custom
- [ ] Set limits to 70-80% of capacity
- [ ] Configure maxForks based on process requirements
- [ ] Set process labels appropriately
- [ ] Add overrides for known heavy processes
- [ ] Test with small dataset
- [ ] Monitor and adjust as needed

**Remember:**
- Profiles are reusable across runs
- Default profiles cover most use cases
- Custom profiles for specific machines
- Monitor first run to validate settings
- Adjust based on actual usage

**Need help?**
- Check Nextflow logs: `.nextflow.log`
- Review reports: `timeline.html`, `trace.txt`
- See TROUBLESHOOTING.md
- Check nf-core/methylong documentation
