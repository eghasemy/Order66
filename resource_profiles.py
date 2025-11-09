"""
Resource Profiles Manager
Handles creation, storage, and retrieval of Nextflow resource configuration profiles
"""

import json
import os
from pathlib import Path
from datetime import datetime

class ResourceProfileManager:
    def __init__(self, profiles_dir='profiles'):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(exist_ok=True)
        self.profiles_file = self.profiles_dir / 'resource_profiles.json'
        self.config_dir = self.profiles_dir / 'configs'
        self.config_dir.mkdir(exist_ok=True)
        
        # Load or create profiles database
        self.profiles = self._load_profiles()
        
        # Create default profiles if none exist
        if not self.profiles:
            self._create_default_profiles()
    
    def _load_profiles(self):
        """Load profiles from JSON file"""
        if self.profiles_file.exists():
            with open(self.profiles_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_profiles(self):
        """Save profiles to JSON file"""
        with open(self.profiles_file, 'w') as f:
            json.dump(self.profiles, f, indent=2)
    
    def _create_default_profiles(self):
        """Create default resource profiles"""
        defaults = {
            'laptop': {
                'name': 'Laptop / Small Desktop',
                'description': 'For laptops and small workstations (8 cores, 16GB RAM)',
                'resource_limits': {
                    'cpus': 8,
                    'memory': '16.GB',
                    'time': '48.h'
                },
                'max_forks': 2,
                'process_labels': {
                    'process_low': {'cpus': 2, 'memory': '4.GB', 'time': '6.h'},
                    'process_medium': {'cpus': 4, 'memory': '8.GB', 'time': '12.h'},
                    'process_high': {'cpus': 6, 'memory': '12.GB', 'time': '24.h'}
                },
                'process_overrides': {
                    'DORADO_.*': {'cpus': 6, 'memory': '12.GB'},
                    'MINIMAP2.*': {'cpus': 6, 'memory': '8.GB'},
                    'DMR_.*': {'cpus': 4, 'memory': '8.GB'}
                },
                'created': datetime.now().isoformat(),
                'is_default': True
            },
            'workstation': {
                'name': 'Workstation / Mid-range Server',
                'description': 'For workstations and mid-range servers (16 cores, 64GB RAM)',
                'resource_limits': {
                    'cpus': 16,
                    'memory': '64.GB',
                    'time': '72.h'
                },
                'max_forks': 4,
                'process_labels': {
                    'process_low': {'cpus': 2, 'memory': '8.GB', 'time': '6.h'},
                    'process_medium': {'cpus': 6, 'memory': '24.GB', 'time': '12.h'},
                    'process_high': {'cpus': 12, 'memory': '48.GB', 'time': '24.h'}
                },
                'process_overrides': {
                    'DORADO_.*': {'cpus': 12, 'memory': '32.GB'},
                    'MINIMAP2.*': {'cpus': 12, 'memory': '24.GB'},
                    'DMR_.*': {'cpus': 8, 'memory': '16.GB'}
                },
                'created': datetime.now().isoformat(),
                'is_default': True
            },
            'hpc': {
                'name': 'HPC / High-end Server',
                'description': 'For HPC systems and high-end servers (64+ cores, 256GB+ RAM)',
                'resource_limits': {
                    'cpus': 64,
                    'memory': '256.GB',
                    'time': '168.h'
                },
                'max_forks': 8,
                'process_labels': {
                    'process_low': {'cpus': 4, 'memory': '16.GB', 'time': '6.h'},
                    'process_medium': {'cpus': 16, 'memory': '64.GB', 'time': '12.h'},
                    'process_high': {'cpus': 32, 'memory': '128.GB', 'time': '24.h'}
                },
                'process_overrides': {
                    'DORADO_.*': {'cpus': 24, 'memory': '64.GB'},
                    'MINIMAP2.*': {'cpus': 24, 'memory': '48.GB'},
                    'DMR_.*': {'cpus': 16, 'memory': '32.GB'}
                },
                'created': datetime.now().isoformat(),
                'is_default': True
            }
        }
        
        for profile_id, profile_data in defaults.items():
            self.profiles[profile_id] = profile_data
            self._generate_config_file(profile_id, profile_data)
        
        self._save_profiles()
    
    def _generate_config_file(self, profile_id, profile_data):
        """Generate Nextflow config file from profile data"""
        config_path = self.config_dir / f'{profile_id}.config'
        
        config_content = f"""// Resource Profile: {profile_data['name']}
// {profile_data['description']}
// Generated: {datetime.now().isoformat()}

// Hard caps — never request more than your box has
process {{
  resourceLimits = [ 
    cpus: {profile_data['resource_limits']['cpus']}, 
    memory: {profile_data['resource_limits']['memory']}, 
    time: {profile_data['resource_limits']['time']}
  ]
  maxForks = {profile_data['max_forks']}
}}

// Generic defaults by label (works across nf-core pipelines)
process {{
"""
        
        # Add process labels
        for label, resources in profile_data['process_labels'].items():
            cpus = resources['cpus']
            memory = resources['memory']
            time = resources['time']
            config_content += f"""  withLabel: {label} {{
    cpus   = {{ {cpus}  * task.attempt }}
    memory = {{ {memory} * task.attempt }}
    time   = {{ {time} * task.attempt }}
  }}
"""
        
        config_content += "}\n\n"
        
        # Add process overrides
        if profile_data.get('process_overrides'):
            config_content += "// Optional: nudge known heavy steps higher\nprocess {\n"
            for process_name, resources in profile_data['process_overrides'].items():
                cpus = resources.get('cpus', '')
                memory = resources.get('memory', '')
                config_content += f"  withName: /{process_name}/ {{ "
                if cpus:
                    config_content += f"cpus = {cpus}; "
                if memory:
                    config_content += f"memory = {memory}"
                config_content += " }\n"
            config_content += "}\n"
        
        with open(config_path, 'w') as f:
            f.write(config_content)
        
        return str(config_path)
    
    def list_profiles(self):
        """Return list of all profiles"""
        return {
            profile_id: {
                'name': data['name'],
                'description': data['description'],
                'is_default': data.get('is_default', False),
                'created': data.get('created', '')
            }
            for profile_id, data in self.profiles.items()
        }
    
    def get_profile(self, profile_id):
        """Get a specific profile"""
        return self.profiles.get(profile_id)
    
    def get_config_path(self, profile_id):
        """Get path to config file for a profile"""
        return str(self.config_dir / f'{profile_id}.config')
    
    def create_profile(self, profile_id, profile_data):
        """Create a new profile"""
        profile_data['created'] = datetime.now().isoformat()
        profile_data['is_default'] = False
        
        self.profiles[profile_id] = profile_data
        self._generate_config_file(profile_id, profile_data)
        self._save_profiles()
        
        return profile_id
    
    def update_profile(self, profile_id, profile_data):
        """Update an existing profile"""
        if profile_id not in self.profiles:
            raise ValueError(f"Profile {profile_id} not found")
        
        # Keep created date and is_default status
        profile_data['created'] = self.profiles[profile_id].get('created', datetime.now().isoformat())
        profile_data['is_default'] = self.profiles[profile_id].get('is_default', False)
        
        self.profiles[profile_id] = profile_data
        self._generate_config_file(profile_id, profile_data)
        self._save_profiles()
        
        return profile_id
    
    def delete_profile(self, profile_id):
        """Delete a profile (cannot delete defaults)"""
        if profile_id not in self.profiles:
            raise ValueError(f"Profile {profile_id} not found")
        
        if self.profiles[profile_id].get('is_default'):
            raise ValueError(f"Cannot delete default profile")
        
        # Remove config file
        config_path = self.config_dir / f'{profile_id}.config'
        if config_path.exists():
            config_path.unlink()
        
        del self.profiles[profile_id]
        self._save_profiles()
    
    def duplicate_profile(self, source_id, new_id, new_name=None):
        """Duplicate an existing profile"""
        if source_id not in self.profiles:
            raise ValueError(f"Source profile {source_id} not found")
        
        if new_id in self.profiles:
            raise ValueError(f"Profile {new_id} already exists")
        
        # Copy profile data
        new_profile = self.profiles[source_id].copy()
        new_profile['name'] = new_name or f"{new_profile['name']} (Copy)"
        new_profile['is_default'] = False
        new_profile['created'] = datetime.now().isoformat()
        
        return self.create_profile(new_id, new_profile)
