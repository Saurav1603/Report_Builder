"""
Main runner for DDR Report Builder.
Orchestrates the complete workflow: ingestion -> AI extraction -> synthesis -> report generation.
"""
import argparse
import sys
import os
from typing import List

from .utils import read_file_list
from .ingest import ingest
from .ai_processor import AIProcessor
from .generate import generate_markdown_report


def main(argv: List[str] = None):
    parser = argparse.ArgumentParser(
        description='DDR Report Builder - AI-powered Detailed Diagnostic Report generation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md

  # With custom metadata
  python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md --title "Site Inspection DDR" --site "Building A"

  # With API key
  python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md --api-key YOUR_API_KEY

Note: Set OPENAI_API_KEY environment variable or use --api-key flag.
        """
    )
    parser.add_argument(
        '--inputs', '-i',
        nargs='+',
        required=True,
        help='Input files (PDF, image, CSV, TXT, DOCX) - inspection and thermal reports'
    )
    parser.add_argument(
        '--out', '-o',
        default='report.md',
        help='Output markdown file path (default: report.md)'
    )
    parser.add_argument(
        '--title',
        default='Detailed Diagnostic Report (DDR)',
        help='Report title'
    )
    parser.add_argument(
        '--site',
        default='Site',
        help='Site name/location'
    )
    parser.add_argument(
        '--api-key',
        default=None,
        help='OpenAI API key (or set OPENAI_API_KEY environment variable)'
    )
    parser.add_argument(
        '--model',
        default='gpt-4o-mini',
        help='OpenAI model to use (default: gpt-4o-mini)'
    )
    parser.add_argument(
        '--no-images',
        action='store_true',
        help='Skip image extraction from PDFs'
    )
    parser.add_argument(
        '--output-dir',
        default=None,
        help='Directory to save report and images (default: same as output file directory)'
    )
    parser.add_argument(
        '--no-ai',
        action='store_true',
        help='Use rule-based extraction instead of AI (fallback mode)'
    )
    
    args = parser.parse_args(argv)
    
    # Validate inputs
    paths = read_file_list(args.inputs)
    for path in paths:
        if not os.path.exists(path):
            print(f"Error: File not found: {path}", file=sys.stderr)
            sys.exit(1)
    
    print(f"Ingesting {len(paths)} files...")
    
    # Step 1: Ingest documents
    try:
        data = ingest(paths, extract_pdf_images=not args.no_images)
        # Avoid special symbols that can cause encoding issues on some Windows consoles
        print(f"[OK] Extracted {len(data.get('texts', []))} text blocks")
        print(f"[OK] Extracted {len(data.get('tables', []))} tables")
        print(f"[OK] Extracted {len(data.get('images', []))} images")
    except Exception as e:
        print(f"Error during ingestion: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Step 2: AI-powered extraction and structuring (or fallback)
    if args.no_ai:
        print("\nUsing rule-based extraction (no AI)...")
        try:
            from .extract import extract_observations
            from .ai_processor import AIProcessor
            
            # Create a dummy processor just for fallback methods
            class FallbackProcessor:
                def _fallback_extraction(self, texts, tables):
                    from .extract import extract_observations
                    observations = extract_observations(texts)
                    
                    property_issues = []
                    area_observations = {}
                    
                    for obs in observations:
                        location = obs.get("location", "Unspecified Area")
                        if location not in area_observations:
                            area_observations[location] = []
                        
                        area_observations[location].append({
                            "observation": obs.get("text", ""),
                            "thermal_data": "",
                            "severity": obs.get("severity_guess", "medium"),
                            "image_relevant": False
                        })
                        
                        property_issues.append({
                            "issue": obs.get("text", ""),
                            "location": location,
                            "severity": obs.get("severity_guess", "medium"),
                            "source": obs.get("source", "unknown")
                        })
                    
                    area_obs_list = [
                        {"area": area, "observations": obs_list}
                        for area, obs_list in area_observations.items()
                    ]
                    
                    return {
                        "property_issues": property_issues,
                        "area_observations": area_obs_list,
                        "thermal_readings": [],
                        "probable_root_causes": [],
                        "conflicts": [],
                        "missing_info": ["Using rule-based extraction (no AI)"]
                    }
                
                def _fallback_synthesis(self, structured_data):
                    property_issues = structured_data.get("property_issues", [])
                    area_obs = structured_data.get("area_observations", [])
                    
                    high_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "high")
                    medium_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "medium")
                    low_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "low")
                    
                    recommended_actions = []
                    for issue in property_issues[:5]:
                        severity = issue.get("severity", "medium")
                        priority = "high" if severity == "high" else "medium" if severity == "medium" else "low"
                        recommended_actions.append({
                            "priority": priority,
                            "action": f"Address issue at {issue.get('location', 'unspecified location')}: {issue.get('issue', '')[:100]}",
                            "issue": issue.get("issue", ""),
                            "timeline": "Urgent" if priority == "high" else "As soon as possible" if priority == "medium" else "When convenient"
                        })
                    
                    return {
                        "property_issue_summary": {
                            "total_issues": len(property_issues),
                            "high_severity": high_count,
                            "medium_severity": medium_count,
                            "low_severity": low_count,
                            "summary_text": f"Found {len(property_issues)} issues across {len(area_obs)} areas. {high_count} high severity, {medium_count} medium, {low_count} low."
                        },
                        "area_wise_observations": area_obs if isinstance(area_obs, list) else [{"area": k, "observations": v} for k, v in area_obs.items()],
                        "probable_root_causes": [],
                        "severity_assessment": [
                            {
                                "issue": issue.get("issue", ""),
                                "severity": issue.get("severity", "medium"),
                                "reasoning": f"Based on inspection data from {issue.get('source', 'document')}"
                            }
                            for issue in property_issues
                        ],
                        "recommended_actions": recommended_actions,
                        "additional_notes": ["Report generated using rule-based extraction (no AI)"],
                        "missing_or_unclear": structured_data.get("missing_info", ["Not Available"])
                    }
            
            fallback = FallbackProcessor()
            print("  - Extracting information...")
            structured_data = fallback._fallback_extraction(data.get('texts', []), data.get('tables', []))
            print("  [OK] Information extracted")
            
            print("  - Synthesizing DDR structure...")
            ddr_data = fallback._fallback_synthesis(structured_data)
            ddr_data["_raw_structured"] = structured_data
            print("  [OK] DDR structure synthesized")
            
            area_obs = ddr_data.get("area_wise_observations", [])
            all_observations = []
            for area_group in area_obs:
                all_observations.extend(area_group.get("observations", []))
            
            image_matches = {}
            print("  [OK] Processing complete")
            
        except Exception as e:
            print(f"Error during rule-based processing: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            sys.exit(1)
    else:
        print("\nProcessing with AI...")
        try:
            ai_processor = AIProcessor(api_key=args.api_key, model=args.model)
            
            print("  - Extracting and structuring information...")
            structured_data = ai_processor.extract_and_structure(
                data.get('texts', []),
                data.get('tables', [])
            )
            print("  [OK] Information extracted")
            
            print("  - Synthesizing DDR structure...")
            ddr_data = ai_processor.synthesize_ddr(
                structured_data,
                images=data.get('images', [])
            )
            print("  [OK] DDR structure synthesized")
            
            print("  - Matching images to observations...")
            # Get observations for matching
            area_obs = ddr_data.get("area_wise_observations", [])
            all_observations = []
            for area_group in area_obs:
                all_observations.extend(area_group.get("observations", []))
            
            image_matches = ai_processor.match_images_to_observations(
                all_observations,
                data.get('images', [])
            )
            print("  [OK] Images matched")
            
        except ValueError as e:
            print(f"Warning: {e}", file=sys.stderr)
            print("Falling back to rule-based extraction...", file=sys.stderr)
            # Fallback to rule-based
            args.no_ai = True
            # Recursively call with no-ai flag (but limit recursion)
            import sys as sys_module
            if '--no-ai' not in sys_module.argv:
                sys_module.argv.append('--no-ai')
                return main([arg for arg in argv if arg != '--no-ai'] + ['--no-ai'])
            else:
                print("Error: Cannot proceed without AI and fallback also failed.", file=sys.stderr)
                sys.exit(1)
        except Exception as e:
            print(f"Warning: AI processing failed: {e}", file=sys.stderr)
            print("Falling back to rule-based extraction...", file=sys.stderr)
            # Try fallback
            try:
                from .extract import extract_observations
                observations = extract_observations(data.get('texts', []))
                # Create minimal DDR structure
                ddr_data = {
                    "property_issue_summary": {
                        "total_issues": len(observations),
                        "summary_text": f"Extracted {len(observations)} observations using fallback method."
                    },
                    "area_wise_observations": [],
                    "probable_root_causes": [],
                    "severity_assessment": [],
                    "recommended_actions": [],
                    "additional_notes": ["AI processing failed - using basic extraction"],
                    "missing_or_unclear": ["Not Available"]
                }
                image_matches = {}
            except Exception as e2:
                print(f"Error: Both AI and fallback failed: {e2}", file=sys.stderr)
                sys.exit(1)
    
    # Step 3: Generate markdown report
    print("\nGenerating report...")
    try:
        # Determine output directory
        if args.output_dir:
            output_dir = args.output_dir
            os.makedirs(output_dir, exist_ok=True)
        else:
            output_dir = os.path.dirname(os.path.abspath(args.out))
            if not output_dir:
                output_dir = os.getcwd()
            os.makedirs(output_dir, exist_ok=True)
        
        # Create images subdirectory
        images_dir = os.path.join(output_dir, "images")
        os.makedirs(images_dir, exist_ok=True)
        
        meta = {
            'title': args.title,
            'site': args.site,
            'date': None  # Will use current date
        }
        
        md = generate_markdown_report(
            ddr_data,
            images=data.get('images', []),
            image_matches=image_matches,
            output_dir=images_dir,
            report_file_path=args.out,
            meta=meta
        )
        
        # Write report
        with open(args.out, 'w', encoding='utf-8') as fh:
            fh.write(md)
        
        print(f"[OK] Report written to {args.out}")
        if data.get('images'):
            print(f"[OK] Images saved to {images_dir}")
        
    except Exception as e:
        print(f"Error during report generation: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    print("\n[OK] DDR Report generation complete!")
    print(f"\nOpen {args.out} to view the report.")


if __name__ == '__main__':
    main()
