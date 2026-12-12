"""Đo độ trễ hội thoại tự động (Bài nâng cao C).

Observer Pipecat ghi nhận thời điểm ``UserStoppedSpeakingFrame`` và ``BotStartedSpeakingFrame``
cho từng lượt, tính độ trễ (giây / ms) và ghi vào file transcript JSONL.
Module tách phần tính toán + đọc log thuần Python để CLI ``voice-agent latency`` và unit test
chạy nhanh mà không cần khởi tạo pipeline.
"""

from __future__ import annotations

import glob
import math
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from loguru import logger

from .transcript import TranscriptLogger, read_transcript


@dataclass(frozen=True)
class LatencyRecord:
    turn: int
    user_stopped_ts: float
    bot_started_ts: float
    latency_secs: float

    @property
    def latency_ms(self) -> float:
        return self.latency_secs * 1000.0


@dataclass(frozen=True)
class LatencySummary:
    count: int
    mean_secs: float
    p50_secs: float
    p90_secs: float
    min_secs: float
    max_secs: float


class TurnLatencyTracker:
    """Theo dõi chu kỳ UserStoppedSpeaking -> BotStartedSpeaking cho từng lượt nói."""

    def __init__(self, clock: Callable[[], float] = time.time):
        self._clock = clock
        self._user_stopped_ts: float | None = None
        self._turn = 0
        self.records: list[LatencyRecord] = []

    def on_user_started(self) -> None:
        """Người dùng bắt đầu nói lại trước khi bot phản hồi → huỷ mốc cũ."""
        self._user_stopped_ts = None

    def on_user_stopped(self, ts: float | None = None) -> float:
        now = self._clock() if ts is None else ts
        self._user_stopped_ts = now
        return now

    def on_bot_started(self, ts: float | None = None) -> LatencyRecord | None:
        """Trả về LatencyRecord nếu có lượt người dùng trước đó; bỏ qua lời chào ban đầu."""
        if self._user_stopped_ts is None:
            return None
        now = self._clock() if ts is None else ts
        latency_secs = max(0.0, now - self._user_stopped_ts)
        self._turn += 1
        record = LatencyRecord(
            turn=self._turn,
            user_stopped_ts=self._user_stopped_ts,
            bot_started_ts=now,
            latency_secs=latency_secs,
        )
        self._user_stopped_ts = None
        self.records.append(record)
        return record


def build_latency_observer(
    transcript: TranscriptLogger,
    *,
    clock: Callable[[], float] = time.time,
):
    """Tạo Pipecat BaseObserver ghi nhận độ trễ từng lượt vào transcript JSONL."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        InterruptionFrame,
        UserStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class TurnLatencyObserver(BaseObserver):
        def __init__(self) -> None:
            super().__init__(observe_every_push=False)
            self.tracker = TurnLatencyTracker(clock=clock)
            self._transcript = transcript

        async def on_push_frame(self, data: FramePushed) -> None:
            if not data.first_push:
                return
            frame = data.frame
            if isinstance(frame, (UserStartedSpeakingFrame, InterruptionFrame)):
                self.tracker.on_user_started()
            elif isinstance(frame, UserStoppedSpeakingFrame):
                self.tracker.on_user_stopped()
            elif isinstance(frame, BotStartedSpeakingFrame):
                record = self.tracker.on_bot_started()
                if record is not None:
                    self._transcript.write(
                        "latency",
                        f"turn {record.turn}: {record.latency_secs:.3f}s",
                        turn=record.turn,
                        user_stopped_ts=round(record.user_stopped_ts, 3),
                        bot_started_ts=round(record.bot_started_ts, 3),
                        latency_secs=round(record.latency_secs, 3),
                        latency_ms=round(record.latency_ms, 1),
                    )
                    logger.info(
                        "Latency turn {}: {:.3f}s ({:.0f}ms)",
                        record.turn,
                        record.latency_secs,
                        record.latency_ms,
                    )

    return TurnLatencyObserver()


def percentile(values: Sequence[float], p: float) -> float:
    """Tính phân vị thứ ``p`` (0..100) bằng nội suy tuyến tính chuẩn."""
    if not values:
        raise ValueError("Danh sách giá trị rỗng")
    if not 0.0 <= p <= 100.0:
        raise ValueError(f"Phân vị p={p} phải nằm trong [0, 100]")
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (p / 100.0) * (len(ordered) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return ordered[lo]
    weight = rank - lo
    return ordered[lo] * (1.0 - weight) + ordered[hi] * weight


def summarize_latencies(values: Sequence[float]) -> LatencySummary | None:
    if not values:
        return None
    ordered = sorted(values)
    return LatencySummary(
        count=len(ordered),
        mean_secs=sum(ordered) / len(ordered),
        p50_secs=percentile(ordered, 50.0),
        p90_secs=percentile(ordered, 90.0),
        min_secs=ordered[0],
        max_secs=ordered[-1],
    )


def expand_log_paths(patterns: Sequence[str]) -> list[Path]:
    """Mở rộng đường dẫn / wildcard (hỗ trợ cả PowerShell trên Windows không tự glob)."""
    seen: set[Path] = set()
    resolved: list[Path] = []
    for raw in patterns:
        matches = sorted(glob.glob(raw))
        candidates = [Path(m) for m in matches] if matches else [Path(raw)]
        for path in candidates:
            if path.is_file() and path not in seen:
                seen.add(path)
                resolved.append(path)
    return resolved


def load_latencies(paths: Sequence[Path]) -> list[float]:
    """Đọc tất cả giá trị ``latency_secs`` (hoặc ``latency_ms``) từ các file JSONL."""
    values: list[float] = []
    for path in paths:
        for row in read_transcript(path):
            if row.get("role") != "latency":
                continue
            if "latency_secs" in row:
                values.append(float(row["latency_secs"]))
            elif "latency_ms" in row:
                values.append(float(row["latency_ms"]) / 1000.0)
    return values
