// Global variables
let currentRunId = null;
let statusCheckInterval = null;

// Toggle between input methods
function toggleInputMethod() {
    const method = document.getElementById('input-method').value;
    const folderInput = document.getElementById('folder-input');
    const samplesheetInput = document.getElementById('samplesheet-input');
    
    if (method === 'folder') {
        folderInput.style.display = 'block';
        samplesheetInput.style.display = 'none';
    } else {
        folderInput.style.display = 'none';
        samplesheetInput.style.display = 'block';
    }
}

// Toggle DMR population options
function toggleDMRPopulation() {
    const checkbox = document.getElementById('dmr-population-scale');
    const options = document.getElementById('dmr-population-options');
    options.style.display = checkbox.checked ? 'block' : 'none';
}

// Tab switching
function openTab(tabName) {
    const tabContents = document.getElementsByClassName('tab-content');
    for (let content of tabContents) {
        content.classList.remove('active');
    }
    
    const tabButtons = document.getElementsByClassName('tab-button');
    for (let button of tabButtons) {
        button.classList.remove('active');
    }
    
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// Data tab switching
function openDataTab(tabName) {
    const tabContents = document.querySelectorAll('#data-viewer .tab-content');
    for (let content of tabContents) {
        content.classList.remove('active');
    }
    
    const tabButtons = document.querySelectorAll('#data-viewer .tab-button');
    for (let button of tabButtons) {
        button.classList.remove('active');
    }
    
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// Scan folder for raw files
async function scanFolder() {
    const folderPath = document.getElementById('raw-folder').value;
    const method = document.getElementById('method').value;
    
    if (!folderPath) {
        showAlert('Please enter a folder path', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/scan_folder', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({folder_path: folderPath, method: method})
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const resultsDiv = document.getElementById('scan-results');
            resultsDiv.style.display = 'block';
            resultsDiv.innerHTML = `
                <h4>Scan Results:</h4>
                <p><strong>${data.count}</strong> files found</p>
                <ul style="max-height: 200px; overflow-y: auto;">
                    ${data.files.map(f => `<li>${f}</li>`).join('')}
                </ul>
            `;
            showAlert('Folder scanned successfully', 'success');
        } else {
            showAlert(data.error || 'Error scanning folder', 'error');
        }
    } catch (error) {
        showAlert('Error connecting to server: ' + error.message, 'error');
    }
}

// Generate samplesheet
async function generateSamplesheet() {
    console.log('Generate samplesheet clicked');
    const folderPath = document.getElementById('raw-folder').value;
    const referencePath = document.getElementById('reference').value;
    const method = document.getElementById('method').value;
    
    console.log('Folder:', folderPath, 'Reference:', referencePath, 'Method:', method);
    
    // Better validation with specific messages
    if (!folderPath) {
        showAlert('⚠️ Please enter or browse for the raw data folder path', 'warning');
        document.getElementById('raw-folder').focus();
        return;
    }
    
    if (!referencePath) {
        showAlert('⚠️ Please enter or browse for the reference genome path', 'warning');
        document.getElementById('reference').focus();
        return;
    }
    
    // Show loading indicator - use querySelector to be safe
    const button = document.querySelector('.btn-primary[onclick*="generateSamplesheet"]');
    const originalText = button ? button.textContent : null;
    if (button) {
        button.textContent = '⏳ Generating...';
        button.disabled = true;
    }
    
    try {
        console.log('Sending request to /api/generate_samplesheet');
        const response = await fetch('/api/generate_samplesheet', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                folder_path: folderPath,
                reference_path: referencePath,
                method: method
            })
        });
        
        console.log('Response status:', response.status);
        const data = await response.json();
        console.log('Response data:', data);
        
        if (response.ok) {
            showAlert('✓ Samplesheet generated successfully!', 'success');
            document.getElementById('input-method').value = 'samplesheet';
            toggleInputMethod();
            document.getElementById('samplesheet-path').value = data.samplesheet_path;
            
            const resultsDiv = document.getElementById('scan-results');
            resultsDiv.style.display = 'block';
            resultsDiv.innerHTML += `
                <hr style="margin: 10px 0;">
                <p><strong>✓ Samplesheet created:</strong> ${data.filename}</p>
                <p><a href="/download_samplesheet/${data.filename}" download class="btn-secondary">📥 Download Samplesheet</a></p>
            `;
        } else {
            showAlert('✗ ' + (data.error || 'Error generating samplesheet'), 'error');
        }
    } catch (error) {
        console.error('Error in generateSamplesheet:', error);
        showAlert('✗ Error connecting to server: ' + error.message, 'error');
    } finally {
        // Restore button
        if (button) {
            button.textContent = originalText;
            button.disabled = false;
        }
    }
}

// Collect all parameters
function collectParameters() {
    const params = {};
    
    const inputMethod = document.getElementById('input-method').value;
    if (inputMethod === 'folder') {
        params.input = document.getElementById('samplesheet-path').value || '';
    } else {
        params.input = document.getElementById('samplesheet-path').value;
    }
    
    params.outdir = document.getElementById('outdir').value;
    params.profile = document.getElementById('profile').value;
    
    // Add resource profile if selected
    const resourceProfile = document.getElementById('resource-profile').value;
    if (resourceProfile) {
        params.resource_profile = resourceProfile;
    }
    
    const doradoModel = document.getElementById('dorado-model').value;
    if (doradoModel) params.dorado_model = doradoModel;
    
    const doradoMod = document.getElementById('dorado-modification').value;
    if (doradoMod) params.dorado_modification = doradoMod;
    
    // Dorado device settings via ext.args
    const doradoDevice = document.getElementById('dorado-device').value;
    if (doradoDevice && doradoDevice !== 'auto') {
        params.dorado_ext_args = `--device ${doradoDevice}`;
    }
    
    if (document.getElementById('pacbio-modcall').checked) params.pacbio_modcall = true;
    
    const pacbioModcaller = document.getElementById('pacbio-modcaller').value;
    if (pacbioModcaller !== 'jasmine') params.pacbio_modcaller = pacbioModcaller;
    
    const ccsmethCm = document.getElementById('ccsmeth-cm-model').value;
    if (ccsmethCm) params.ccsmeth_cm_model = ccsmethCm;
    
    const ccsmethAg = document.getElementById('ccsmeth-ag-model').value;
    if (ccsmethAg) params.ccsmeth_ag_model = ccsmethAg;
    
    if (document.getElementById('reset').checked) params.reset = true;
    if (document.getElementById('no-trim').checked) params.no_trim = true;
    
    const ontAligner = document.getElementById('ont-aligner').value;
    if (ontAligner !== 'dorado') params.ont_aligner = ontAligner;
    
    // Dorado aligner device settings via ext.args
    const doradoAlignerDevice = document.getElementById('dorado-aligner-device').value;
    if (doradoAlignerDevice && doradoAlignerDevice !== 'auto') {
        params.dorado_aligner_ext_args = `--device ${doradoAlignerDevice}`;
    }
    
    const pacbioAligner = document.getElementById('pacbio-aligner').value;
    if (pacbioAligner !== 'pbmm2') params.pacbio_aligner = pacbioAligner;
    
    const pileupMethod = document.getElementById('pileup-method').value;
    if (pileupMethod !== 'pbcpgtools') params.pileup_method = pileupMethod;
    
    const pileupCount = document.getElementById('pileup-count').value;
    if (pileupCount !== 'model') params.pileup_count = pileupCount;
    
    if (document.getElementById('denovo').checked) params.denovo = true;
    if (document.getElementById('bedgraph').checked) params.bedgraph = true;
    if (document.getElementById('all-contexts').checked) params.all_contexts = true;
    if (document.getElementById('m6a').checked) params.m6a = true;
    if (document.getElementById('skip-snvs').checked) params.skip_snvs = true;
    
    const haplotypeDmrer = document.getElementById('haplotype-dmrer').value;
    if (haplotypeDmrer !== 'dss') params.haplotype_dmrer = haplotypeDmrer;
    
    if (document.getElementById('dmr-population-scale').checked) {
        params.dmr_population_scale = true;
        
        const populationDmrer = document.getElementById('population-dmrer').value;
        if (populationDmrer !== 'dss') params.population_dmrer = populationDmrer;
        
        const dmrA = document.getElementById('dmr-a').value;
        if (dmrA) params.dmr_a = dmrA;
        
        const dmrB = document.getElementById('dmr-b').value;
        if (dmrB) params.dmr_b = dmrB;
    }
    
    if (document.getElementById('fiberseq-enable').checked) params.fiberseq = true;
    
    const email = document.getElementById('email').value;
    if (email) params.email = email;
    
    const multiqcTitle = document.getElementById('multiqc-title').value;
    if (multiqcTitle) params.multiqc_title = multiqcTitle;
    
    const publishMode = document.getElementById('publish-dir-mode').value;
    if (publishMode !== 'copy') params.publish_dir_mode = publishMode;
    
    return params;
}

// Build command string for preview
function buildCommandString(params) {
    let cmd = 'nextflow run nf-core/methylong -r dev';
    
    for (const [key, value] of Object.entries(params)) {
        if (key === 'profile') {
            cmd += ` -profile ${value}`;
        } else if (key === 'resource_profile') {
            cmd += ` -c profiles/configs/${value}.config`;
        } else if (key === 'run_id' || key === 'work_dir') {
            continue;
        } else if (typeof value === 'boolean' && value) {
            cmd += ` --${key}`;
        } else if (value !== null && value !== '') {
            // Quote values that contain spaces (like ext.args)
            if (key.includes('ext_args') && value.includes(' ')) {
                cmd += ` --${key} "${value}"`;
            } else {
                cmd += ` --${key} ${value}`;
            }
        }
    }
    
    return cmd;
}

// Show command preview
function showCommandPreview() {
    const params = collectParameters();
    const commandText = buildCommandString(params);
    
    document.getElementById('command-preview').style.display = 'block';
    document.getElementById('command-text').textContent = commandText;
}

// Run pipeline
async function runPipeline() {
    const params = collectParameters();
    
    if (!params.input) {
        showAlert('Please provide input samplesheet', 'warning');
        return;
    }
    
    if (!params.outdir) {
        showAlert('Please provide output directory', 'warning');
        return;
    }
    
    if (params.dmr_population_scale && (!params.dmr_a || !params.dmr_b)) {
        showAlert('DMR population scale requires both Group A and Group B names', 'warning');
        return;
    }
    
    try {
        showAlert('Starting pipeline...', 'info');
        
        const response = await fetch('/api/run_pipeline', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(params)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentRunId = data.run_id;
            showAlert('Pipeline started successfully!', 'success');
            startStatusMonitoring(data.run_id);
            loadRunList();
            updateRunSelector();
        } else {
            showAlert(data.error || 'Error starting pipeline', 'error');
        }
    } catch (error) {
        showAlert('Error connecting to server: ' + error.message, 'error');
    }
}

// Pipeline control functions
async function pausePipeline() {
    if (!currentRunId) return;
    
    try {
        const response = await fetch(`/api/pause_pipeline/${currentRunId}`, {method: 'POST'});
        const data = await response.json();
        
        if (data.success) {
            showAlert('Pipeline paused', 'success');
            checkRunStatus(currentRunId);
        } else {
            showAlert(data.error || 'Failed to pause pipeline', 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function resumePipeline() {
    if (!currentRunId) return;
    
    try {
        const response = await fetch(`/api/resume_pipeline/${currentRunId}`, {method: 'POST'});
        const data = await response.json();
        
        if (data.success) {
            showAlert('Pipeline resumed', 'success');
            checkRunStatus(currentRunId);
        } else {
            showAlert(data.error || 'Failed to resume pipeline', 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function cancelPipeline() {
    if (!currentRunId) return;
    
    if (!confirm('Are you sure you want to cancel this pipeline? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/cancel_pipeline/${currentRunId}`, {method: 'POST'});
        const data = await response.json();
        
        if (data.success) {
            showAlert('Pipeline cancelled', 'warning');
            checkRunStatus(currentRunId);
        } else {
            showAlert(data.error || 'Failed to cancel pipeline', 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

// Start monitoring pipeline status
function startStatusMonitoring(runId) {
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }
    
    statusCheckInterval = setInterval(() => {
        checkRunStatus(runId);
    }, 5000);
    
    checkRunStatus(runId);
}

// Check run status
async function checkRunStatus(runId) {
    try {
        const response = await fetch(`/api/run_status/${runId}`);
        const data = await response.json();
        
        if (response.ok) {
            updateStatusDisplay(data);
            
            if (data.status === 'completed' || data.status === 'failed' || data.status === 'error' || data.status === 'cancelled') {
                clearInterval(statusCheckInterval);
                statusCheckInterval = null;
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Update status display
function updateStatusDisplay(runData) {
    const statusBox = document.getElementById('run-status');
    const controlsDiv = document.getElementById('pipeline-controls');
    const stepDiv = document.getElementById('current-step');
    const stepsProgressDiv = document.getElementById('steps-progress');
    
    let statusClass = 'status-box';
    let statusMessage = '';
    
    // Store status for log viewer
    statusBox.dataset.status = runData.status;
    
    // Show/hide controls
    if (runData.status === 'running' || runData.status === 'paused') {
        controlsDiv.style.display = 'block';
        stepDiv.style.display = 'block';
        stepsProgressDiv.style.display = 'block';
    } else {
        controlsDiv.style.display = 'none';
    }
    
    switch (runData.status) {
        case 'queued':
            statusClass = 'status-box';
            statusMessage = '<div class="spinner"></div> Pipeline queued...';
            break;
        case 'running':
            statusClass = 'status-box status-running';
            statusMessage = '<div class="spinner"></div> Pipeline running...';
            break;
        case 'paused':
            statusClass = 'status-box status-running';
            statusMessage = '⏸️ Pipeline paused';
            break;
        case 'completed':
            statusClass = 'status-box status-completed';
            statusMessage = '✓ Pipeline completed successfully!';
            break;
        case 'failed':
            statusClass = 'status-box status-failed';
            statusMessage = '✗ Pipeline failed';
            break;
        case 'cancelled':
            statusClass = 'status-box status-failed';
            statusMessage = '⏹️ Pipeline cancelled';
            break;
        case 'error':
            statusClass = 'status-box status-failed';
            statusMessage = '✗ Error: ' + (runData.error_message || 'Unknown error');
            break;
    }
    
    statusBox.className = statusClass;
    statusBox.innerHTML = `
        <h4>Run ID: ${currentRunId || 'N/A'}</h4>
        <p>${statusMessage}</p>
    `;
    
    // Add progress bar if available
    if (runData.progress && runData.progress.total_steps > 0) {
        const progress = runData.progress.progress_percentage || 0;
        statusBox.innerHTML += `
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${progress}%">
                    ${progress.toFixed(1)}%
                </div>
            </div>
            <p>Steps: ${runData.progress.completed_steps}/${runData.progress.total_steps} completed</p>
        `;
    }
    
    statusBox.innerHTML += `
        <p><small>Started: ${runData.start_time || 'N/A'}</small></p>
        ${runData.end_time ? `<p><small>Ended: ${runData.end_time}</small></p>` : ''}
    `;
    
    // Display current step
    if (runData.current_step_info) {
        document.getElementById('step-details').innerHTML = `
            <p><strong>Step:</strong> ${runData.current_step_info.step_name}</p>
            <p><strong>Type:</strong> ${runData.current_step_info.step_type}</p>
            <p><strong>Started:</strong> ${runData.current_step_info.start_time || 'N/A'}</p>
        `;
    }
    
    // Load steps visualization
    if (runData.status === 'running' || runData.status === 'paused') {
        loadSteps(runData.run_id);
    }
}

// Load pipeline steps
async function loadSteps(runId) {
    try {
        const response = await fetch(`/api/run_steps/${runId}`);
        const data = await response.json();
        
        if (data.steps && data.steps.length > 0) {
            const container = document.getElementById('steps-container');
            container.innerHTML = data.steps.map(step => `
                <div class="step-item ${step.status}">
                    <div>
                        <span class="step-name">${step.step_name}</span>
                        <small style="color: #6c757d;"> (${step.step_type})</small>
                        ${step.duration_seconds ? `<small> - ${step.duration_seconds.toFixed(1)}s</small>` : ''}
                    </div>
                    <span class="step-status ${step.status}">${step.status.toUpperCase()}</span>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading steps:', error);
    }
}

// Load run list
async function loadRunList() {
    try {
        const response = await fetch('/api/list_runs');
        const data = await response.json();
        
        if (response.ok && data.runs) {
            const container = document.getElementById('runs-container');
            
            if (data.runs.length === 0) {
                container.innerHTML = '<p>No runs yet</p>';
                return;
            }
            
            container.innerHTML = data.runs.map(run => `
                <div class="run-item">
                    <div onclick="viewRun('${run.run_id}')" style="flex: 1; cursor: pointer;">
                        <div class="run-id">Run ID: ${run.run_id}</div>
                        <span class="run-status ${run.status}">${run.status.toUpperCase()}</span>
                        ${run.progress_percentage ? `<span style="margin-left: 10px;">${run.progress_percentage.toFixed(1)}%</span>` : ''}
                        ${run.current_step ? `<div><small>Current: ${run.current_step}</small></div>` : ''}
                        <div style="margin-top: 5px;">
                            <small>Started: ${new Date(run.start_time).toLocaleString()}</small>
                            ${run.end_time ? `<br><small>Ended: ${new Date(run.end_time).toLocaleString()}</small>` : ''}
                        </div>
                    </div>
                    <button class="btn-secondary" style="margin-left: 10px; white-space: nowrap;" onclick="event.stopPropagation(); viewRunLog('${run.run_id}')">
                        📄 Log
                    </button>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading run list:', error);
    }
}

// View specific run
function viewRun(runId) {
    currentRunId = runId;
    startStatusMonitoring(runId);
}

// View run log
function viewRunLog(runId) {
    currentLogRunId = runId;
    openLogViewer();
}

// Load database stats
async function loadDatabaseStats() {
    try {
        const response = await fetch('/api/database_stats');
        const stats = await response.json();
        
        const container = document.getElementById('db-stats');
        container.innerHTML = Object.entries(stats).map(([table, count]) => `
            <div class="db-stat">
                <span class="db-stat-label">${table.replace(/_/g, ' ').toUpperCase()}</span>
                <span class="db-stat-value">${count.toLocaleString()}</span>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading database stats:', error);
    }
}

// Update run selector for data viewer
async function updateRunSelector() {
    try {
        const response = await fetch('/api/list_runs');
        const data = await response.json();
        
        const select = document.getElementById('data-run-select');
        select.innerHTML = '<option value="">-- Select a run --</option>' +
            data.runs.map(run => `
                <option value="${run.run_id}">
                    ${run.run_id} - ${run.status} (${new Date(run.start_time).toLocaleString()})
                </option>
            `).join('');
    } catch (error) {
        console.error('Error updating run selector:', error);
    }
}

// Load data for selected run
async function loadDataForRun() {
    const runId = document.getElementById('data-run-select').value;
    if (!runId) return;
    
    await loadPileupData(runId);
    await loadDMRData(runId);
    await loadFiberseqData(runId);
}

// Load pileup data
async function loadPileupData(runId) {
    try {
        const response = await fetch(`/api/pileup_data/${runId}`);
        const data = await response.json();
        
        document.getElementById('pileup-summary').innerHTML = `
            <p><strong>${data.count}</strong> pileup records found</p>
        `;
        
        if (data.count > 0) {
            displayPileupTable(data.data.slice(0, 100)); // Show first 100
        }
    } catch (error) {
        console.error('Error loading pileup data:', error);
    }
}

// Display pileup table
function displayPileupTable(data) {
    if (!data || data.length === 0) return;
    
    const container = document.getElementById('pileup-table-container');
    container.innerHTML = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Chr</th>
                    <th>Start</th>
                    <th>End</th>
                    <th>Mod Type</th>
                    <th>% Modified</th>
                    <th>Coverage</th>
                </tr>
            </thead>
            <tbody>
                ${data.map(row => `
                    <tr>
                        <td>${row.chromosome}</td>
                        <td>${row.start_position}</td>
                        <td>${row.end_position}</td>
                        <td>${row.modification_type}</td>
                        <td>${row.percent_modified ? row.percent_modified.toFixed(2) : 'N/A'}</td>
                        <td>${row.coverage || 'N/A'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// Load DMR data
async function loadDMRData(runId) {
    try {
        const response = await fetch(`/api/dmr_data/${runId}`);
        const data = await response.json();
        
        document.getElementById('dmr-summary').innerHTML = `
            <p><strong>${data.count}</strong> DMR records found</p>
        `;
        
        if (data.count > 0) {
            displayDMRTable(data.data.slice(0, 100));
        }
    } catch (error) {
        console.error('Error loading DMR data:', error);
    }
}

// Display DMR table
function displayDMRTable(data) {
    if (!data || data.length === 0) return;
    
    const container = document.getElementById('dmr-table-container');
    container.innerHTML = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Chr</th>
                    <th>Start</th>
                    <th>End</th>
                    <th>Type</th>
                    <th>Meth Diff</th>
                    <th>P-value</th>
                </tr>
            </thead>
            <tbody>
                ${data.map(row => `
                    <tr>
                        <td>${row.chromosome}</td>
                        <td>${row.start_position}</td>
                        <td>${row.end_position}</td>
                        <td>${row.dmr_type}</td>
                        <td>${row.methylation_difference ? row.methylation_difference.toFixed(2) : 'N/A'}</td>
                        <td>${row.pvalue ? row.pvalue.toExponential(2) : 'N/A'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// Load Fiber-seq data
async function loadFiberseqData(runId) {
    try {
        const response = await fetch(`/api/fiberseq_data/${runId}`);
        const data = await response.json();
        
        document.getElementById('fiberseq-summary').innerHTML = `
            <p><strong>${data.count}</strong> Fiber-seq records found</p>
        `;
        
        if (data.count > 0) {
            displayFiberseqTable(data.data.slice(0, 100));
        }
    } catch (error) {
        console.error('Error loading Fiber-seq data:', error);
    }
}

// Display Fiber-seq table
function displayFiberseqTable(data) {
    if (!data || data.length === 0) return;
    
    const container = document.getElementById('fiberseq-table-container');
    container.innerHTML = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Chr</th>
                    <th>Start</th>
                    <th>End</th>
                    <th>Feature</th>
                    <th>Score</th>
                </tr>
            </thead>
            <tbody>
                ${data.map(row => `
                    <tr>
                        <td>${row.chromosome}</td>
                        <td>${row.start_position}</td>
                        <td>${row.end_position}</td>
                        <td>${row.feature_type}</td>
                        <td>${row.score ? row.score.toFixed(2) : 'N/A'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// Show alert message
function showAlert(message, type) {
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    const mainContent = document.querySelector('.main-content');
    mainContent.insertBefore(alert, mainContent.firstChild);
    
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadRunList();
    updateRunSelector();
    loadDatabaseStats();
    loadResourceProfiles();
    
    setInterval(loadRunList, 30000);
    setInterval(loadDatabaseStats, 60000);
});

// File/Folder Browser Functions
let browserTargetInput = null;
let browserMode = 'folder'; // 'folder' or 'file'
let browserFileExtensions = [];
let currentBrowserPath = null;
let selectedBrowserPath = null;

async function openFolderBrowser(inputId) {
    browserTargetInput = inputId;
    browserMode = 'folder';
    browserFileExtensions = [];
    
    // Start from current value or home directory
    const currentValue = document.getElementById(inputId).value;
    const startPath = currentValue || '~';
    
    document.getElementById('browser-title').textContent = 'Select Folder';
    document.getElementById('browser-modal').style.display = 'flex';
    
    await loadDirectory(startPath);
}

async function openFileBrowser(inputId, extensions = []) {
    browserTargetInput = inputId;
    browserMode = 'file';
    browserFileExtensions = extensions;
    
    // Start from current value's directory or home
    const currentValue = document.getElementById(inputId).value;
    let startPath = '~';
    
    if (currentValue && currentValue.includes('/')) {
        const dir = currentValue.substring(0, currentValue.lastIndexOf('/'));
        if (dir) startPath = dir;
    }
    
    const extText = extensions.length ? ` (${extensions.join(', ')})` : '';
    document.getElementById('browser-title').textContent = 'Select File' + extText;
    document.getElementById('browser-modal').style.display = 'flex';
    
    await loadDirectory(startPath);
}

async function loadDirectory(path) {
    try {
        const response = await fetch('/api/list_directory', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({path: path})
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            showAlert(data.error || 'Error loading directory', 'error');
            return;
        }
        
        currentBrowserPath = data.current_path;
        document.getElementById('current-path').value = currentBrowserPath;
        
        // Display items
        const container = document.getElementById('path-items');
        container.innerHTML = '';
        
        // Sort: folders first, then files
        const folders = data.items.filter(item => item.is_dir);
        const files = data.items.filter(item => !item.is_dir);
        
        // Show folders
        folders.forEach(item => {
            const div = createPathItem(item, true);
            container.appendChild(div);
        });
        
        // Show files (only in file mode)
        if (browserMode === 'file') {
            files.forEach(item => {
                // Filter by extensions if specified
                if (browserFileExtensions.length > 0) {
                    const matchesExt = browserFileExtensions.some(ext => 
                        item.name.toLowerCase().endsWith(ext.toLowerCase())
                    );
                    if (!matchesExt) return;
                }
                
                const div = createPathItem(item, false);
                container.appendChild(div);
            });
        }
        
        // If folder mode, enable selecting current directory
        if (browserMode === 'folder') {
            selectedBrowserPath = currentBrowserPath;
            document.getElementById('selected-path').value = currentBrowserPath;
        }
        
    } catch (error) {
        showAlert('Error loading directory: ' + error.message, 'error');
    }
}

function createPathItem(item, isFolder) {
    const div = document.createElement('div');
    div.className = 'path-item ' + (isFolder ? 'folder' : 'file');
    
    const icon = document.createElement('span');
    icon.className = 'path-icon';
    icon.textContent = isFolder ? '📁' : '📄';
    
    const name = document.createElement('span');
    name.className = 'path-name';
    name.textContent = item.name;
    
    div.appendChild(icon);
    div.appendChild(name);
    
    // Add size for files
    if (!isFolder && item.size !== null) {
        const info = document.createElement('span');
        info.className = 'path-info';
        info.textContent = formatBytes(item.size);
        div.appendChild(info);
    }
    
    // Click handler
    if (isFolder) {
        div.onclick = () => loadDirectory(item.path);
    } else {
        div.onclick = () => selectPath(item.path, div);
    }
    
    return div;
}

function selectPath(path, element) {
    // Remove previous selection
    document.querySelectorAll('.path-item').forEach(item => {
        item.classList.remove('selected');
    });
    
    // Add selection to clicked item
    element.classList.add('selected');
    
    selectedBrowserPath = path;
    document.getElementById('selected-path').value = path;
}

function navigateUp() {
    if (!currentBrowserPath || currentBrowserPath === '/') return;
    
    const parent = currentBrowserPath.substring(0, currentBrowserPath.lastIndexOf('/')) || '/';
    loadDirectory(parent);
}

function goToHome() {
    loadDirectory('~');
}

function confirmSelection() {
    if (!selectedBrowserPath && browserMode === 'file') {
        showAlert('Please select a file', 'warning');
        return;
    }
    
    const path = browserMode === 'folder' ? currentBrowserPath : selectedBrowserPath;
    
    if (browserTargetInput) {
        document.getElementById(browserTargetInput).value = path;
    }
    
    closeBrowser();
}

function closeBrowser() {
    document.getElementById('browser-modal').style.display = 'none';
    browserTargetInput = null;
    selectedBrowserPath = null;
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// ========================================================================
// Resource Profile Management
// ========================================================================

async function loadResourceProfiles() {
    try {
        const response = await fetch('/api/resource_profiles');
        const profiles = await response.json();
        
        const select = document.getElementById('resource-profile');
        const editSelect = document.getElementById('edit-profile-select');
        
        // Clear existing options (except first)
        select.innerHTML = '<option value="">None (Use defaults)</option>';
        editSelect.innerHTML = '<option value="">-- Select a profile --</option>';
        
        // Add profiles
        for (const [id, profile] of Object.entries(profiles)) {
            const option = document.createElement('option');
            option.value = id;
            option.textContent = `${profile.name}${profile.is_default ? ' (Default)' : ''}`;
            select.appendChild(option);
            
            if (!profile.is_default) {
                const editOption = option.cloneNode(true);
                editSelect.appendChild(editOption);
            }
        }
    } catch (error) {
        console.error('Error loading profiles:', error);
    }
}

function openResourceProfileManager() {
    loadResourceProfiles();
    loadProfileList();
    document.getElementById('profile-manager-modal').style.display = 'flex';
}

function closeProfileManager() {
    document.getElementById('profile-manager-modal').style.display = 'none';
}

function openProfileTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('#profile-manager-modal .tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('#profile-manager-modal .tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const tabs = {
        'select': 'select-profile-tab',
        'create': 'create-profile-tab',
        'edit': 'edit-profile-tab'
    };
    
    document.getElementById(tabs[tabName]).classList.add('active');
    event.target.classList.add('active');
}

async function loadProfileList() {
    try {
        const response = await fetch('/api/resource_profiles');
        const profiles = await response.json();
        
        const listDiv = document.getElementById('profile-list');
        listDiv.innerHTML = '';
        
        for (const [id, profile] of Object.entries(profiles)) {
            const profileCard = document.createElement('div');
            profileCard.className = 'card';
            profileCard.style.marginBottom = '15px';
            
            profileCard.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div style="flex: 1;">
                        <h3>${profile.name} ${profile.is_default ? '<span style="color: #4CAF50;">(Default)</span>' : ''}</h3>
                        <p style="color: #666; margin: 5px 0;">${profile.description}</p>
                        <small style="color: #888;">Created: ${new Date(profile.created).toLocaleString()}</small>
                    </div>
                    <div style="display: flex; gap: 5px; flex-wrap: wrap;">
                        <button class="btn-secondary" onclick="useProfile('${id}')">Use</button>
                        <button class="btn-secondary" onclick="viewProfile('${id}')">View</button>
                        ${!profile.is_default ? `
                            <button class="btn-secondary" onclick="duplicateProfile('${id}')">Duplicate</button>
                            <button class="btn-secondary" style="background: #f44336;" onclick="deleteProfile('${id}')">Delete</button>
                        ` : ''}
                    </div>
                </div>
            `;
            
            listDiv.appendChild(profileCard);
        }
    } catch (error) {
        console.error('Error loading profile list:', error);
    }
}

function useProfile(profileId) {
    document.getElementById('resource-profile').value = profileId;
    closeProfileManager();
    showAlert(`Profile selected: ${profileId}`, 'success');
}

async function viewProfile(profileId) {
    try {
        const response = await fetch(`/api/resource_profiles/${profileId}`);
        const profile = await response.json();
        
        const content = `
            <div class="card">
                <h3>${profile.name}</h3>
                <p>${profile.description}</p>
                
                <h4>Resource Limits:</h4>
                <ul>
                    <li>CPUs: ${profile.resource_limits.cpus}</li>
                    <li>Memory: ${profile.resource_limits.memory}</li>
                    <li>Time: ${profile.resource_limits.time}</li>
                    <li>Max Forks: ${profile.max_forks}</li>
                </ul>
                
                <h4>Process Labels:</h4>
                <table class="data-table">
                    <tr><th>Label</th><th>CPUs</th><th>Memory</th><th>Time</th></tr>
                    ${Object.entries(profile.process_labels).map(([label, res]) => `
                        <tr><td>${label}</td><td>${res.cpus}</td><td>${res.memory}</td><td>${res.time}</td></tr>
                    `).join('')}
                </table>
                
                ${profile.process_overrides ? `
                    <h4>Process Overrides:</h4>
                    <table class="data-table">
                        <tr><th>Process</th><th>CPUs</th><th>Memory</th></tr>
                        ${Object.entries(profile.process_overrides).map(([proc, res]) => `
                            <tr><td>${proc}</td><td>${res.cpus || '-'}</td><td>${res.memory || '-'}</td></tr>
                        `).join('')}
                    </table>
                ` : ''}
            </div>
        `;
        
        alert(profile.name + '\n\n' + profile.description);
    } catch (error) {
        showAlert('Error viewing profile: ' + error.message, 'error');
    }
}

async function deleteProfile(profileId) {
    if (!confirm(`Are you sure you want to delete this profile?`)) {
        return;
    }
    
    try {
        const response = await fetch(`/api/resource_profiles/${profileId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showAlert('Profile deleted successfully', 'success');
            loadProfileList();
            loadResourceProfiles();
        } else {
            const data = await response.json();
            showAlert('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showAlert('Error deleting profile: ' + error.message, 'error');
    }
}

async function duplicateProfile(sourceId) {
    const newId = prompt('Enter ID for new profile:');
    if (!newId) return;
    
    const newName = prompt('Enter name for new profile:');
    if (!newName) return;
    
    try {
        const response = await fetch(`/api/resource_profiles/${sourceId}/duplicate`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({new_id: newId, new_name: newName})
        });
        
        if (response.ok) {
            showAlert('Profile duplicated successfully', 'success');
            loadProfileList();
            loadResourceProfiles();
        } else {
            const data = await response.json();
            showAlert('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showAlert('Error duplicating profile: ' + error.message, 'error');
    }
}

async function saveProfile() {
    const profileId = document.getElementById('profile-id').value.trim();
    const profileName = document.getElementById('profile-name').value.trim();
    const profileDesc = document.getElementById('profile-description').value.trim();
    
    if (!profileId || !profileName) {
        showAlert('Please fill in Profile ID and Name', 'warning');
        return;
    }
    
    const profileData = {
        name: profileName,
        description: profileDesc,
        resource_limits: {
            cpus: parseInt(document.getElementById('limit-cpus').value),
            memory: document.getElementById('limit-memory').value + '.GB',
            time: document.getElementById('limit-time').value + '.h'
        },
        max_forks: parseInt(document.getElementById('max-forks').value),
        process_labels: {
            process_low: {
                cpus: parseInt(document.getElementById('low-cpus').value),
                memory: document.getElementById('low-memory').value + '.GB',
                time: document.getElementById('low-time').value + '.h'
            },
            process_medium: {
                cpus: parseInt(document.getElementById('medium-cpus').value),
                memory: document.getElementById('medium-memory').value + '.GB',
                time: document.getElementById('medium-time').value + '.h'
            },
            process_high: {
                cpus: parseInt(document.getElementById('high-cpus').value),
                memory: document.getElementById('high-memory').value + '.GB',
                time: document.getElementById('high-time').value + '.h'
            }
        },
        process_overrides: {}
    };
    
    // Add overrides if enabled
    if (document.getElementById('override-dorado').checked) {
        profileData.process_overrides['DORADO_.*'] = {
            cpus: parseInt(document.getElementById('dorado-cpus').value),
            memory: document.getElementById('dorado-memory').value + '.GB'
        };
    }
    
    if (document.getElementById('override-minimap2').checked) {
        profileData.process_overrides['MINIMAP2.*'] = {
            cpus: parseInt(document.getElementById('minimap2-cpus').value),
            memory: document.getElementById('minimap2-memory').value + '.GB'
        };
    }
    
    if (document.getElementById('override-dmr').checked) {
        profileData.process_overrides['DMR_.*'] = {
            cpus: parseInt(document.getElementById('dmr-cpus').value),
            memory: document.getElementById('dmr-memory').value + '.GB'
        };
    }
    
    try {
        const response = await fetch('/api/resource_profiles', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                profile_id: profileId,
                profile_data: profileData
            })
        });
        
        if (response.ok) {
            showAlert('Profile created successfully!', 'success');
            resetProfileForm();
            loadProfileList();
            loadResourceProfiles();
            openProfileTab('select');
        } else {
            const data = await response.json();
            showAlert('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showAlert('Error saving profile: ' + error.message, 'error');
    }
}

function resetProfileForm() {
    document.getElementById('profile-form').reset();
    document.getElementById('limit-cpus').value = 16;
    document.getElementById('limit-memory').value = 64;
    document.getElementById('limit-time').value = 72;
    document.getElementById('max-forks').value = 4;
}

// ============================================================================
// Log Viewer Functions
// ============================================================================

let currentLogRunId = null;
let logAutoRefreshInterval = null;
let logEventSource = null;

function openLogViewer() {
    if (!currentRunId) {
        alert('No active run');
        return;
    }
    
    currentLogRunId = currentRunId;
    document.getElementById('log-viewer-modal').style.display = 'flex';
    loadLog();
    
    // Start auto-refresh for running pipelines
    const status = document.getElementById('run-status').dataset.status;
    if (status === 'running' || status === 'queued') {
        startAutoRefresh();
    }
}

function closeLogViewer() {
    document.getElementById('log-viewer-modal').style.display = 'none';
    stopAutoRefresh();
    if (logEventSource) {
        logEventSource.close();
        logEventSource = null;
    }
}

function loadLog() {
    if (!currentLogRunId) return;
    
    const logContainer = document.getElementById('log-container');
    const logStatus = document.getElementById('log-status');
    
    logStatus.textContent = 'Loading...';
    
    fetch(`/api/run_log/${currentLogRunId}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                logContainer.textContent = `Error: ${data.error}`;
                if (data.searched_paths) {
                    logContainer.textContent += '\n\nSearched paths:\n' + data.searched_paths.join('\n');
                }
                logStatus.textContent = 'Error loading log';
            } else {
                logContainer.textContent = data.log || '(empty log)';
                logStatus.textContent = `Log file: ${data.log_file} | Total lines: ${data.total_lines} | Status: ${data.is_running ? 'Running' : 'Completed'}`;
                
                // Auto-scroll if enabled
                if (document.getElementById('follow-log').checked) {
                    logContainer.scrollTop = logContainer.scrollHeight;
                }
            }
        })
        .catch(error => {
            logContainer.textContent = `Error loading log: ${error}`;
            logStatus.textContent = 'Error';
        });
}

function refreshLog() {
    loadLog();
}

function downloadLog() {
    if (!currentLogRunId) return;
    
    window.location.href = `/api/run_log/${currentLogRunId}/download`;
}

function startAutoRefresh() {
    // Clear any existing interval
    stopAutoRefresh();
    
    // Refresh every 3 seconds
    logAutoRefreshInterval = setInterval(() => {
        loadLog();
    }, 3000);
    
    document.getElementById('auto-refresh-icon').textContent = '⏸️';
}

function stopAutoRefresh() {
    if (logAutoRefreshInterval) {
        clearInterval(logAutoRefreshInterval);
        logAutoRefreshInterval = null;
        document.getElementById('auto-refresh-icon').textContent = '▶️';
    }
}

function toggleAutoRefresh() {
    if (logAutoRefreshInterval) {
        stopAutoRefresh();
    } else {
        startAutoRefresh();
    }
}

// Add a "View Log" button to each run in the run list
function addLogButtonToRun(runElement, runId) {
    const logButton = document.createElement('button');
    logButton.className = 'btn-secondary';
    logButton.textContent = '📄 View Log';
    logButton.style.marginLeft = '10px';
    logButton.onclick = () => {
        currentLogRunId = runId;
        openLogViewer();
    };
    return logButton;
}


