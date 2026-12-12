"""Unit test cho bài nâng cao C: observer đo latency tự động và CLI ``voice-agent latency``."""

from __future__ import annotations

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import main as cli_main
from voice_agent.latency import (
    TurnLatencyTracker,
    build_latency_observer,
    expand_log_paths,
    load_latencies,
    percentile,
    summarize_latencies,
)
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_tracker_ignores_initial_greeting_and_measures_turns():
    times = iter([10.0, 11.25, 20.0, 21.8])
    tracker = TurnLatencyTracker(clock=lambda: next(times))

    # Lời chào ban đầu (chưa có lượt người dùng) không được tính là latency.
    assert tracker.on_bot_started(ts=1.0) is None

    tracker.on_user_stopped()  # 10.0
    rec1 = tracker.on_bot_started()  # 11.25
    assert rec1 is not None
    assert rec1.turn == 1
    assert rec1.latency_secs == pytest.approx(1.25)
    assert rec1.latency_ms == pytest.approx(1250.0)

    tracker.on_user_stopped()  # 20.0
    rec2 = tracker.on_bot_started()  # 21.8
    assert rec2 is not None
    assert rec2.turn == 2
    assert rec2.latency_secs == pytest.approx(1.8)


def test_tracker_resets_when_user_speaks_again_before_bot():
    tracker = TurnLatencyTracker()
    tracker.on_user_stopped(ts=10.0)
    tracker.on_user_started()
    assert tracker.on_bot_started(ts=11.0) is None

    tracker.on_user_stopped(ts=15.0)
    rec = tracker.on_bot_started(ts=16.4)
    assert rec is not None and rec.latency_secs == pytest.approx(1.4)


async def test_observer_records_latency_to_transcript_jsonl(tmp_path):
    timestamps = iter([100.0, 101.45, 200.0, 202.10])
    transcript = TranscriptLogger("sess01", log_dir=tmp_path)
    observer = build_latency_observer(transcript, clock=lambda: next(timestamps))
    assert observer.observe_every_push is False

    def push(frame, *, first_push: bool = True):
        return FramePushed(
            source=None,  # type: ignore[arg-type]
            destination=None,  # type: ignore[arg-type]
            frame=frame,
            direction=FrameDirection.DOWNSTREAM,
            timestamp=0,
            first_push=first_push,
        )

    # Greeting trước khi người dùng nói -> bỏ qua.
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))

    # Lượt 1 (bao gồm 1 hop trùng first_push=False phải bị bỏ qua).
    await observer.on_push_frame(push(UserStartedSpeakingFrame()))
    await observer.on_push_frame(push(UserStoppedSpeakingFrame()))
    await observer.on_push_frame(push(UserStoppedSpeakingFrame(), first_push=False))
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))

    # Lượt 2.
    await observer.on_push_frame(push(UserStoppedSpeakingFrame()))
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))

    rows = read_transcript(transcript.path)
    assert len(rows) == 2
    assert rows[0]["role"] == "latency"
    assert rows[0]["turn"] == 1
    assert rows[0]["latency_secs"] == pytest.approx(1.45)
    assert rows[1]["turn"] == 2
    assert rows[1]["latency_secs"] == pytest.approx(2.10)


def test_percentile_and_summary_math():
    values = [1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 3.0]
    summary = summarize_latencies(values)
    assert summary is not None
    assert summary.count == 10
    assert summary.mean_secs == pytest.approx(1.92)
    assert summary.min_secs == pytest.approx(1.0)
    assert summary.max_secs == pytest.approx(3.0)
    assert summary.p90_secs == pytest.approx(percentile(values, 90.0))
    assert summary.p90_secs == pytest.approx(2.64)
    assert summarize_latencies([]) is None


def test_cli_latency_supports_glob_and_prints_mean_and_p90(tmp_path, capsys):
    log1 = TranscriptLogger("a1", log_dir=tmp_path)
    log1.write("user", "điểm GPA tính sao")
    log1.write("latency", "turn 1: 1.500s", turn=1, latency_secs=1.5, latency_ms=1500.0)
    log1.write("latency", "turn 2: 2.000s", turn=2, latency_secs=2.0, latency_ms=2000.0)

    log2 = TranscriptLogger("b2", log_dir=tmp_path)
    log2.write("latency", "turn 1: 2.500s", turn=1, latency_secs=2.5, latency_ms=2500.0)

    pattern = str(tmp_path / "transcript-*.jsonl")
    assert len(expand_log_paths([pattern])) == 2
    assert load_latencies(expand_log_paths([pattern])) == [1.5, 2.0, 2.5]

    code = cli_main(["latency", pattern])
    out = capsys.readouterr().out
    assert code == 0
    assert "Số lượt đo  : 3" in out
    assert "Trung bình  : 2.000s" in out
    assert "p90         : 2.400s" in out


def test_cli_latency_returns_error_when_missing_or_empty(tmp_path):
    assert cli_main(["latency", str(tmp_path / "nope-*.jsonl")]) == 1
    empty = TranscriptLogger("empty", log_dir=tmp_path)
    empty.write("user", "chào bạn")
    assert cli_main(["latency", str(empty.path)]) == 1
