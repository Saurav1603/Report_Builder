import os
import tempfile
from src.report_builder.ingest import ingest
from src.report_builder.extract import extract_observations
from src.report_builder.generate import generate_markdown_report


def test_end_to_end_text(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("Observation: Panel A shows hot spot at 85°C. Minor discoloration.")

    data = ingest([str(sample)])
    assert 'texts' in data
    obs = extract_observations(data['texts'])
    assert len(obs) >= 1
    md = generate_markdown_report(obs, tables=None, images=None, meta={'title': 'Test', 'site': 'UnitTest Site'})
    assert 'Panel A' in md or 'Observation' in md
