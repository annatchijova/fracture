"""B-244: vigia/tools/mitre_clustering.py had a dict-literal key collision.

HYPOTHESIS_TO_MITRE used "H_EX_001" for both command_line_abuse (EXECUTION)
and bulk_data_exfiltration (EXFILTRATION). In a Python dict literal the
second occurrence silently wins, so the EXECUTION mapping to T1059 was
unreachable. Everywhere else in the codebase (vigia/inference/
abductive_intent_engine.py, vigia/action/vigia_mitigation_planner.py) this
exact collision was already resolved by renaming the exfiltration hypothesis
to H_XF_001 (historical P0C migration); this file had been missed.
"""

from vigia.tools.mitre_clustering import HYPOTHESIS_TO_MITRE, INTENT_CLUSTERS


def test_no_duplicate_hypothesis_keys_in_source():
    import ast
    import inspect

    import vigia.tools.mitre_clustering as module

    source = inspect.getsource(module)
    tree = ast.parse(source)

    for node in ast.walk(tree):
        if isinstance(node, ast.Dict) and len(node.keys) > 50:
            # HYPOTHESIS_TO_MITRE is the one large dict literal in this module.
            seen = set()
            dupes = set()
            for key_node in node.keys:
                if isinstance(key_node, ast.Constant) and isinstance(key_node.value, str):
                    if key_node.value in seen:
                        dupes.add(key_node.value)
                    seen.add(key_node.value)
            assert not dupes, f"duplicate hypothesis keys in dict literal: {dupes}"


def test_h_ex_001_maps_to_command_line_abuse_only():
    techniques = HYPOTHESIS_TO_MITRE["H_EX_001"]
    technique_ids = {t.technique_id for t in techniques}
    assert technique_ids == {"T1059"}, (
        "H_EX_001 must resolve to command_line_abuse (T1059) only; "
        f"got {technique_ids}"
    )


def test_h_xf_001_maps_to_bulk_data_exfiltration():
    techniques = HYPOTHESIS_TO_MITRE["H_XF_001"]
    technique_ids = {t.technique_id for t in techniques}
    assert technique_ids == {"T1030", "T1020"}, (
        "H_XF_001 must resolve to bulk_data_exfiltration (T1030, T1020); "
        f"got {technique_ids}"
    )


def test_exfiltration_cluster_references_renamed_hypothesis():
    hypotheses = INTENT_CLUSTERS["EXFILTRATION"].hypotheses
    assert "H_XF_001" in hypotheses
    assert "H_EX_001" not in hypotheses
