from pathlib import Path

import build_latex_report as report


def test_cli_report_reuses_sql_only_when_it_matches_recorded_evidence(tmp_path, monkeypatch):
    evidence = tmp_path / 'evidence/dbms/cli_20261120'
    evidence.mkdir(parents=True)
    (evidence / 'img_04_q01.png').write_bytes(b'captured image')
    (evidence / 'img_04_q01.sql').write_text('SELECT 1;\n')
    output = tmp_path / 'report'
    sql = output / 'sql'
    sql.mkdir(parents=True)
    current = sql / 'Q-P12-01.sql'
    current.write_text('SELECT 1;\n')
    monkeypatch.setattr(report, 'ROOT', tmp_path)
    monkeypatch.setattr(report, 'OUT', output)

    report.prepare_cli_evidence()
    fragment = output / 'generated/cli_details.tex'
    assert 'sql/Q-P12-01.sql' in fragment.read_text()
    assert not (sql / 'cli_img_04_q01.sql').exists()

    # When the current query changes, the original evidence must remain intact.
    current.write_text('SELECT 2;\n')
    report.prepare_cli_evidence()
    assert 'sql/cli_img_04_q01.sql' in fragment.read_text()
    assert (sql / 'cli_img_04_q01.sql').read_text() == 'SELECT 1;\n'
