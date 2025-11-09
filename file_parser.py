#!/usr/bin/env python3
"""
File parser for extracting data from BED/bedgraph files
and storing in DuckDB
"""

import gzip
import uuid
import json
from pathlib import Path
from datetime import datetime

class FileParser:
    """Parse methylation pipeline output files"""
    
    @staticmethod
    def parse_bedgraph(filepath, run_id, sample_id, step_id, modification_type):
        """
        Parse bedgraph file from modkit pileup
        Format: chr start end score
        """
        results = []
        file_open = gzip.open if filepath.endswith('.gz') else open
        
        try:
            with file_open(filepath, 'rt') as f:
                for line in f:
                    if line.startswith('#') or line.startswith('track'):
                        continue
                    
                    parts = line.strip().split('\t')
                    if len(parts) < 4:
                        continue
                    
                    pileup_id = f"{run_id}_{sample_id}_{parts[0]}_{parts[1]}_{uuid.uuid4().hex[:8]}"
                    
                    results.append([
                        pileup_id,
                        run_id,
                        sample_id,
                        step_id,
                        modification_type,
                        'bedgraph',
                        parts[0],  # chromosome
                        int(parts[1]),  # start
                        int(parts[2]),  # end
                        float(parts[3]) if parts[3] != '.' else None,  # score
                        None,  # strand
                        None,  # coverage
                        None,  # modified_count
                        None,  # unmodified_count
                        None,  # percent_modified
                        json.dumps({'additional_cols': parts[4:]}) if len(parts) > 4 else None
                    ])
        except Exception as e:
            print(f"Error parsing bedgraph {filepath}: {e}")
        
        return results
    
    @staticmethod
    def parse_modkit_bed(filepath, run_id, sample_id, step_id, modification_type):
        """
        Parse BED file from modkit pileup
        Extended BED format with methylation data
        Format: chr start end mod_code score strand coverage %_modified N_modified N_canonical ...
        """
        results = []
        file_open = gzip.open if filepath.endswith('.gz') else open
        
        try:
            with file_open(filepath, 'rt') as f:
                for line in f:
                    if line.startswith('#') or line.startswith('track'):
                        continue
                    
                    parts = line.strip().split('\t')
                    if len(parts) < 6:
                        continue
                    
                    pileup_id = f"{run_id}_{sample_id}_{parts[0]}_{parts[1]}_{uuid.uuid4().hex[:8]}"
                    
                    # Extract methylation-specific columns
                    coverage = int(parts[9]) if len(parts) > 9 and parts[9].isdigit() else None
                    percent_mod = float(parts[10]) if len(parts) > 10 else None
                    n_modified = int(parts[11]) if len(parts) > 11 and parts[11].isdigit() else None
                    n_canonical = int(parts[12]) if len(parts) > 12 and parts[12].isdigit() else None
                    
                    results.append([
                        pileup_id,
                        run_id,
                        sample_id,
                        step_id,
                        modification_type,
                        'bed',
                        parts[0],  # chromosome
                        int(parts[1]),  # start
                        int(parts[2]),  # end
                        float(parts[4]) if parts[4] != '.' else None,  # score
                        parts[5] if len(parts) > 5 else None,  # strand
                        coverage,
                        n_modified,
                        n_canonical,
                        percent_mod,
                        json.dumps({'mod_code': parts[3], 'additional_cols': parts[13:]}) if len(parts) > 13 else json.dumps({'mod_code': parts[3]})
                    ])
        except Exception as e:
            print(f"Error parsing modkit bed {filepath}: {e}")
        
        return results
    
    @staticmethod
    def parse_dss_dmr(filepath, run_id, step_id, dmr_type, group_a, group_b):
        """
        Parse DSS DMR output
        Format typically: chr start end length nCG meanMethy1 meanMethy2 diff.Methy areaStat
        """
        results = []
        file_open = gzip.open if filepath.endswith('.gz') else open
        
        try:
            with file_open(filepath, 'rt') as f:
                header = f.readline().strip().split('\t')
                
                for line in f:
                    parts = line.strip().split('\t')
                    if len(parts) < 4:
                        continue
                    
                    dmr_id = f"{run_id}_dmr_{parts[0]}_{parts[1]}_{uuid.uuid4().hex[:8]}"
                    
                    # Parse based on DSS output format
                    chrom = parts[0]
                    start = int(parts[1])
                    end = int(parts[2])
                    length = end - start
                    
                    # Extract methylation values
                    num_cpgs = int(parts[4]) if len(parts) > 4 and parts[4].replace('.','').isdigit() else None
                    mean_meth_a = float(parts[5]) if len(parts) > 5 else None
                    mean_meth_b = float(parts[6]) if len(parts) > 6 else None
                    meth_diff = float(parts[7]) if len(parts) > 7 else None
                    pval = float(parts[8]) if len(parts) > 8 else None
                    qval = float(parts[9]) if len(parts) > 9 else None
                    
                    additional = {}
                    if len(parts) > 10:
                        for i, col in enumerate(header[10:], start=10):
                            if i < len(parts):
                                additional[col] = parts[i]
                    
                    results.append([
                        dmr_id,
                        run_id,
                        step_id,
                        dmr_type,
                        f"{group_a}_vs_{group_b}",
                        group_a,
                        group_b,
                        chrom,
                        start,
                        end,
                        length,
                        mean_meth_a,
                        mean_meth_b,
                        meth_diff,
                        pval,
                        qval,
                        num_cpgs,
                        json.dumps(additional) if additional else None
                    ])
        except Exception as e:
            print(f"Error parsing DSS DMR {filepath}: {e}")
        
        return results
    
    @staticmethod
    def parse_fiberseq_bed(filepath, run_id, sample_id, step_id):
        """
        Parse Fiber-seq BED output from fibertools
        Format varies by output type (m6a, nucleosomes, etc.)
        """
        results = []
        file_open = gzip.open if filepath.endswith('.gz') else open
        
        try:
            with file_open(filepath, 'rt') as f:
                for line in f:
                    if line.startswith('#') or line.startswith('track'):
                        continue
                    
                    parts = line.strip().split('\t')
                    if len(parts) < 6:
                        continue
                    
                    fiberseq_id = f"{run_id}_{sample_id}_fiber_{parts[0]}_{parts[1]}_{uuid.uuid4().hex[:8]}"
                    
                    # Determine feature type from name or score
                    feature_type = 'unknown'
                    if len(parts) > 3:
                        name = parts[3].lower()
                        if 'm6a' in name:
                            feature_type = 'm6a'
                        elif 'nuc' in name or 'nucleosome' in name:
                            feature_type = 'nucleosome'
                        elif 'linker' in name:
                            feature_type = 'linker'
                    
                    # Extract additional data
                    additional_data = {}
                    if len(parts) > 6:
                        additional_data['name'] = parts[3] if len(parts) > 3 else None
                        additional_data['thick_start'] = parts[6] if len(parts) > 6 else None
                        additional_data['thick_end'] = parts[7] if len(parts) > 7 else None
                        additional_data['rgb'] = parts[8] if len(parts) > 8 else None
                        if len(parts) > 9:
                            additional_data['extra'] = parts[9:]
                    
                    results.append([
                        fiberseq_id,
                        run_id,
                        sample_id,
                        step_id,
                        parts[0],  # chromosome
                        int(parts[1]),  # start
                        int(parts[2]),  # end
                        feature_type,
                        float(parts[4]) if len(parts) > 4 and parts[4] != '.' else None,  # score
                        parts[5] if len(parts) > 5 else None,  # strand
                        None,  # m6a_count - would need to count from data
                        None,  # nucleosome_occupancy - calculated separately
                        json.dumps(additional_data) if additional_data else None
                    ])
        except Exception as e:
            print(f"Error parsing fiberseq bed {filepath}: {e}")
        
        return results
    
    @staticmethod
    def scan_and_parse_outputs(output_dir, run_id, db):
        """
        Scan output directory and parse all relevant files
        """
        output_path = Path(output_dir)
        if not output_path.exists():
            return
        
        # Find and parse modkit pileup outputs
        pileup_files = list(output_path.glob('**/modkit_pileup/*.bed*')) + \
                      list(output_path.glob('**/modkit_pileup/*.bedgraph*'))
        
        for pileup_file in pileup_files:
            try:
                # Extract metadata from filename or path
                sample_id = pileup_file.stem.split('.')[0]
                step_id = f"{run_id}_pileup_{sample_id}"
                
                # Determine modification type from filename
                mod_type = '5mC'  # default
                if '5hmC' in str(pileup_file):
                    mod_type = '5hmC'
                elif '6mA' in str(pileup_file):
                    mod_type = '6mA'
                
                if pileup_file.suffix in ['.bedgraph', '.bg']:
                    results = FileParser.parse_bedgraph(
                        str(pileup_file), run_id, sample_id, step_id, mod_type
                    )
                else:
                    results = FileParser.parse_modkit_bed(
                        str(pileup_file), run_id, sample_id, step_id, mod_type
                    )
                
                if results:
                    db.insert_pileup_results_bulk(results)
                    print(f"Inserted {len(results)} pileup results from {pileup_file.name}")
            except Exception as e:
                print(f"Error processing {pileup_file}: {e}")
        
        # Find and parse DMR outputs
        dmr_files = list(output_path.glob('**/dmr/*.txt')) + \
                   list(output_path.glob('**/dmr/*.bed'))
        
        for dmr_file in dmr_files:
            try:
                step_id = f"{run_id}_dmr"
                dmr_type = 'haplotype' if 'haplotype' in str(dmr_file) else 'population'
                
                # Extract group names from filename if possible
                group_a, group_b = 'group_a', 'group_b'
                if '_vs_' in str(dmr_file):
                    parts = dmr_file.stem.split('_vs_')
                    if len(parts) == 2:
                        group_a = parts[0]
                        group_b = parts[1]
                
                results = FileParser.parse_dss_dmr(
                    str(dmr_file), run_id, step_id, dmr_type, group_a, group_b
                )
                
                if results:
                    db.insert_dmr_results_bulk(results)
                    print(f"Inserted {len(results)} DMR results from {dmr_file.name}")
            except Exception as e:
                print(f"Error processing {dmr_file}: {e}")
        
        # Find and parse Fiber-seq outputs
        fiberseq_files = list(output_path.glob('**/fiberseq/*.bed*'))
        
        for fiber_file in fiberseq_files:
            try:
                sample_id = fiber_file.stem.split('.')[0]
                step_id = f"{run_id}_fiberseq_{sample_id}"
                
                results = FileParser.parse_fiberseq_bed(
                    str(fiber_file), run_id, sample_id, step_id
                )
                
                if results:
                    db.insert_fiberseq_results_bulk(results)
                    print(f"Inserted {len(results)} Fiber-seq results from {fiber_file.name}")
            except Exception as e:
                print(f"Error processing {fiber_file}: {e}")
