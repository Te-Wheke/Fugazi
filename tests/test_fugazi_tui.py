from __future__ import annotations

from dataclasses import replace

from rich.console import Console

from fugazi.capture.session_recorder import SessionRecorder
from fugazi.evidence import EvidenceStore
from fugazi.models import BLEObservation, DeviceProfile, Finding, FindingSeverity, TargetType
from fugazi.report.report_builder import build_case_report
from fugazi_tui.adapters.report_adapter import ReportAdapter
from fugazi_tui.adapters.session_adapter import SessionAdapter
from fugazi_tui.app import FugaziTuiApp, main as app_main
from fugazi_tui.panels import render_evidence, render_findings, render_footer, render_header, render_metrics, render_target
from fugazi_tui.state import EvidenceSummary, MetricSummary, TargetSummary, TuiState
import fugazi_tui.__main__ as legacy_tui_main


def _render_text(renderable) -> str:
    console = Console(width=100, record=True)
    console.print(renderable)
    return console.export_text()


def test_panels_render_empty_state():
    state = TuiState.empty()
    assert "No session data" in _render_text(render_header(state))
    assert "No session data" in _render_text(render_target(state))
    assert "Observations" in _render_text(render_metrics(state))
    assert "No findings" in _render_text(render_findings(state))
    assert "No evidence" in _render_text(render_evidence(state))
    assert "scan" in _render_text(render_footer(state))


def test_session_adapter_and_app_state_transition(tmp_path):
    store = EvidenceStore(tmp_path / "evidence")
    recorder = SessionRecorder(profile=DeviceProfile(name="Ninebot F2", family="ninebot", target_type=TargetType.MICROMOBILITY_DEVICE), evidence_store=store)
    observation = BLEObservation(
        session_id=recorder.session.session_id,
        kind="advert",
        timestamp_ns=1,
        address="AA:BB:CC:DD:EE:FF",
        payload=b"\x01\x02\x03",
        advert_data={"local_name": "Ninebot F2"},
        metadata={"source": "fixture"},
        target_type=TargetType.MICROMOBILITY_DEVICE,
        profile_name="Ninebot F2",
    )
    recorder.record_observation(observation)
    finding = Finding(
        finding_id="finding-1",
        surface="advert",
        category="linkability",
        target_type=TargetType.MICROMOBILITY_DEVICE,
        severity=FindingSeverity.medium,
        confidence=0.9,
        summary="Stable identifier observed",
        remediation="Correlate across sessions.",
        evidence_refs=("ref-1",),
    )
    store.append_finding(finding)

    session_adapter = SessionAdapter(recorder=recorder, evidence_store=store, findings_source=lambda: (finding,))
    state = session_adapter.load_state()

    assert state.target.profile_name == "Ninebot F2"
    assert state.metrics.findings == 1
    assert state.evidence
    assert state.findings[0].summary == "Stable identifier observed"

    app = FugaziTuiApp(session_adapter=session_adapter, report_adapter=ReportAdapter())
    app.state = state
    app._apply_state()
    assert app.state.target.session_id == recorder.session.session_id
    store.close()


def test_report_adapter_builds_report_from_findings():
    finding = Finding(
        finding_id="finding-2",
        surface="nus",
        category="state_disclosure",
        target_type=TargetType.MICROMOBILITY_DEVICE,
        severity=FindingSeverity.high,
        confidence=0.8,
        summary="State telemetry exposed",
        remediation="Use passive analysis only.",
        evidence_refs=("ref-2",),
    )
    report = ReportAdapter().load_report((finding,))
    assert report is not None
    assert report.title == "Fugazi"
    assert report.findings[0].id == "finding-2"


def test_legacy_fugazi_tui_module_reexports_main():
    assert legacy_tui_main.main is app_main
