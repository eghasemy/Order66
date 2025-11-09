#!/usr/bin/env python3
"""
Nextflow Pipeline Monitor
Tracks pipeline execution, parses trace files, and enables control
"""

import os
import re
import psutil
import signal
import time
import json
from pathlib import Path
from datetime import datetime
from threading import Thread, Event

class NextflowMonitor:
    """Monitor and control Nextflow pipeline execution"""
    
    def __init__(self, run_id, work_dir, db):
        self.run_id = run_id
        self.work_dir = Path(work_dir)
        self.db = db
        self.process = None
        self.pid = None
        self.monitoring = Event()
        self.monitor_thread = None
        self.trace_file = None
        self.timeline_file = None
        self.log_file = None
    
    def set_process(self, process, pid):
        """Set the Nextflow process"""
        self.process = process
        self.pid = pid
        self.db.update_run_status(self.run_id, 'running', nextflow_pid=pid)
        self.db.log_event(self.run_id, 'start', {'pid': pid})
    
    def start_monitoring(self):
        """Start monitoring the pipeline"""
        self.monitoring.set()
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        # Also start trace file monitoring
        self.trace_monitor_thread = Thread(target=self._monitor_trace_file, daemon=True)
        self.trace_monitor_thread.start()
        
        # Find and track log file location
        self._find_log_file()
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring.clear()
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring.is_set():
            try:
                if self.pid:
                    # Check if process is still running
                    if not psutil.pid_exists(self.pid):
                        self.db.update_run_status(
                            self.run_id, 
                            'completed',
                            end_time=datetime.now()
                        )
                        self.db.log_event(self.run_id, 'complete')
                        self.monitoring.clear()
                        break
                    
                    # Get process info
                    try:
                        proc = psutil.Process(self.pid)
                        cpu_percent = proc.cpu_percent(interval=1)
                        memory_info = proc.memory_info()
                        memory_gb = memory_info.rss / (1024**3)
                        
                        # Update current resource usage
                        self.db.conn.execute("""
                            UPDATE pipeline_runs 
                            SET current_step = (
                                SELECT step_name FROM pipeline_steps 
                                WHERE run_id = ? AND status = 'running' 
                                ORDER BY start_time DESC LIMIT 1
                            )
                            WHERE run_id = ?
                        """, [self.run_id, self.run_id])
                        self.db.conn.commit()
                        
                    except psutil.NoSuchProcess:
                        pass
                
                # Calculate and update progress
                progress = self.db.get_pipeline_progress(self.run_id)
                if progress:
                    self.db.update_run_status(
                        self.run_id,
                        'running',
                        progress_percentage=progress['progress_percentage']
                    )
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                print(f"Monitor error: {e}")
                time.sleep(5)
    
    def _monitor_trace_file(self):
        """Monitor Nextflow trace file for step information"""
        # Wait for trace file to be created
        trace_file = self.work_dir / f"{self.run_id}" / "pipeline_info" / "execution_trace.txt"
        
        # Try multiple possible locations
        possible_traces = [
            trace_file,
            self.work_dir / "pipeline_info" / "execution_trace.txt",
            Path(f"./pipeline_info/execution_trace_{self.run_id}.txt")
        ]
        
        self.trace_file = None
        for possible_trace in possible_traces:
            if possible_trace.exists():
                self.trace_file = possible_trace
                break
            
            # Wait a bit for file creation
            for _ in range(30):  # Wait up to 30 seconds
                if possible_trace.exists():
                    self.trace_file = possible_trace
                    break
                time.sleep(1)
            
            if self.trace_file:
                break
        
        if not self.trace_file:
            print(f"Warning: Could not find trace file for {self.run_id}")
            return
        
        print(f"Monitoring trace file: {self.trace_file}")
        
        # Parse trace file incrementally
        last_position = 0
        header_parsed = False
        header_cols = []
        
        while self.monitoring.is_set():
            try:
                if not self.trace_file.exists():
                    time.sleep(2)
                    continue
                
                with open(self.trace_file, 'r') as f:
                    f.seek(last_position)
                    lines = f.readlines()
                    last_position = f.tell()
                    
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue
                        
                        # Parse header
                        if not header_parsed and line.startswith('task_id'):
                            header_cols = line.split('\t')
                            header_parsed = True
                            continue
                        
                        if not header_parsed:
                            continue
                        
                        # Parse step data
                        parts = line.split('\t')
                        if len(parts) < len(header_cols):
                            continue
                        
                        step_data = dict(zip(header_cols, parts))
                        self._process_step_data(step_data)
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"Trace monitor error: {e}")
                time.sleep(5)
    
    def _process_step_data(self, step_data):
        """Process step data from trace file"""
        try:
            task_id = step_data.get('task_id')
            process_name = step_data.get('name', step_data.get('process', 'unknown'))
            status = step_data.get('status', 'unknown').lower()
            
            step_id = f"{self.run_id}_{task_id}"
            
            # Determine step type from process name
            step_type = 'unknown'
            name_lower = process_name.lower()
            if 'dorado' in name_lower or 'basecall' in name_lower:
                step_type = 'basecalling'
            elif 'align' in name_lower or 'minimap' in name_lower or 'pbmm2' in name_lower:
                step_type = 'alignment'
            elif 'modkit' in name_lower or 'pileup' in name_lower:
                step_type = 'pileup'
            elif 'dmr' in name_lower or 'dss' in name_lower:
                step_type = 'dmr'
            elif 'fiber' in name_lower:
                step_type = 'fiberseq'
            elif 'fastqc' in name_lower or 'multiqc' in name_lower:
                step_type = 'qc'
            
            # Check if step already exists
            existing = self.db.conn.execute(
                "SELECT step_id FROM pipeline_steps WHERE step_id = ?",
                [step_id]
            ).fetchone()
            
            if not existing:
                # Insert new step
                self.db.insert_step({
                    'step_id': step_id,
                    'run_id': self.run_id,
                    'step_name': process_name,
                    'step_type': step_type,
                    'status': status,
                    'start_time': self._parse_time(step_data.get('submit')),
                })
            
            # Update step information
            update_data = {
                'status': status,
                'end_time': self._parse_time(step_data.get('complete')),
                'duration_seconds': self._parse_duration(step_data.get('duration')),
                'cpu_usage': self._parse_percent(step_data.get('%cpu')),
                'memory_usage_gb': self._parse_memory(step_data.get('peak_rss')),
                'exit_code': int(step_data.get('exit', -1)),
            }
            
            self.db.update_step(step_id, **update_data)
            
            # Log event
            if status == 'completed':
                self.db.log_event(self.run_id, 'step_complete', {'step_id': step_id, 'step_name': process_name}, step_id)
            elif status == 'failed':
                self.db.log_event(self.run_id, 'step_failed', {'step_id': step_id, 'step_name': process_name}, step_id)
            
        except Exception as e:
            print(f"Error processing step data: {e}")
    
    def _parse_time(self, time_str):
        """Parse Nextflow time format"""
        if not time_str or time_str == '-':
            return None
        try:
            return datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        except:
            return None
    
    def _parse_duration(self, duration_str):
        """Parse duration string to seconds"""
        if not duration_str or duration_str == '-':
            return None
        try:
            # Format: 1h 2m 3s or 1m 30s, etc.
            total_seconds = 0
            if 'h' in duration_str:
                hours = int(duration_str.split('h')[0])
                total_seconds += hours * 3600
                duration_str = duration_str.split('h')[1]
            if 'm' in duration_str:
                if 'ms' in duration_str:
                    # milliseconds
                    ms = float(duration_str.replace('ms', ''))
                    total_seconds += ms / 1000
                else:
                    minutes = int(duration_str.split('m')[0].strip())
                    total_seconds += minutes * 60
                    duration_str = duration_str.split('m')[1]
            if 's' in duration_str:
                seconds = float(duration_str.replace('s', '').strip())
                total_seconds += seconds
            return total_seconds
        except:
            return None
    
    def _parse_percent(self, percent_str):
        """Parse percentage string"""
        if not percent_str or percent_str == '-':
            return None
        try:
            return float(percent_str.replace('%', ''))
        except:
            return None
    
    def _parse_memory(self, memory_str):
        """Parse memory string to GB"""
        if not memory_str or memory_str == '-':
            return None
        try:
            memory_str = memory_str.strip().upper()
            if 'GB' in memory_str:
                return float(memory_str.replace('GB', ''))
            elif 'MB' in memory_str:
                return float(memory_str.replace('MB', '')) / 1024
            elif 'KB' in memory_str:
                return float(memory_str.replace('KB', '')) / (1024**2)
            else:
                # Assume bytes
                return float(memory_str) / (1024**3)
        except:
            return None
    
    def pause_pipeline(self):
        """Pause the pipeline execution"""
        if not self.pid:
            return False, "No PID found"
        
        try:
            os.kill(self.pid, signal.SIGSTOP)
            self.db.update_run_status(self.run_id, 'paused')
            self.db.log_event(self.run_id, 'pause', {'pid': self.pid})
            return True, "Pipeline paused"
        except Exception as e:
            return False, str(e)
    
    def resume_pipeline(self):
        """Resume paused pipeline"""
        if not self.pid:
            return False, "No PID found"
        
        try:
            os.kill(self.pid, signal.SIGCONT)
            self.db.update_run_status(self.run_id, 'running')
            self.db.log_event(self.run_id, 'resume', {'pid': self.pid})
            return True, "Pipeline resumed"
        except Exception as e:
            return False, str(e)
    
    def cancel_pipeline(self):
        """Cancel pipeline execution"""
        if not self.pid:
            return False, "No PID found"
        
        try:
            # Try graceful termination first
            os.kill(self.pid, signal.SIGTERM)
            time.sleep(5)
            
            # Force kill if still running
            if psutil.pid_exists(self.pid):
                os.kill(self.pid, signal.SIGKILL)
            
            self.db.update_run_status(
                self.run_id, 
                'cancelled',
                end_time=datetime.now()
            )
            self.db.log_event(self.run_id, 'cancel', {'pid': self.pid})
            self.monitoring.clear()
            
            return True, "Pipeline cancelled"
        except Exception as e:
            return False, str(e)
    
    def _find_log_file(self):
        """Find the Nextflow log file for this run"""
        possible_paths = [
            self.work_dir / '.nextflow.log',
            self.work_dir / 'pipeline_info' / 'nextflow.log',
            Path('.') / '.nextflow.log',
            Path('.') / f'.nextflow.log.{self.run_id}',
        ]
        
        for path in possible_paths:
            if path.exists():
                self.log_file = str(path)
                break
    
    def get_log_file(self):
        """Get the log file path"""
        if not self.log_file:
            self._find_log_file()
        return self.log_file
    
    def get_status(self):
        """Get current pipeline status"""
        return {
            'run_id': self.run_id,
            'pid': self.pid,
            'is_running': psutil.pid_exists(self.pid) if self.pid else False,
            'monitoring': self.monitoring.is_set(),
            'log_file': self.get_log_file()
        }
