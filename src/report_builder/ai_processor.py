"""
AI-powered extraction and synthesis module for DDR report generation.
Uses OpenAI API to intelligently extract, merge, and structure information.
"""
import os
import json
import sys
from typing import List, Dict, Any, Optional
from openai import OpenAI


class AIProcessor:
    """Handles AI-powered extraction and synthesis of inspection data."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize AI processor.
        
        Args:
            api_key: OpenAI API key. If None, reads from OPENAI_API_KEY env var.
            model: Model to use (default: gpt-4o-mini for cost efficiency)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def extract_and_structure(self, texts: List[Dict[str, str]], tables: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Extract structured information from raw text and tables.
        
        Returns structured data with:
        - property_issues: List of issues with locations
        - area_observations: Area-wise grouped observations
        - thermal_readings: Extracted thermal data
        - conflicts: Any conflicting information found
        - missing_info: Information that was expected but not found
        """
        # Combine all text sources
        combined_text = self._combine_texts(texts)
        table_summary = self._summarize_tables(tables) if tables else ""
        
        prompt = f"""You are an expert technical inspector analyzing inspection and thermal reports to generate a Detailed Diagnostic Report (DDR).

INSPECTION DATA:
{combined_text}

THERMAL DATA:
{table_summary}

Extract and structure the information into the following JSON format:
{{
    "property_issues": [
        {{
            "issue": "Brief description of the issue",
            "location": "Specific location/area",
            "severity": "high|medium|low",
            "source": "inspection|thermal|both"
        }}
    ],
    "area_observations": {{
        "Area Name 1": [
            {{
                "observation": "Detailed observation text",
                "thermal_data": "Temperature readings if available",
                "images_relevant": true/false,
                "severity": "high|medium|low"
            }}
        ]
    }},
    "thermal_readings": [
        {{
            "location": "Location name",
            "temperature": "Temperature value",
            "ambient": "Ambient temperature if available",
            "delta": "Temperature difference if available",
            "anomaly": true/false
        }}
    ],
    "probable_root_causes": [
        {{
            "issue": "Issue description",
            "root_cause": "Most likely root cause",
            "confidence": "high|medium|low"
        }}
    ],
    "conflicts": [
        "Description of any conflicting information found"
    ],
    "missing_info": [
        "Information that was expected but not found in the documents"
    ]
}}

IMPORTANT RULES:
1. Do NOT invent facts not present in the documents
2. If information conflicts, list it in "conflicts"
3. If information is missing, list it in "missing_info"
4. Use simple, client-friendly language
5. Avoid unnecessary technical jargon
6. Group observations by area/location
7. Mark severity based on: high (safety critical, urgent), medium (needs attention), low (minor/cosmetic)

Return ONLY valid JSON, no additional text."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical report analyst. Always return valid JSON only. Your response must be a valid JSON object."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            # Clean up any markdown code blocks if present
            result_text = result_text.strip()
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            structured_data = json.loads(result_text)
            return structured_data
            
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to parse AI response as JSON: {e}", file=sys.stderr)
            print(f"Response was: {result_text[:500]}...", file=sys.stderr)
            return self._fallback_extraction(texts, tables)
        except Exception as e:
            print(f"Warning: AI extraction failed: {e}", file=sys.stderr)
            # Fallback to basic extraction if AI fails
            return self._fallback_extraction(texts, tables)
    
    def synthesize_ddr(self, structured_data: Dict[str, Any], images: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Synthesize the final DDR structure with recommendations and assessments.
        
        Returns complete DDR data structure.
        """
        prompt = f"""Based on the extracted structured data, generate a complete Detailed Diagnostic Report (DDR).

EXTRACTED DATA:
{json.dumps(structured_data, indent=2)}

Generate the following sections in JSON format:
{{
    "property_issue_summary": {{
        "total_issues": number,
        "high_severity": number,
        "medium_severity": number,
        "low_severity": number,
        "summary_text": "Brief executive summary of all issues"
    }},
    "area_wise_observations": [
        {{
            "area": "Area name",
            "observations": [
                {{
                    "observation": "Detailed observation",
                    "thermal_data": "Temperature data if relevant",
                    "severity": "high|medium|low",
                    "image_relevant": true/false
                }}
            ]
        }}
    ],
    "probable_root_causes": [
        {{
            "issue": "Issue description",
            "root_cause": "Most likely root cause with reasoning",
            "confidence": "high|medium|low"
        }}
    ],
    "severity_assessment": [
        {{
            "issue": "Issue description",
            "severity": "high|medium|low",
            "reasoning": "Why this severity was assigned"
        }}
    ],
    "recommended_actions": [
        {{
            "priority": "urgent|high|medium|low",
            "action": "Specific recommended action",
            "issue": "Related issue",
            "timeline": "Suggested timeline if available"
        }}
    ],
    "additional_notes": [
        "Any additional relevant notes or context"
    ],
    "missing_or_unclear": [
        "Information that is missing or unclear - use 'Not Available' format"
    ]
}}

IMPORTANT:
- Use client-friendly language
- Be specific and actionable in recommendations
- Clearly state what information is missing
- Prioritize actions appropriately
- Return ONLY valid JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical report writer. Always return valid JSON only. Your response must be a valid JSON object."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            # Clean up any markdown code blocks if present
            result_text = result_text.strip()
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            ddr_data = json.loads(result_text)
            
            # Merge with original structured data for completeness
            ddr_data["_raw_structured"] = structured_data
            return ddr_data
            
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to parse AI synthesis response as JSON: {e}", file=sys.stderr)
            return self._fallback_synthesis(structured_data)
        except Exception as e:
            print(f"Warning: AI synthesis failed: {e}", file=sys.stderr)
            # Fallback synthesis
            return self._fallback_synthesis(structured_data)
    
    def match_images_to_observations(self, observations: List[Dict[str, Any]], images: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """
        Match images to relevant observations based on content analysis.
        Returns dict mapping observation IDs/keys to image paths.
        """
        if not images:
            return {}
        
        # Simple matching: analyze image filenames and observation locations
        matches = {}
        image_descriptions = [img.get("description", "") for img in images]
        
        for idx, obs in enumerate(observations):
            obs_key = f"obs_{idx}"
            location = obs.get("location", "").lower()
            observation_text = obs.get("observation", "").lower()
            
            matched_images = []
            for img in images:
                img_desc = img.get("description", "").lower()
                img_path = img.get("path", "").lower()
                
                # Simple keyword matching
                if any(keyword in img_desc or keyword in img_path for keyword in [location, "thermal", "hot", "temperature"] if keyword):
                    matched_images.append(img["path"])
            
            if matched_images:
                matches[obs_key] = matched_images
        
        return matches
    
    def _combine_texts(self, texts: List[Dict[str, str]]) -> str:
        """Combine all text sources into a single string."""
        combined = []
        for text_block in texts:
            path = text_block.get("path", "unknown")
            text = text_block.get("text", "")
            doc_type = text_block.get("type", "document")
            combined.append(f"[{doc_type.upper()} FROM: {os.path.basename(path)}]\n{text}\n")
        return "\n---\n".join(combined)
    
    def _summarize_tables(self, tables: List[Dict[str, Any]]) -> str:
        """Summarize table data into text format."""
        summaries = []
        for table in tables:
            path = table.get("path", "unknown")
            df = table.get("df")
            if df is not None and not df.empty:
                summaries.append(f"[TABLE FROM: {os.path.basename(path)}]\n{df.to_string()}\n")
        return "\n---\n".join(summaries)
    
    def _fallback_extraction(self, texts: List[Dict[str, str]], tables: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Fallback extraction when AI is unavailable - uses rule-based extraction."""
        try:
            from .extract import extract_observations
            observations = extract_observations(texts)
            
            # Convert to structured format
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
            
            # Convert area_observations to list format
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
                "missing_info": ["AI extraction unavailable - using rule-based fallback"]
            }
        except Exception:
            return {
                "property_issues": [],
                "area_observations": [],
                "thermal_readings": [],
                "probable_root_causes": [],
                "conflicts": [],
                "missing_info": ["Extraction failed - no data available"]
            }
    
    def _fallback_synthesis(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback synthesis when AI is unavailable."""
        property_issues = structured_data.get("property_issues", [])
        area_obs = structured_data.get("area_observations", [])
        
        # Count severities
        high_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "high")
        medium_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "medium")
        low_count = sum(1 for issue in property_issues if issue.get("severity", "").lower() == "low")
        
        # Generate basic recommendations
        recommended_actions = []
        for issue in property_issues[:5]:  # Limit to top 5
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
            "additional_notes": ["Report generated using fallback mode - AI processing was unavailable"],
            "missing_or_unclear": structured_data.get("missing_info", ["Not Available"])
        }
