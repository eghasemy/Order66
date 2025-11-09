#!/usr/bin/env python3
"""
Web GUI for nf-core/methylong pipeline with DuckDB integration
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import subprocess
import json
import csv
from datetime import datetime
from pathlib import Path
import threading
import uuid
import time

# Import our new modules
from database import MethylongDB
from file_parser import FileParser
from nextflow_monitor import NextflowMonitor
from resource_profiles import ResourceProfileManager

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'results'
app.config['DB_PATH'] = 'methylong_data.duckdb'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Global dict to track pipeline monitors
pipeline_monitors = {}

# Resource profile manager
profile_manager = ResourceProfileManager()

def get_db():
    """Get or create database connection (thread-safe)"""
    # Create a new connection for each request/thread to avoid locking issues
    return MethylongDB(app.config['DB_PATH'])

def find_raw_files(folder_path, file_extensions):
    """Find all files with specified extensions in a folder"""
    files = []
    folder = Path(folder_path)
    if not folder.exists():
        return []
    
    for ext in file_extensions:
        files.extend(folder.glob(f"**/*.{ext}"))
        files.extend(folder.glob(f"**/*.{ext}.gz"))
    
    return [str(f) for f in files]

def generate_samplesheet(folder_path, reference_path, method, output_path):
    """Generate samplesheet from folder of raw files"""
    
    # Determine file extensions based on method
    if method == 'ont':
        extensions = ['bam', 'pod5']
    else:  # pacbio
        extensions = ['bam']
    
    files = find_raw_files(folder_path, extensions)
    
    if not files:
        raise ValueError(f"No files with extensions {extensions} found in {folder_path}")
    
    # Create samplesheet
    with open(output_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['group', 'sample', 'path', 'ref', 'method'])
        
        for i, file_path in enumerate(files, 1):
            filename = Path(file_path).stem
            if filename.endswith('.bam'):
                filename = filename[:-4]
            elif filename.endswith('.pod5'):
                filename = filename[:-5]
            
            # Use filename as both group and sample (can be customized)
            group = filename
            sample = filename
            
            writer.writerow([group, sample, file_path, reference_path, method])
    
    return output_path

def run_pipeline_async(run_id, params):
    """Run the pipeline in a separate thread with monitoring"""
    try:
        # Build Nextflow command
        cmd = ['nextflow', 'run', 'nf-core/methylong']
        
        # Add required parameters
        cmd.extend(['--input', params['input']])
        cmd.extend(['--outdir', params['outdir']])
        cmd.extend(['-profile', params['profile']])
        
        # Add resource profile config if specified
        resource_profile = params.get('resource_profile')
        if resource_profile:
            config_path = profile_manager.get_config_path(resource_profile)
            if os.path.exists(config_path):
                cmd.extend(['-c', config_path])
        
        # Add optional parameters
        for key, value in params.items():
            if key in ['input', 'outdir', 'profile', 'run_id', 'resource_profile']:
                continue
            
            if value is None or value == '':
                continue
                
            if isinstance(value, bool):
                if value:
                    cmd.append(f'--{key}')
            else:
                cmd.extend([f'--{key}', str(value)])
        
        # Add revision for dev branch
        cmd.extend(['-r', 'dev'])
        
        # Add trace and timeline
        cmd.extend(['-with-trace', '-with-timeline', '-with-report'])
        
        # Build command string
        cmd_string = ' '.join(cmd)
        
        # Update run in database
        get_db().update_run_status(run_id, 'running', nextflow_command=cmd_string)
        
        # Parse samplesheet and insert samples
        if os.path.exists(params['input']):
            try:
                with open(params['input'], 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        sample_id = f"{run_id}_{row['sample']}"
                        get_db().insert_sample({
                            'sample_id': sample_id,
                            'run_id': run_id,
                            'group_name': row['group'],
                            'sample_name': row['sample'],
                            'input_file': row['path'],
                            'reference_genome': row['ref'],
                            'sequencing_method': row['method']
                        })
            except Exception as e:
                print(f"Error parsing samplesheet: {e}")
        
        # Run the pipeline
        process = subprocess.Popen(
            cmd,
            cwd=params.get('work_dir', '.'),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Create and start monitor
        monitor = NextflowMonitor(run_id, params['outdir'], get_db())
        monitor.set_process(process, process.pid)
        monitor.start_monitoring()
        pipeline_monitors[run_id] = monitor
        
        # Wait for completion
        stdout, stderr = process.communicate()
        
        # Parse output files
        try:
            FileParser.scan_and_parse_outputs(params['outdir'], run_id, get_db())
        except Exception as e:
            print(f"Error parsing output files: {e}")
        
        # Update final status
        if process.returncode == 0:
            get_db().update_run_status(
                run_id, 
                'completed',
                end_time=datetime.now()
            )
            get_db().log_event(run_id, 'complete', {'returncode': process.returncode})
        else:
            get_db().update_run_status(
                run_id,
                'failed',
                end_time=datetime.now(),
                error_message=stderr[-1000:] if stderr else None  # Last 1000 chars
            )
            get_db().log_event(run_id, 'fail', {'returncode': process.returncode, 'error': stderr[-500:]})
        
        # Stop monitoring
        if run_id in pipeline_monitors:
            pipeline_monitors[run_id].stop_monitoring()
        
    except Exception as e:
        get_db().update_run_status(
            run_id,
            'error',
            end_time=datetime.now(),
            error_message=str(e)
        )
        get_db().log_event(run_id, 'error', {'error': str(e)})
        
        if run_id in pipeline_monitors:
            pipeline_monitors[run_id].stop_monitoring()

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/api/list_directory', methods=['POST'])
def list_directory():
    """List contents of a directory"""
    data = request.json
    path = data.get('path', os.path.expanduser('~'))
    
    # Expand ~ to home directory
    path = os.path.expanduser(path)
    
    # Security: prevent directory traversal outside user's home
    # Comment this out if you need system-wide access
    # home = os.path.expanduser('~')
    # if not os.path.abspath(path).startswith(home):
    #     return jsonify({'error': 'Access denied'}), 403
    
    if not os.path.exists(path):
        return jsonify({'error': 'Path does not exist'}), 404
    
    if not os.path.isdir(path):
        return jsonify({'error': 'Path is not a directory'}), 400
    
    try:
        items = []
        
        # Get all items in directory
        for item in sorted(os.listdir(path)):
            item_path = os.path.join(path, item)
            
            try:
                is_dir = os.path.isdir(item_path)
                stat = os.stat(item_path)
                
                # Skip hidden files/folders if desired (optional)
                # if item.startswith('.'):
                #     continue
                
                items.append({
                    'name': item,
                    'path': item_path,
                    'is_dir': is_dir,
                    'size': stat.st_size if not is_dir else None,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            except (PermissionError, OSError):
                # Skip items we can't access
                continue
        
        # Get parent directory
        parent = os.path.dirname(path) if path != '/' else None
        
        return jsonify({
            'current_path': path,
            'parent_path': parent,
            'items': items
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scan_folder', methods=['POST'])
def scan_folder():
    """Scan folder for raw files"""
    data = request.json
    folder_path = data.get('folder_path')
    method = data.get('method', 'ont')
    
    if not folder_path or not os.path.exists(folder_path):
        return jsonify({'error': 'Invalid folder path'}), 400
    
    if method == 'ont':
        extensions = ['bam', 'pod5']
    else:
        extensions = ['bam']
    
    files = find_raw_files(folder_path, extensions)
    
    return jsonify({
        'files': files,
        'count': len(files)
    })

@app.route('/api/generate_samplesheet', methods=['POST'])
def api_generate_samplesheet():
    """Generate samplesheet from folder"""
    data = request.json
    folder_path = data.get('folder_path')
    reference_path = data.get('reference_path')
    method = data.get('method')
    
    print(f"[DEBUG] Generate samplesheet request: folder={folder_path}, ref={reference_path}, method={method}")
    
    if not all([folder_path, reference_path, method]):
        print(f"[DEBUG] Missing parameters")
        return jsonify({'error': 'Missing required parameters'}), 400
    
    if not os.path.exists(folder_path):
        print(f"[DEBUG] Folder does not exist: {folder_path}")
        return jsonify({'error': 'Folder path does not exist'}), 400
    
    if not os.path.exists(reference_path):
        print(f"[DEBUG] Reference does not exist: {reference_path}")
        return jsonify({'error': 'Reference path does not exist'}), 400
    
    # Generate unique filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f'samplesheet_{timestamp}.csv'
    output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
    
    try:
        print(f"[DEBUG] Generating samplesheet at: {output_path}")
        generate_samplesheet(folder_path, reference_path, method, output_path)
        print(f"[DEBUG] Samplesheet generated successfully")
        return jsonify({
            'success': True,
            'samplesheet_path': output_path,
            'filename': output_filename
        })
    except Exception as e:
        print(f"[DEBUG] Error generating samplesheet: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/run_pipeline', methods=['POST'])
def api_run_pipeline():
    """Start pipeline execution"""
    data = request.json
    
    # Generate unique run ID
    run_id = str(uuid.uuid4())
    
    # Create output directory for this run
    run_output_dir = os.path.join(app.config['OUTPUT_FOLDER'], run_id)
    os.makedirs(run_output_dir, exist_ok=True)
    
    # Update output directory in params
    data['outdir'] = run_output_dir
    
    # Insert run into database
    get_db().insert_run({
        'run_id': run_id,
        'start_time': datetime.now(),
        'status': 'queued',
        'input_samplesheet': data.get('input'),
        'output_directory': run_output_dir,
        'execution_profile': data.get('profile', 'docker'),
        'nextflow_command': '',  # Will be updated when running
        'parameters': data
    })
    
    # Log event
    get_db().log_event(run_id, 'queued')
    
    # Start pipeline in background thread
    thread = threading.Thread(target=run_pipeline_async, args=(run_id, data))
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'success': True,
        'run_id': run_id,
        'status': 'queued'
    })

@app.route('/api/run_status/<run_id>', methods=['GET'])
def api_run_status(run_id):
    """Get pipeline run status with detailed information"""
    run_data = get_db().get_run_status(run_id)
    
    if not run_data:
        return jsonify({'error': 'Run ID not found'}), 404
    
    # Get current step information
    current_step = get_db().get_current_step(run_id)
    
    # Get progress
    progress = get_db().get_pipeline_progress(run_id)
    
    # Get recent events
    recent_events = get_db().conn.execute("""
        SELECT event_type, event_time, event_data 
        FROM pipeline_events 
        WHERE run_id = ? 
        ORDER BY event_time DESC 
        LIMIT 10
    """, [run_id]).fetchall()
    
    # Convert to dict
    run_data['current_step_info'] = current_step
    run_data['progress'] = progress
    run_data['recent_events'] = [
        {'type': e[0], 'time': str(e[1]), 'data': json.loads(e[2]) if e[2] else None}
        for e in recent_events
    ]
    
    # Convert parameters from JSON string to dict
    if 'parameters' in run_data and run_data['parameters']:
        try:
            run_data['parameters'] = json.loads(run_data['parameters'])
        except:
            pass
    
    return jsonify(run_data)

@app.route('/api/run_steps/<run_id>', methods=['GET'])
def api_run_steps(run_id):
    """Get all steps for a run"""
    steps = get_db().get_run_steps(run_id)
    
    # Convert to list of dicts
    step_list = []
    if steps:
        columns = [desc[0] for desc in get_db().conn.description]
        for step in steps:
            step_dict = dict(zip(columns, step))
            # Convert timestamps to strings
            for key in ['start_time', 'end_time']:
                if key in step_dict and step_dict[key]:
                    step_dict[key] = str(step_dict[key])
            step_list.append(step_dict)
    
    return jsonify({'steps': step_list})

@app.route('/api/pause_pipeline/<run_id>', methods=['POST'])
def api_pause_pipeline(run_id):
    """Pause pipeline execution"""
    if run_id not in pipeline_monitors:
        return jsonify({'error': 'Pipeline monitor not found'}), 404
    
    success, message = pipeline_monitors[run_id].pause_pipeline()
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 500

@app.route('/api/resume_pipeline/<run_id>', methods=['POST'])
def api_resume_pipeline(run_id):
    """Resume paused pipeline"""
    if run_id not in pipeline_monitors:
        return jsonify({'error': 'Pipeline monitor not found'}), 404
    
    success, message = pipeline_monitors[run_id].resume_pipeline()
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 500

@app.route('/api/cancel_pipeline/<run_id>', methods=['POST'])
def api_cancel_pipeline(run_id):
    """Cancel pipeline execution"""
    if run_id not in pipeline_monitors:
        return jsonify({'error': 'Pipeline monitor not found'}), 404
    
    success, message = pipeline_monitors[run_id].cancel_pipeline()
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 500

@app.route('/api/list_runs', methods=['GET'])
def api_list_runs():
    """List all pipeline runs"""
    runs = get_db().conn.execute("""
        SELECT run_id, status, start_time, end_time, progress_percentage, current_step
        FROM pipeline_runs
        ORDER BY start_time DESC
    """).fetchall()
    
    run_list = []
    if runs:
        columns = ['run_id', 'status', 'start_time', 'end_time', 'progress_percentage', 'current_step']
        for run in runs:
            run_dict = dict(zip(columns, run))
            # Convert timestamps to strings
            for key in ['start_time', 'end_time']:
                if key in run_dict and run_dict[key]:
                    run_dict[key] = str(run_dict[key])
            run_list.append(run_dict)
    
    return jsonify({'runs': run_list})

@app.route('/api/pileup_data/<run_id>', methods=['GET'])
def api_pileup_data(run_id):
    """Get pileup data for a run"""
    sample_id = request.args.get('sample_id')
    chromosome = request.args.get('chromosome')
    start = request.args.get('start', type=int)
    end = request.args.get('end', type=int)
    
    data = get_db().get_pileup_data(run_id, sample_id, chromosome, start, end)
    
    # Convert to list of dicts
    result = []
    if data:
        columns = [desc[0] for desc in get_db().conn.description]
        for row in data:
            result.append(dict(zip(columns, row)))
    
    return jsonify({'data': result, 'count': len(result)})

@app.route('/api/dmr_data/<run_id>', methods=['GET'])
def api_dmr_data(run_id):
    """Get DMR data for a run"""
    dmr_type = request.args.get('dmr_type')
    
    data = get_db().get_dmr_data(run_id, dmr_type)
    
    # Convert to list of dicts
    result = []
    if data:
        columns = [desc[0] for desc in get_db().conn.description]
        for row in data:
            result.append(dict(zip(columns, row)))
    
    return jsonify({'data': result, 'count': len(result)})

@app.route('/api/fiberseq_data/<run_id>', methods=['GET'])
def api_fiberseq_data(run_id):
    """Get Fiber-seq data for a run"""
    sample_id = request.args.get('sample_id')
    
    data = get_db().get_fiberseq_data(run_id, sample_id)
    
    # Convert to list of dicts
    result = []
    if data:
        columns = [desc[0] for desc in get_db().conn.description]
        for row in data:
            result.append(dict(zip(columns, row)))
    
    return jsonify({'data': result, 'count': len(result)})

@app.route('/download_samplesheet/<filename>')
def download_samplesheet(filename):
    """Download generated samplesheet"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/api/database_stats', methods=['GET'])
def api_database_stats():
    """Get database statistics"""
    stats = {}
    
    tables = ['pipeline_runs', 'pipeline_steps', 'samples', 'modkit_pileup_results', 
              'dmr_results', 'fiberseq_results', 'pipeline_events']
    
    for table in tables:
        try:
            count = get_db().conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            stats[table] = count
        except:
            stats[table] = 0
    
    return jsonify(stats)

# Resource Profile API Endpoints
@app.route('/api/resource_profiles', methods=['GET'])
def api_list_profiles():
    """List all resource profiles"""
    profiles = profile_manager.list_profiles()
    return jsonify(profiles)

@app.route('/api/resource_profiles/<profile_id>', methods=['GET'])
def api_get_profile(profile_id):
    """Get a specific profile"""
    profile = profile_manager.get_profile(profile_id)
    if profile:
        return jsonify(profile)
    return jsonify({'error': 'Profile not found'}), 404

@app.route('/api/resource_profiles', methods=['POST'])
def api_create_profile():
    """Create a new profile"""
    data = request.json
    profile_id = data.get('profile_id')
    profile_data = data.get('profile_data')
    
    if not profile_id or not profile_data:
        return jsonify({'error': 'Missing profile_id or profile_data'}), 400
    
    try:
        profile_manager.create_profile(profile_id, profile_data)
        return jsonify({'success': True, 'profile_id': profile_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/resource_profiles/<profile_id>', methods=['PUT'])
def api_update_profile(profile_id):
    """Update an existing profile"""
    profile_data = request.json
    
    try:
        profile_manager.update_profile(profile_id, profile_data)
        return jsonify({'success': True, 'profile_id': profile_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/resource_profiles/<profile_id>', methods=['DELETE'])
def api_delete_profile(profile_id):
    """Delete a profile"""
    try:
        profile_manager.delete_profile(profile_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/resource_profiles/<source_id>/duplicate', methods=['POST'])
def api_duplicate_profile(source_id):
    """Duplicate a profile"""
    data = request.json
    new_id = data.get('new_id')
    new_name = data.get('new_name')
    
    if not new_id:
        return jsonify({'error': 'Missing new_id'}), 400
    
    try:
        profile_manager.duplicate_profile(source_id, new_id, new_name)
        return jsonify({'success': True, 'profile_id': new_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run_log/<run_id>', methods=['GET'])
def api_run_log(run_id):
    """Get Nextflow log for a run"""
    # Get run info from database
    run_data = get_db().get_run_status(run_id)
    
    if not run_data:
        return jsonify({'error': 'Run ID not found'}), 404
    
    # Get output directory
    output_dir = run_data.get('output_directory')
    if not output_dir or not os.path.exists(output_dir):
        return jsonify({'error': 'Output directory not found'}), 404
    
    # Look for Nextflow log file in common locations
    log_paths = [
        os.path.join(output_dir, '.nextflow.log'),
        os.path.join(output_dir, 'pipeline_info', 'nextflow.log'),
        os.path.join('.', '.nextflow.log'),  # Current directory
        os.path.join('.', f'.nextflow.log.{run_id}'),
    ]
    
    log_file = None
    for path in log_paths:
        if os.path.exists(path):
            log_file = path
            break
    
    if not log_file:
        return jsonify({
            'error': 'Log file not found',
            'searched_paths': log_paths
        }), 404
    
    # Get optional parameters
    tail_lines = request.args.get('tail', type=int)
    start_line = request.args.get('start', type=int, default=0)
    
    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()
            
            if tail_lines:
                # Return last N lines
                lines = lines[-tail_lines:]
            elif start_line > 0:
                # Return from specific line onwards
                lines = lines[start_line:]
            
            content = ''.join(lines)
            
            return jsonify({
                'log': content,
                'log_file': log_file,
                'total_lines': len(lines),
                'start_line': start_line if start_line > 0 else (len(lines) - len(lines)),
                'is_running': run_data.get('status') in ['running', 'queued']
            })
    except Exception as e:
        return jsonify({'error': f'Failed to read log: {str(e)}'}), 500

@app.route('/api/run_log/<run_id>/stream', methods=['GET'])
def api_stream_run_log(run_id):
    """Stream Nextflow log for active runs (Server-Sent Events)"""
    from flask import Response
    
    # Get run info from database
    run_data = get_db().get_run_status(run_id)
    
    if not run_data:
        return jsonify({'error': 'Run ID not found'}), 404
    
    if run_data.get('status') not in ['running', 'queued']:
        return jsonify({'error': 'Run is not active'}), 400
    
    # Get output directory
    output_dir = run_data.get('output_directory')
    if not output_dir or not os.path.exists(output_dir):
        return jsonify({'error': 'Output directory not found'}), 404
    
    # Look for log file
    log_paths = [
        os.path.join(output_dir, '.nextflow.log'),
        os.path.join(output_dir, 'pipeline_info', 'nextflow.log'),
        os.path.join('.', '.nextflow.log'),
    ]
    
    log_file = None
    for path in log_paths:
        if os.path.exists(path):
            log_file = path
            break
    
    if not log_file:
        return jsonify({'error': 'Log file not found'}), 404
    
    def generate():
        """Generate log updates"""
        last_position = 0
        
        # Wait for file to exist
        for _ in range(10):
            if os.path.exists(log_file):
                break
            time.sleep(1)
        
        while True:
            try:
                # Check if run is still active
                current_run = get_db().get_run_status(run_id)
                if current_run.get('status') not in ['running', 'queued']:
                    yield f"data: {{\"status\": \"completed\"}}\n\n"
                    break
                
                # Read new content
                with open(log_file, 'r') as f:
                    f.seek(last_position)
                    new_content = f.read()
                    last_position = f.tell()
                    
                    if new_content:
                        # Send new content as JSON
                        import json
                        yield f"data: {json.dumps({'log': new_content, 'status': 'running'})}\n\n"
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                yield f"data: {{\"error\": \"{str(e)}\"}}\n\n"
                break
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/api/run_log/<run_id>/download', methods=['GET'])
def api_download_run_log(run_id):
    """Download complete Nextflow log file"""
    # Get run info from database
    run_data = get_db().get_run_status(run_id)
    
    if not run_data:
        return jsonify({'error': 'Run ID not found'}), 404
    
    # Get output directory
    output_dir = run_data.get('output_directory')
    if not output_dir or not os.path.exists(output_dir):
        return jsonify({'error': 'Output directory not found'}), 404
    
    # Look for log file
    log_paths = [
        os.path.join(output_dir, '.nextflow.log'),
        os.path.join(output_dir, 'pipeline_info', 'nextflow.log'),
        os.path.join('.', '.nextflow.log'),
    ]
    
    log_file = None
    for path in log_paths:
        if os.path.exists(path):
            log_file = path
            break
    
    if not log_file:
        return jsonify({'error': 'Log file not found'}), 404
    
    return send_file(
        log_file,
        as_attachment=True,
        download_name=f'nextflow_log_{run_id}.log',
        mimetype='text/plain'
    )

if __name__ == '__main__':
    print("=" * 70)
    print("methylong-gui with DuckDB Integration")
    print("=" * 70)
    print(f"Database: {app.config['DB_PATH']}")
    print(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    print(f"Output folder: {app.config['OUTPUT_FOLDER']}")
    print("=" * 70)
    
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)
