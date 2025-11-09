# methylong Pipeline Parameter Reference

This document provides a comprehensive reference for all parameters available in the nf-core/methylong pipeline (dev branch).

## Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `--input` | file | Path to comma-separated file containing sample information |
| `--outdir` | path | Output directory for results |

## Input/Output Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--email` | string | - | Email address for completion summary |
| `--multiqc_title` | string | - | Custom title for MultiQC report |
| `--publish_dir_mode` | string | copy | Method to save results (copy, symlink, rellink, link, move) |

## Modification Calling Options

### Dorado (ONT)
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dorado_model` | string | sup | Dorado basecalling model (sup, hac, fast) |
| `--dorado_modification` | string | 5mC_5hmC | Modification types to call (e.g., 5mC_5hmC, 6mA) |
| `--dorado_ext_args` | string | - | Additional arguments for Dorado basecaller (e.g., "--device cuda:0") |

### PacBio
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pacbio_modcall` | flag | false | Enable modification calling for PacBio unmodified BAM |
| `--pacbio_modcaller` | string | jasmine | Modcaller to use (jasmine, ccsmeth) |
| `--ccsmeth_cm_model` | file | default | Path to CCSMeth call_mods model |
| `--ccsmeth_ag_model` | file | default | Path to CCSMeth call_freqb model |

## Preprocessing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--reset` | flag | false | Remove alignment info and update flags |
| `--no_trim` | flag | false | Skip trimming in ONT workflow |

## Alignment Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--ont_aligner` | string | dorado | ONT aligner (dorado, minimap2) |
| `--dorado_aligner_ext_args` | string | - | Additional arguments for Dorado aligner (e.g., "--device cpu") |
| `--pacbio_aligner` | string | pbmm2 | PacBio aligner (pbmm2, minimap2) |

## Modification Pileup Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pileup_method` | string | pbcpgtools | Pileup method for PacBio (pbcpgtools, modkit) |
| `--pileup_count` | string | model | pbcpgtools pileup mode (model, count) |
| `--denovo` | flag | false | De novo pileup (reference-free CG site identification) |
| `--bedgraph` | flag | false | Generate BedGraph output |
| `--all_contexts` | flag | false | Pileup all methylation contexts (not just CpG) |
| `--m6a` | flag | false | Include m6A motif pileup |

## DMR Analysis Options

### Haplotype-level DMR
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--skip_snvs` | flag | false | Skip SNV calling and haplotype phasing |
| `--haplotype_dmrer` | string | dss | Haplotype DMR method (dss, modkit) |

### Population-scale DMR
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dmr_population_scale` | flag | false | Enable population-scale DMR analysis |
| `--population_dmrer` | string | dss | Population DMR method (dss, modkit) |
| `--dmr_a` | string | - | First group name for DMR comparison |
| `--dmr_b` | string | - | Second group name for DMR comparison |

## Fiber-seq Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--fiberseq` | flag | false | Enable Fiber-seq m6A calling |

## MultiQC Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--multiqc_config` | file | - | Custom config file for MultiQC |
| `--multiqc_logo` | file | - | Custom logo for MultiQC report |
| `--multiqc_methods_description` | file | - | Custom methods description for MultiQC |
| `--max_multiqc_email_size` | string | 25.MB | File size limit for attaching reports to emails |

## Advanced Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--email_on_fail` | string | - | Email address for failure notifications only |
| `--plaintext_email` | flag | false | Send plain-text email instead of HTML |
| `--monochrome_logs` | flag | false | Do not use colored log outputs |
| `--hook_url` | string | - | Incoming hook URL for messaging service |
| `--validate_params` | flag | true | Validate parameters against schema at runtime |

## Execution Profiles

Use with `-profile` flag (not `--profile`):

| Profile | Description |
|---------|-------------|
| `docker` | Use Docker containers (recommended) |
| `singularity` | Use Singularity containers |
| `apptainer` | Use Apptainer containers |
| `podman` | Use Podman containers |
| `conda` | Use Conda environments (last resort) |
| `test` | Run with test data |
| `gpu` | Enable GPU support |

## Parameter Combinations

### Complete ONT Workflow
```bash
--input samplesheet.csv \
--outdir results \
--dorado_model sup \
--dorado_modification 5mC_5hmC \
--ont_aligner dorado \
--bedgraph \
--haplotype_dmrer dss
```

### PacBio with Modification Calling
```bash
--input samplesheet.csv \
--outdir results \
--pacbio_modcall \
--pacbio_modcaller jasmine \
--pacbio_aligner pbmm2 \
--pileup_method pbcpgtools \
--pileup_count model
```

### Fiber-seq Analysis (ONT)
```bash
--input samplesheet.csv \
--outdir results \
--dorado_modification "5mCG_5hmCG 6mA" \
--fiberseq \
--m6a
```

### Population DMR Analysis
```bash
--input samplesheet.csv \
--outdir results \
--dmr_population_scale \
--dmr_a control_group \
--dmr_b treatment_group \
--population_dmrer dss
```

### Quick QC Run (Skip Heavy Analysis)
```bash
--input samplesheet.csv \
--outdir results \
--skip_snvs \
--no_trim
```

## Parameter Validation

The pipeline validates parameters at runtime. Common validation errors:

- **Missing required parameter**: Provide `--input` and `--outdir`
- **Invalid file path**: Ensure files exist and are accessible
- **Invalid enum value**: Use only specified options for choice parameters
- **DMR without groups**: Provide both `--dmr_a` and `--dmr_b` when using `--dmr_population_scale`

## Environment Variables

| Variable | Description |
|----------|-------------|
| `NXF_OPTS` | Nextflow JVM options (e.g., `-Xms1g -Xmx4g`) |
| `NXF_OFFLINE` | Run in offline mode |
| `HOOK_URL` | Default hook URL for notifications |

## Resource Configuration

Resource requirements are automatically scaled, but can be customized in a config file:

```groovy
process {
    withName: 'DORADO_BASECALLER' {
        cpus = 16
        memory = 32.GB
        time = 24.h
    }
}
```

## Tips

1. **Use absolute paths** for input files and reference genomes
2. **Preview commands** before running with the GUI
3. **Start with test profile** to verify setup
4. **Check MultiQC report** for quality metrics
5. **Use Docker/Singularity** for reproducibility
6. **Enable GPU** if available for faster basecalling
7. **Save samplesheets** for reproducibility

## Common Issues

### Issue: "Parameter validation failed"
**Solution**: Check parameter spelling and values match allowed options

### Issue: "File not found"
**Solution**: Use absolute paths, verify file exists

### Issue: "Out of memory"
**Solution**: Increase `NXF_OPTS` memory or use cluster config

### Issue: "Container not found"
**Solution**: Ensure Docker/Singularity is running and can pull images

## References

- Full documentation: https://nf-co.re/methylong
- Parameter schema: https://nf-co.re/methylong/parameters
- Usage guide: https://nf-co.re/methylong/usage
- GitHub: https://github.com/nf-core/methylong
