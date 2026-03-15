"""
Generate DDR (Detailed Diagnostic Report) in Markdown format.
"""
import os
import shutil
from typing import List, Dict, Any
import datetime


def generate_markdown_report(
    ddr_data: Dict[str, Any],
    images: List[Dict[str, Any]] = None,
    image_matches: Dict[str, List[str]] = None,
    output_dir: str = None,
    report_file_path: str = None,
    meta: Dict[str, str] = None
) -> str:
    """
    Generate a complete DDR report in Markdown format.
    
    Args:
        ddr_data: Complete DDR data structure from AI processor
        images: List of image metadata
        image_matches: Dict mapping observations to image paths
        output_dir: Directory to copy images to (for relative paths in report)
        meta: Metadata (title, site, date)
    
    Returns:
        Markdown string of the complete DDR report
    """
    meta = meta or {}
    lines = []
    
    # Header
    title = meta.get('title', 'Detailed Diagnostic Report (DDR)')
    site = meta.get('site', 'Unknown Site')
    date = meta.get('date', datetime.date.today().isoformat())
    
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"**Site:** {site}  ")
    lines.append(f"**Date:** {date}  ")
    lines.append(f"**Report Generated:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # 1. Property Issue Summary
    lines.append("## 1. Property Issue Summary")
    lines.append("")
    issue_summary = ddr_data.get("property_issue_summary", {})
    
    if issue_summary:
        total = issue_summary.get("total_issues", 0)
        high = issue_summary.get("high_severity", 0)
        medium = issue_summary.get("medium_severity", 0)
        low = issue_summary.get("low_severity", 0)
        
        lines.append(f"**Total Issues Identified:** {total}")
        lines.append("")
        lines.append("| Severity | Count |")
        lines.append("|----------|-------|")
        lines.append(f"| High | {high} |")
        lines.append(f"| Medium | {medium} |")
        lines.append(f"| Low | {low} |")
        lines.append("")
        
        summary_text = issue_summary.get("summary_text", "")
        if summary_text:
            lines.append(f"**Summary:** {summary_text}")
            lines.append("")
    else:
        lines.append("No issues identified in the inspection documents.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 2. Area-wise Observations
    lines.append("## 2. Area-wise Observations")
    lines.append("")
    
    area_observations = ddr_data.get("area_wise_observations", [])
    
    if area_observations:
        for area_group in area_observations:
            area_name = area_group.get("area", "Unspecified Area")
            observations = area_group.get("observations", [])
            
            lines.append(f"### {area_name}")
            lines.append("")
            
            if observations:
                for idx, obs in enumerate(observations, 1):
                    obs_text = obs.get("observation", "")
                    thermal_data = obs.get("thermal_data", "")
                    severity = obs.get("severity", "unknown")
                    image_relevant = obs.get("image_relevant", False)
                    
                    lines.append(f"**Observation {idx}** (Severity: {severity.upper()})")
                    lines.append("")
                    lines.append(f"{obs_text}")
                    lines.append("")
                    
                    if thermal_data:
                        lines.append(f"*Thermal Data:* {thermal_data}")
                        lines.append("")
                    
                    # Add relevant images
                    if image_relevant and image_matches:
                        obs_key = f"obs_{idx-1}"
                        matched_images = image_matches.get(obs_key, [])
                        if not matched_images and idx == 1:
                            # Try to match by area name
                            for img in (images or []):
                                img_desc = img.get("description", "").lower()
                                if area_name.lower() in img_desc or any(keyword in img_desc for keyword in ["thermal", "hot", "temperature"]):
                                    matched_images.append(img.get("path"))
                        
                        if matched_images:
                            lines.append("**Supporting Images:**")
                            lines.append("")
                            for img_path in matched_images[:3]:  # Limit to 3 images per observation
                                if output_dir and os.path.exists(img_path):
                                    # Copy image to output directory
                                    img_filename = os.path.basename(img_path)
                                    output_img_path = os.path.join(output_dir, img_filename)
                                    if not os.path.exists(output_img_path):
                                        shutil.copy2(img_path, output_img_path)
                                    # Use relative path from report file to images directory
                                    if report_file_path:
                                        report_dir = os.path.dirname(os.path.abspath(report_file_path))
                                        rel_path = os.path.relpath(output_img_path, report_dir)
                                        # Normalize path separators for markdown
                                        rel_path = rel_path.replace("\\", "/")
                                    elif os.path.basename(output_dir) == "images":
                                        rel_path = f"images/{img_filename}"
                                    else:
                                        rel_path = img_filename
                                    lines.append(f"![Image]({rel_path})")
                                    lines.append("")
                                else:
                                    lines.append(f"*Image: {os.path.basename(img_path)}*")
                                    lines.append("")
                    elif image_relevant:
                        lines.append("*Image Not Available*")
                        lines.append("")
                    
                    lines.append("")
            else:
                lines.append("No specific observations recorded for this area.")
                lines.append("")
            
            lines.append("")
    else:
        lines.append("No area-wise observations were extracted from the documents.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 3. Probable Root Cause
    lines.append("## 3. Probable Root Cause")
    lines.append("")
    
    root_causes = ddr_data.get("probable_root_causes", [])
    
    if root_causes:
        for idx, rc in enumerate(root_causes, 1):
            issue = rc.get("issue", "")
            root_cause = rc.get("root_cause", "")
            confidence = rc.get("confidence", "unknown")
            
            lines.append(f"**{idx}. {issue}**")
            lines.append("")
            lines.append(f"*Root Cause:* {root_cause}")
            lines.append("")
            lines.append(f"*Confidence Level:* {confidence.upper()}")
            lines.append("")
    else:
        lines.append("Root cause analysis not available from the provided documents.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 4. Severity Assessment
    lines.append("## 4. Severity Assessment")
    lines.append("")
    
    severity_assessments = ddr_data.get("severity_assessment", [])
    
    if severity_assessments:
        lines.append("| Issue | Severity | Reasoning |")
        lines.append("|-------|----------|-----------|")
        
        for assessment in severity_assessments:
            issue = assessment.get("issue", "")
            severity = assessment.get("severity", "unknown")
            reasoning = assessment.get("reasoning", "")
            
            # Escape pipe characters in markdown table
            issue = issue.replace("|", "\\|")
            reasoning = reasoning.replace("|", "\\|")
            
            lines.append(f"| {issue} | {severity.upper()} | {reasoning} |")
        
        lines.append("")
    else:
        lines.append("Severity assessment not available.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 5. Recommended Actions
    lines.append("## 5. Recommended Actions")
    lines.append("")
    
    recommended_actions = ddr_data.get("recommended_actions", [])
    
    if recommended_actions:
        # Sort by priority
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        sorted_actions = sorted(
            recommended_actions,
            key=lambda x: priority_order.get(x.get("priority", "low").lower(), 99)
        )
        
        for idx, action in enumerate(sorted_actions, 1):
            priority = action.get("priority", "medium").upper()
            action_text = action.get("action", "")
            issue = action.get("issue", "")
            timeline = action.get("timeline", "")
            
            lines.append(f"**{idx}. Priority: {priority}**")
            lines.append("")
            if issue:
                lines.append(f"*Related Issue:* {issue}")
                lines.append("")
            lines.append(f"{action_text}")
            lines.append("")
            if timeline:
                lines.append(f"*Suggested Timeline:* {timeline}")
                lines.append("")
            lines.append("")
    else:
        lines.append("No specific recommendations available from the provided documents.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 6. Additional Notes
    lines.append("## 6. Additional Notes")
    lines.append("")
    
    additional_notes = ddr_data.get("additional_notes", [])
    
    if additional_notes:
        for note in additional_notes:
            lines.append(f"- {note}")
        lines.append("")
    else:
        lines.append("No additional notes.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # 7. Missing or Unclear Information
    lines.append("## 7. Missing or Unclear Information")
    lines.append("")
    
    missing_info = ddr_data.get("missing_or_unclear", [])
    conflicts = ddr_data.get("_raw_structured", {}).get("conflicts", [])
    
    if missing_info:
        lines.append("The following information was expected but not found in the provided documents:")
        lines.append("")
        for info in missing_info:
            lines.append(f"- {info}")
        lines.append("")
    
    if conflicts:
        lines.append("**Conflicting Information Detected:**")
        lines.append("")
        for conflict in conflicts:
            lines.append(f"- {conflict}")
        lines.append("")
    
    if not missing_info and not conflicts:
        lines.append("All expected information appears to be present in the provided documents.")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    lines.append("*This report was generated automatically from inspection and thermal documents.*")
    lines.append(f"*Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
    
    return "\n".join(lines)
