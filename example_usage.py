"""
Example usage of DDR Report Builder.

This script demonstrates how to use the DDR Report Builder programmatically.
"""
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from report_builder.runner import main

if __name__ == '__main__':
    # Example 1: Basic usage with AI
    # Make sure OPENAI_API_KEY is set in environment
    print("Example: Running DDR Report Builder")
    print("=" * 50)
    
    # Example command line arguments
    # This would be equivalent to:
    # python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md
    
    example_args = [
        '--inputs',
        'inspection.pdf',  # Replace with actual file paths
        'thermal.pdf',      # Replace with actual file paths
        '--out',
        'example_report.md',
        '--title',
        'Example DDR Report',
        '--site',
        'Example Site'
    ]
    
    print("\nTo run with command line:")
    print("python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md")
    print("\nOr with API key:")
    print("python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md --api-key YOUR_KEY")
    print("\nOr without AI (rule-based):")
    print("python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md --no-ai")
    
    # Uncomment to run programmatically:
    # main(example_args)
