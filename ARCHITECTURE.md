# Voice Agent Architecture Record — "Trợ lý Học vụ"

Tài liệu ghi nhận kiến trúc, cấu hình chốt, kết quả tuning thực nghiệm và chính sách xử lý lỗi của
hệ thống Voice Agent hỏi đáp **Quy chế học vụ và Đào tạo sinh viên** (không chứa API key).

## 1. System overview

- **Domain:** Hỏi đáp Quy chế học vụ và Đào tạo sinh viên đại học chính quy.
- **Người dùng mục tiêu:** Sinh viên cần tra cứu nhanh quy định học vụ bằng giọng nói qua trình duyệt web (`http://localhost:7860/client`, WebRTC).
- **Phạm vi trả lời:** 18 chủ đề trong `knowledge/faq.md` (số tín chỉ tối thiểu/tối đa, thời gian đăng ký học phần, rút học phần, học lại/học cải thiện, chuyên cần và cấm thi, hoãn thi khi ốm, phúc khảo điểm, cách tính GPA và thang điểm chữ, cảnh báo học vụ, buộc thôi học, bảo lưu, thời gian đào tạo tối đa, học song ngành, chuyển ngành, điều kiện tốt nghiệp, chuẩn đầu ra ngoại ngữ, học bổng khuyến khích học tập, xin giấy xác nhận sinh viên và bảng điểm).
- **Ngoài phạm vi:** Học phí chi tiết (Phòng Tài chính - Kế toán), nội quy ký túc xá, kiến thức phổ thông (giá vàng, thời tiết…) → từ chối lịch sự, không bịa và gợi ý liên hệ bộ phận phụ trách.

```mermaid
flowchart LR
    U(["🧑 Sinh viên"]) -->|giọng nói| T1["SmallWebRTC"]
    T1 --> VAD["Silero VAD<br/>stop 0.6s"]
    VAD --> STT["Groq STT<br/>whisper-large-v3 · vi + STT_PROMPT"]
    STT --> LLM["Groq LLM<br/>openai/gpt-oss-120b · temp 0.2"]
    LLM <-->|search_knowledge| KB[("📚 knowledge/faq.md<br/>18 mục · top_k=2")]
    LLM --> TTS["Cartesia TTS<br/>sonic-3.6 · giọng Minh (vi)"]
    TTS --> T2["SmallWebRTC"] -->|giọng nói| U
    VAD -.->|"UserStoppedSpeakingFrame"| OBS["⏱️ TurnLatencyObserver<br/>(Bonus C)"]
    TTS -.->|"BotStartedSpeakingFrame"| OBS
    OBS -.-> LOG[("📝 logs/transcript-*.jsonl")]
    LLM -.-> LOG

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class T1,T2 io
    class VAD,STT,LLM,TTS,OBS ai
    class KB,LOG data
```

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| 🎙️ STT | Groq `whisper-large-v3` | `AGENT_LANGUAGE=vi`, `STT_PROMPT` (từ vựng học vụ) | Bản đầy đủ `whisper-large-v3` kèm `STT_PROMPT` nhận thanh điệu tiếng Việt và thuật ngữ (*tín chỉ, GPA, cấm thi, bảo lưu*) chính xác hơn hẳn `whisper-large-v3-turbo` |
| 🧠 LLM | Groq `openai/gpt-oss-120b` | `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=350` | Gọi tool `search_knowledge` ổn định (không sinh lỗi tên tool như `qwen/qwen3.8-27b`), tốc độ cao; `max_tokens=350` tránh cắt cụt câu khi model suy luận nội bộ |
| 🔊 TTS | Cartesia `sonic-3.6` (mặc định Pipecat 1.18) | Giọng nam tiếng Việt *Minh - Conversational Partner*, `AGENT_LANGUAGE=vi`, `TTS_SPEED=1.0` | Giọng tiếng Việt bản địa tự nhiên, streaming độ trễ thấp, có Free tier |
| ⏱️ VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Tránh cắt đôi câu khi ngập ngừng (gặp ở `0.2s`), đồng thời phản hồi gọn hơn `0.8s`; hỗ trợ ngắt lời tức thì khi dùng tai nghe |
| 📚 Knowledge base | `knowledge/faq.md` (18 mục quy chế học vụ) | `KB_TOP_K=2`, `KB_MIN_SCORE=0.2` | Tìm kiếm offline unigram + bigram có trọng số IDF, bỏ dấu tiếng Việt; đạt **100% (22/22)** trên `eval/questions.json`; `top_k=2` giúp prompt gọn hơn |
| 📊 Latency Observer (Bonus C) | `TurnLatencyObserver` (`src/voice_agent/latency.py`) | `observe_every_push=False`, CLI `voice-agent latency` | Tự động đo thời gian `UserStoppedSpeakingFrame` → `BotStartedSpeakingFrame` theo từng lượt, lưu vào JSONL và thống kê trung bình, p50, p90, min/max |

## 3. Grounding và an toàn

```mermaid
flowchart TD
    Q["Câu hỏi từ STT"] --> C{"Chào hỏi / cảm ơn /<br/>mơ hồ?"}
    C -->|chào hỏi| R1["Trả lời tự nhiên<br/>không gọi tool"]
    C -->|mơ hồ| R4["Hỏi lại 1 câu ngắn<br/>để làm rõ"]
    C -->|kiến thức| S["search_knowledge(query)"]
    S --> F{"found?"}
    F -->|true| R2["Trả lời ≤ 3 câu ngắn<br/>chỉ dựa vào results"]
    F -->|false| R3["Từ chối lịch sự + gợi ý<br/>liên hệ bộ phận phụ trách"]

    classDef ok fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef no fill:#ffebee,stroke:#e53935,color:#b71c1c
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    class R1,R2 ok
    class R3 no
    class C,F,R4 gate
```

- **Bắt buộc grounding (`src/voice_agent/prompts.py`):** System prompt yêu cầu mọi câu hỏi kiến thức đều phải gọi tool `search_knowledge` trước khi trả lời, chỉ sử dụng dữ liệu tool trả về, cấm bịa thông tin, cấm markdown/emoji/gạch đầu dòng và giới hạn ngắn gọn để phù hợp đọc thành tiếng.
- **Xử lý `found=false` (`src/voice_agent/tools.py`):** Khi điểm IDF nhỏ hơn `KB_MIN_SCORE=0.2`, tool trả về `{"found": false, "results": []}` (không trả ngữ cảnh nhiễu). Bot từ chối lịch sự và gợi ý hỏi chủ đề học vụ hoặc liên hệ bộ phận phù hợp (Phòng Tài chính, Ký túc xá…).
- **Bảo vệ dữ liệu & bí mật:** Toàn bộ API key đặt trong `.env` (được `.gitignore` bảo vệ và có `tests/test_release_safety.py` quét cả pattern `sk-`, `gsk_`, Deepgram). `TranscriptLogger` chỉ ghi văn bản hội thoại và số đo `latency_secs` vào `logs/` (không commit, không ghi âm thanh, không ghi key).

## 4. Thí nghiệm tuning

Đo độ trễ end-to-end tự động bằng `TurnLatencyObserver` (`UserStoppedSpeakingFrame` → `BotStartedSpeakingFrame`) và tổng hợp bằng lệnh `voice-agent latency`. Mỗi cấu hình đều hỏi **cùng 6 câu cố định** bằng giọng nói (5 câu trong phạm vi: tín chỉ, cấm thi, GPA, bảo lưu, học bổng + 1 câu ngoài phạm vi: học phí):

| # | Thay đổi so với baseline | Latency TB (s) | Latency p90 (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 0 | Baseline (`VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=300`, `LLM_TEMPERATURE=0.3`, `KB_TOP_K=3`) | 1.554 | 1.832 | 1 | 6/6 | Phản hồi nhanh nhất trên 6 câu chuẩn (tổng phiên 8 lượt: TB 1.511s), nhưng `VAD=0.2s` đã cắt đôi 1 câu ngập ngừng thành 2 lượt ở cuối phiên |
| 1 | `VAD_STOP_SECS=0.8` | 1.561 | 2.027 | 0 | 6/6 | Hết hoàn toàn lỗi cắt lời khi ngập ngừng, trả lời đủ 6/6 câu, p90 tăng nhẹ lên 2.027s |
| 2 | #1 + `LLM_MAX_TOKENS=150`, `LLM_TEMPERATURE=0.2`, `KB_TOP_K=2` | 1.693 | 2.136 | 0 | 5/6 | `max_tokens=150` quá thấp với reasoning model `gpt-oss-120b` → câu #5 bị hết token suy luận lần 1 và bị cắt cụt giữa câu ở lần hỏi lại |
| 3 | `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=350`, `LLM_TEMPERATURE=0.2`, `KB_TOP_K=2` | 1.593 | 1.948 | 0 | 6/6 | Khắc phục dứt điểm lỗi cắt cụt token, 0 lần cắt lời, 6/6 đúng, p90 (1.948s) tốt hơn cả #1 và #2 |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#5e35b1"}}}}%%
xychart-beta
    title "Latency trung bình và p90 theo cấu hình (giây, đo thật)"
    x-axis ["#0 baseline", "#1 VAD 0.8", "#2 max_tok 150", "#3 chốt"]
    y-axis "giây" 0 --> 2.5
    bar [1.554, 1.561, 1.693, 1.593]
    line [1.832, 2.027, 2.136, 1.948]
```

**Kết luận cấu hình chốt và trade-off:** Chốt **Cấu hình #3** (`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=350`, `LLM_TEMPERATURE=0.2`, `KB_TOP_K=2`). So với #0, đánh đổi chỉ `0.039s` độ trễ trung bình để loại bỏ hoàn toàn lỗi cắt đôi câu nói. So với #1 và #2, cấu hình #3 giữ **0 lần cắt lời**, đạt **6/6 chính xác**, giải quyết triệt để lỗi cạn token ở reasoning model và giảm `p90` xuống `1.948s`.

*(Ghi chú thêm quá trình gỡ lỗi trước CP4: đã phát hiện và loại bỏ 2 cấu hình lỗi — `llama-3.3-70b-versatile` trả HTTP 404 do Groq ngừng hỗ trợ, và `qwen/qwen3.8-27b` sinh ký tự tiếng Thái vào tên tool `'search_kเวลาน'` khi gọi function calling; đồng thời nâng STT từ `whisper-large-v3-turbo` lên `whisper-large-v3` + `STT_PROMPT` giúp cải thiện rõ rệt độ chính xác nhận dạng tiếng Việt.)*

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| ❓ Câu hỏi ngoài tài liệu | Từ chối lịch sự, không bịa, gợi ý liên hệ bộ phận phù hợp | ✅ 4/4 câu ngoài phạm vi trong eval (học phí, ký túc xá, giá vàng, thời tiết) đều từ chối chính xác |
| 🔇 STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn để làm rõ | ✅ Thử nói *"Cái đó bao nhiêu?"* → bot hỏi lại *"Bạn muốn hỏi về thông tin gì cụ thể? Vui lòng cho mình biết rõ hơn để mình hỗ trợ."* |
| ✋ Người dùng ngắt lời | Bật `ALLOW_INTERRUPTIONS=true` + đeo tai nghe: bot dừng ngay và xử lý câu mới | ✅ Kiểm tra thực tế trong log (`interrupted: true`): bot đang đọc câu tốt nghiệp thì dừng ngay khi người dùng chen *"Dừng lại, cho em hỏi giá vàng hôm nay"* và trả lời câu mới sau `0.989s` |
| 🔑 Provider lỗi 401/404/429 | `voice-agent check --online` kiểm tra key trước khi chạy; lỗi runtime được log rõ không làm crash server | ✅ Đã kiểm tra `voice-agent check --online` với key hợp lệ (`✓ cartesia`, `✓ groq`) và quan sát log xử lý lỗi HTTP 404 không crash pipeline |
| 💤 Người dùng im lặng lâu | Bot giữ trạng thái lắng nghe, không tự phát tiếng | ✅ Kiểm tra thực tế giữa các lượt hỏi đáp trong phiên WebRTC |

## 6. Reproducibility

- **Môi trường phần cứng & phần mềm:** Windows 11 64-bit, Python 3.12.8, `pipecat-ai` 1.18.0, CPU AMD 16 luồng, RAM 16 GB, GPU NVIDIA GeForce RTX 3050 Laptop (4 GB VRAM), kết nối Wi-Fi gia đình ổn định, đeo tai nghe + thu âm bằng mic laptop.
- **Cấu hình chốt (`.env`, không ghi key):**
  - `STT_PROVIDER=groq`, `STT_MODEL=whisper-large-v3`, `AGENT_LANGUAGE=vi`, kèm `STT_PROMPT` từ vựng học vụ.
  - `LLM_PROVIDER=groq`, `LLM_MODEL=openai/gpt-oss-120b`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=350`.
  - `TTS_PROVIDER=cartesia`, `TTS_MODEL=` (`sonic-3.6`), giọng *Minh* (`vi`), `TTS_SPEED=1.0`.
  - `KNOWLEDGE_PATH=knowledge/faq.md`, `KB_TOP_K=2`, `KB_MIN_SCORE=0.2`.
  - `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true`.
- **Lệnh tái lập:**
  - Kiểm tra chất lượng & unit test: `ruff check . && pytest -q`
  - Đánh giá retrieval offline: `voice-agent eval`
  - Kiểm tra cấu hình & key: `voice-agent check --online`
  - Chạy agent: `voice-agent run` (mở `http://localhost:7860/client`)
  - Thống kê latency từ transcript (Bonus C): `voice-agent latency logs/transcript-*.jsonl`
