# Example Configuration for methylong pipeline

## Example 1: Basic ONT Run
```yaml
input: /path/to/samplesheet.csv
outdir: /path/to/results
profile: docker
dorado_model: sup
dorado_modification: 5mC_5hmC
ont_aligner: dorado
```

## Example 2: PacBio with Modification Calling
```yaml
input: /path/to/samplesheet.csv
outdir: /path/to/results
profile: singularity
pacbio_modcall: true
pacbio_modcaller: jasmine
pacbio_aligner: pbmm2
pileup_method: pbcpgtools
```

## Example 3: Fiber-seq Analysis (ONT)
```yaml
input: /path/to/samplesheet.csv
outdir: /path/to/results
profile: docker
dorado_modification: 5mCG_5hmCG 6mA
fiberseq: true
m6a: true
```

## Example 4: DMR Population Scale Analysis
```yaml
input: /path/to/samplesheet.csv
outdir: /path/to/results
profile: docker
dmr_population_scale: true
dmr_a: control_group
dmr_b: treatment_group
population_dmrer: dss
```

## Example 5: Advanced ONT with All Options
```yaml
input: /path/to/samplesheet.csv
outdir: /path/to/results
profile: singularity
dorado_model: sup
dorado_modification: 5mC_5hmC
ont_aligner: dorado
no_trim: false
skip_snvs: false
haplotype_dmrer: dss
bedgraph: true
all_contexts: false
email: user@example.com
multiqc_title: "My Methylong Analysis"
```

## Example Samplesheet Format

### ONT with POD5 files
```csv
group,sample,path,ref,method
group1,sample1,/data/sample1.pod5,/ref/genome.fa,ont
group1,sample2,/data/sample2.pod5,/ref/genome.fa,ont
```

### ONT with BAM files
```csv
group,sample,path,ref,method
group1,sample1,/data/sample1.bam,/ref/genome.fa,ont
group2,sample2,/data/sample2.bam,/ref/genome.fa,ont
```

### PacBio
```csv
group,sample,path,ref,method
group1,sample1,/data/sample1.bam,/ref/genome.fa,pacbio
group1,sample2,/data/sample2.bam,/ref/genome.fa,pacbio
```

### Mixed Methods (Same Sample)
```csv
group,sample,path,ref,method
group1,sample1,/data/ont_sample1.bam,/ref/genome.fa,ont
group1,sample1,/data/pb_sample1.bam,/ref/genome.fa,pacbio
```

## Common Parameter Combinations

### High Accuracy ONT Basecalling
- dorado_model: sup
- dorado_modification: 5mC_5hmC
- ont_aligner: dorado

### Fast ONT Processing
- dorado_model: fast
- ont_aligner: minimap2
- no_trim: true

### Comprehensive PacBio Analysis
- pacbio_modcall: true
- pacbio_modcaller: ccsmeth
- pileup_method: modkit
- bedgraph: true

### DMR Analysis with Haplotypes
- skip_snvs: false
- haplotype_dmrer: dss
- bedgraph: true

### Quick QC Run
- skip_snvs: true
- bedgraph: false
- no_trim: true (for ONT)
