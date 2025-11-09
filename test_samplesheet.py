#!/usr/bin/env python3
"""
Test script for samplesheet generation
"""

from app import generate_samplesheet
import os
import tempfile

# Test with dummy data
test_folder = os.path.expanduser('~')
test_ref = '/tmp/test_ref.fasta'

# Create a dummy reference file
with open(test_ref, 'w') as f:
    f.write('>chr1\nATCG\n')

# Create test output
output = tempfile.mktemp(suffix='.csv')

try:
    print(f"Test folder: {test_folder}")
    print(f"Test reference: {test_ref}")
    print(f"Output: {output}")
    
    generate_samplesheet(test_folder, test_ref, 'ont', output)
    
    print("\nGenerated samplesheet:")
    with open(output, 'r') as f:
        print(f.read())
    
    print("\n✓ Test passed!")
    
except Exception as e:
    print(f"\n✗ Test failed: {e}")
    import traceback
    traceback.print_exc()

finally:
    # Cleanup
    if os.path.exists(test_ref):
        os.remove(test_ref)
    if os.path.exists(output):
        os.remove(output)
