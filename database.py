#!/usr/bin/env python3
"""
DuckDB Database Manager for methylong-gui
Stores all pipeline metadata, step information, and result files
"""

import duckdb
import os
import json
from datetime import datetime
from pathlib import Path

class MethylongDB:
    def __init__(self, db_path='methylong_data.duckdb'):
        """Initialize database connection and create schema"""
        self.db_path = db_path
        # Use read_only=False and allow multiple connections
        self.conn = duckdb.connect(db_path, read_only=False, config={'lock_configuration': 'false'})
        self.create_schema()
    
    def create_schema(self):
        """Create comprehensive database schema"""
        
        # Pipeline Runs table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                run_id VARCHAR PRIMARY KEY,
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                status VARCHAR,  -- queued, running, paused, completed, failed, cancelled
                input_samplesheet VARCHAR,
                output_directory VARCHAR,
                execution_profile VARCHAR,
                nextflow_command TEXT,
                nextflow_pid INTEGER,
                current_step VARCHAR,
                progress_percentage FLOAT,
                error_message TEXT,
                parameters JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Pipeline Steps table - tracks each process/step
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_steps (
                step_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                step_name VARCHAR,
                step_type VARCHAR,  -- basecalling, alignment, pileup, dmr, fiberseq, qc
                step_order INTEGER,
                parent_step_id VARCHAR,  -- for linking to preceding step
                status VARCHAR,  -- pending, running, completed, failed, cached
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                duration_seconds FLOAT,
                cpu_usage FLOAT,
                memory_usage_gb FLOAT,
                input_files TEXT[],
                output_files TEXT[],
                command TEXT,
                exit_code INTEGER,
                stdout_log TEXT,
                stderr_log TEXT,
                metrics JSON,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (parent_step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # Samples table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS samples (
                sample_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                group_name VARCHAR,
                sample_name VARCHAR,
                input_file VARCHAR,
                reference_genome VARCHAR,
                sequencing_method VARCHAR,  -- ont, pacbio
                file_size_gb FLOAT,
                read_count INTEGER,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id)
            )
        """)
        
        # Modkit Pileup Results - stores bedgraph/bed content
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS modkit_pileup_results (
                pileup_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                sample_id VARCHAR,
                step_id VARCHAR,
                modification_type VARCHAR,  -- 5mC, 5hmC, 6mA, etc.
                output_format VARCHAR,  -- bedgraph, bed
                chromosome VARCHAR,
                start_position INTEGER,
                end_position INTEGER,
                score FLOAT,
                strand VARCHAR,
                coverage INTEGER,
                modified_count INTEGER,
                unmodified_count INTEGER,
                percent_modified FLOAT,
                additional_columns JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (sample_id) REFERENCES samples(sample_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # DMR Results
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS dmr_results (
                dmr_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                step_id VARCHAR,
                dmr_type VARCHAR,  -- haplotype, population
                comparison_name VARCHAR,
                group_a VARCHAR,
                group_b VARCHAR,
                chromosome VARCHAR,
                start_position INTEGER,
                end_position INTEGER,
                length INTEGER,
                mean_methylation_a FLOAT,
                mean_methylation_b FLOAT,
                methylation_difference FLOAT,
                pvalue FLOAT,
                qvalue FLOAT,
                num_cpgs INTEGER,
                additional_metrics JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # Fiber-seq Results
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS fiberseq_results (
                fiberseq_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                sample_id VARCHAR,
                step_id VARCHAR,
                chromosome VARCHAR,
                start_position INTEGER,
                end_position INTEGER,
                feature_type VARCHAR,  -- nucleosome, linker, m6a
                score FLOAT,
                strand VARCHAR,
                m6a_count INTEGER,
                nucleosome_occupancy FLOAT,
                additional_data JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (sample_id) REFERENCES samples(sample_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # QC Metrics
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS qc_metrics (
                qc_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                sample_id VARCHAR,
                step_id VARCHAR,
                metric_type VARCHAR,  -- fastqc, alignment, methylation
                total_reads INTEGER,
                mapped_reads INTEGER,
                mapping_rate FLOAT,
                mean_quality FLOAT,
                mean_coverage FLOAT,
                median_read_length INTEGER,
                n50 INTEGER,
                gc_content FLOAT,
                duplication_rate FLOAT,
                metrics_json JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (sample_id) REFERENCES samples(sample_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # Step Dependencies - explicit tracking of step relationships
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS step_dependencies (
                dependency_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                step_id VARCHAR,
                depends_on_step_id VARCHAR,
                dependency_type VARCHAR,  -- direct, indirect
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id),
                FOREIGN KEY (depends_on_step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # Events log for tracking all pipeline events
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_events (
                event_id VARCHAR PRIMARY KEY,
                run_id VARCHAR,
                step_id VARCHAR,
                event_type VARCHAR,  -- start, complete, fail, pause, resume, cancel
                event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                event_data JSON,
                FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id),
                FOREIGN KEY (step_id) REFERENCES pipeline_steps(step_id)
            )
        """)
        
        # Create indexes for performance
        self.create_indexes()
        
        self.conn.commit()
    
    def create_indexes(self):
        """Create indexes for faster queries"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_run_status ON pipeline_runs(status)",
            "CREATE INDEX IF NOT EXISTS idx_run_start_time ON pipeline_runs(start_time)",
            "CREATE INDEX IF NOT EXISTS idx_step_run_id ON pipeline_steps(run_id)",
            "CREATE INDEX IF NOT EXISTS idx_step_status ON pipeline_steps(status)",
            "CREATE INDEX IF NOT EXISTS idx_step_parent ON pipeline_steps(parent_step_id)",
            "CREATE INDEX IF NOT EXISTS idx_pileup_run_sample ON modkit_pileup_results(run_id, sample_id)",
            "CREATE INDEX IF NOT EXISTS idx_pileup_position ON modkit_pileup_results(chromosome, start_position, end_position)",
            "CREATE INDEX IF NOT EXISTS idx_dmr_run ON dmr_results(run_id)",
            "CREATE INDEX IF NOT EXISTS idx_dmr_position ON dmr_results(chromosome, start_position, end_position)",
            "CREATE INDEX IF NOT EXISTS idx_fiberseq_run_sample ON fiberseq_results(run_id, sample_id)",
            "CREATE INDEX IF NOT EXISTS idx_fiberseq_position ON fiberseq_results(chromosome, start_position, end_position)",
            "CREATE INDEX IF NOT EXISTS idx_events_run ON pipeline_events(run_id)",
            "CREATE INDEX IF NOT EXISTS idx_events_time ON pipeline_events(event_time)"
        ]
        
        for idx_sql in indexes:
            try:
                self.conn.execute(idx_sql)
            except:
                pass  # Index might already exist
    
    def insert_run(self, run_data):
        """Insert new pipeline run"""
        self.conn.execute("""
            INSERT INTO pipeline_runs (
                run_id, start_time, status, input_samplesheet, 
                output_directory, execution_profile, nextflow_command, parameters
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            run_data['run_id'],
            run_data['start_time'],
            run_data['status'],
            run_data['input_samplesheet'],
            run_data['output_directory'],
            run_data['execution_profile'],
            run_data['nextflow_command'],
            json.dumps(run_data.get('parameters', {}))
        ])
        self.conn.commit()
    
    def update_run_status(self, run_id, status, **kwargs):
        """Update run status and optional fields"""
        fields = ['status = ?']
        values = [status]
        
        for key, value in kwargs.items():
            fields.append(f'{key} = ?')
            values.append(value)
        
        values.append(run_id)
        
        sql = f"UPDATE pipeline_runs SET {', '.join(fields)} WHERE run_id = ?"
        self.conn.execute(sql, values)
        self.conn.commit()
    
    def insert_step(self, step_data):
        """Insert pipeline step"""
        self.conn.execute("""
            INSERT INTO pipeline_steps (
                step_id, run_id, step_name, step_type, step_order,
                parent_step_id, status, start_time
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            step_data['step_id'],
            step_data['run_id'],
            step_data['step_name'],
            step_data['step_type'],
            step_data.get('step_order', 0),
            step_data.get('parent_step_id'),
            step_data.get('status', 'pending'),
            step_data.get('start_time')
        ])
        self.conn.commit()
    
    def update_step(self, step_id, **kwargs):
        """Update step information"""
        if not kwargs:
            return
        
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f'{key} = ?')
            values.append(value)
        
        values.append(step_id)
        
        sql = f"UPDATE pipeline_steps SET {', '.join(fields)} WHERE step_id = ?"
        self.conn.execute(sql, values)
        self.conn.commit()
    
    def insert_sample(self, sample_data):
        """Insert sample information"""
        self.conn.execute("""
            INSERT INTO samples (
                sample_id, run_id, group_name, sample_name,
                input_file, reference_genome, sequencing_method
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            sample_data['sample_id'],
            sample_data['run_id'],
            sample_data['group_name'],
            sample_data['sample_name'],
            sample_data['input_file'],
            sample_data['reference_genome'],
            sample_data['sequencing_method']
        ])
        self.conn.commit()
    
    def insert_pileup_results_bulk(self, results):
        """Bulk insert pileup results from BED/bedgraph files"""
        if not results:
            return
        
        self.conn.executemany("""
            INSERT INTO modkit_pileup_results (
                pileup_id, run_id, sample_id, step_id, modification_type,
                output_format, chromosome, start_position, end_position,
                score, strand, coverage, modified_count, unmodified_count,
                percent_modified, additional_columns
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, results)
        self.conn.commit()
    
    def insert_dmr_results_bulk(self, results):
        """Bulk insert DMR results"""
        if not results:
            return
        
        self.conn.executemany("""
            INSERT INTO dmr_results (
                dmr_id, run_id, step_id, dmr_type, comparison_name,
                group_a, group_b, chromosome, start_position, end_position,
                length, mean_methylation_a, mean_methylation_b,
                methylation_difference, pvalue, qvalue, num_cpgs, additional_metrics
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, results)
        self.conn.commit()
    
    def insert_fiberseq_results_bulk(self, results):
        """Bulk insert Fiber-seq results"""
        if not results:
            return
        
        self.conn.executemany("""
            INSERT INTO fiberseq_results (
                fiberseq_id, run_id, sample_id, step_id, chromosome,
                start_position, end_position, feature_type, score, strand,
                m6a_count, nucleosome_occupancy, additional_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, results)
        self.conn.commit()
    
    def log_event(self, run_id, event_type, event_data=None, step_id=None):
        """Log pipeline event"""
        event_id = f"{run_id}_{event_type}_{datetime.now().timestamp()}"
        self.conn.execute("""
            INSERT INTO pipeline_events (event_id, run_id, step_id, event_type, event_data)
            VALUES (?, ?, ?, ?, ?)
        """, [event_id, run_id, step_id, event_type, json.dumps(event_data) if event_data else None])
        self.conn.commit()
    
    def get_run_status(self, run_id):
        """Get comprehensive run status"""
        result = self.conn.execute("""
            SELECT * FROM pipeline_runs WHERE run_id = ?
        """, [run_id]).fetchone()
        
        if result:
            columns = [desc[0] for desc in self.conn.description]
            return dict(zip(columns, result))
        return None
    
    def get_run_steps(self, run_id):
        """Get all steps for a run with dependency information"""
        return self.conn.execute("""
            SELECT 
                s.*,
                d.depends_on_step_id,
                parent.step_name as parent_step_name
            FROM pipeline_steps s
            LEFT JOIN step_dependencies d ON s.step_id = d.step_id
            LEFT JOIN pipeline_steps parent ON s.parent_step_id = parent.step_id
            WHERE s.run_id = ?
            ORDER BY s.step_order, s.start_time
        """, [run_id]).fetchall()
    
    def get_current_step(self, run_id):
        """Get currently running step"""
        result = self.conn.execute("""
            SELECT * FROM pipeline_steps 
            WHERE run_id = ? AND status = 'running'
            ORDER BY start_time DESC
            LIMIT 1
        """, [run_id]).fetchone()
        
        if result:
            columns = [desc[0] for desc in self.conn.description]
            return dict(zip(columns, result))
        return None
    
    def get_pileup_data(self, run_id=None, sample_id=None, chromosome=None, start_pos=None, end_pos=None):
        """Query pileup results with filters"""
        query = "SELECT * FROM modkit_pileup_results WHERE 1=1"
        params = []
        
        if run_id:
            query += " AND run_id = ?"
            params.append(run_id)
        if sample_id:
            query += " AND sample_id = ?"
            params.append(sample_id)
        if chromosome:
            query += " AND chromosome = ?"
            params.append(chromosome)
        if start_pos and end_pos:
            query += " AND start_position >= ? AND end_position <= ?"
            params.extend([start_pos, end_pos])
        
        return self.conn.execute(query, params).fetchall()
    
    def get_dmr_data(self, run_id=None, dmr_type=None):
        """Query DMR results"""
        query = "SELECT * FROM dmr_results WHERE 1=1"
        params = []
        
        if run_id:
            query += " AND run_id = ?"
            params.append(run_id)
        if dmr_type:
            query += " AND dmr_type = ?"
            params.append(dmr_type)
        
        query += " ORDER BY chromosome, start_position"
        
        return self.conn.execute(query, params).fetchall()
    
    def get_fiberseq_data(self, run_id=None, sample_id=None):
        """Query Fiber-seq results"""
        query = "SELECT * FROM fiberseq_results WHERE 1=1"
        params = []
        
        if run_id:
            query += " AND run_id = ?"
            params.append(run_id)
        if sample_id:
            query += " AND sample_id = ?"
            params.append(sample_id)
        
        query += " ORDER BY chromosome, start_position"
        
        return self.conn.execute(query, params).fetchall()
    
    def get_pipeline_progress(self, run_id):
        """Calculate pipeline progress"""
        result = self.conn.execute("""
            SELECT 
                COUNT(*) as total_steps,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_steps,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_steps,
                SUM(CASE WHEN status = 'running' THEN 1 ELSE 0 END) as running_steps
            FROM pipeline_steps
            WHERE run_id = ?
        """, [run_id]).fetchone()
        
        if result and result[0] > 0:
            return {
                'total_steps': result[0],
                'completed_steps': result[1],
                'failed_steps': result[2],
                'running_steps': result[3],
                'progress_percentage': (result[1] / result[0]) * 100
            }
        return {'total_steps': 0, 'progress_percentage': 0}
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
