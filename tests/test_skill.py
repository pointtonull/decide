"""The skill's rules must survive a compaction (ADR 0029; ADR 0007 decision 28).

After a compaction Claude Code re-attaches only the first 5,000 tokens of an invoked skill and cuts the rest. `SKILL.md`
measures 3.05 to 3.07 bytes a token (ADR 0029, ADR 0007 decision 28), so 5,000 tokens are about 15,250 bytes. Everything
a decision cannot do without ends with "Ending", which must end under the limit below (5% under that figure); "Screen
details" comes last because losing it costs least. When this fails, move text after "Screen details", or cut it; measure
again before raising the limit."""

from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "decide-together" / "SKILL.md"
LIMIT_BYTES = 14_500
DETAILS = b"\n## Screen details\n"


def test_stopping_and_ending_end_inside_what_a_compaction_keeps():
    data = SKILL.read_bytes()
    assert data.count(DETAILS) == 1
    end = data.index(DETAILS)
    assert end <= LIMIT_BYTES, f"'Ending' ends at byte {end}, over {LIMIT_BYTES}: move text after 'Screen details'"


def test_stopping_and_ending_come_just_before_screen_details():
    headings = [line for line in SKILL.read_text().splitlines() if line.startswith("## ")]
    assert headings[-3:] == ["## Stopping", "## Ending: write the decision down", "## Screen details"]
