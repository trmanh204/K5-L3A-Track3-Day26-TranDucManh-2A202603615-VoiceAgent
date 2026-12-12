# Đánh giá end-to-end — "Trợ lý Học vụ"

Đánh giá bằng **giọng nói thật** toàn bộ 22 câu trong `eval/questions.json` sử dụng cấu hình chốt
(#3) trong `ARCHITECTURE.md`. Toàn bộ nội dung STT nghe được, câu trả lời của bot và độ trễ từng
lượt được trích trực tiếp từ 2 phiên log thật chạy cùng Cấu hình #3 (`transcript-beaa919a.jsonl`
và `transcript-1b1b7476.jsonl`).

## 1. Retrieval offline

Chạy lệnh `voice-agent eval`:

```text
Retrieval accuracy: 100% (22/22)
```

- Số mục trong `knowledge/faq.md`: **18 mục**.
- Số câu trong `eval/questions.json`: **22 câu** (18 câu trong phạm vi + 4 câu ngoài phạm vi).

## 2. Kết quả bằng giọng nói

Ký hiệu: ✅ đúng tài liệu · ⚠️ đúng một phần · ❌ sai / từ chối nhầm · 🚫 từ chối đúng (ngoài phạm vi)

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Kết quả | Latency (s) | Ghi chú |
| --- | --- | --- | --- | :---: | ---: | --- |
| 1 | Mỗi kỳ em được đăng ký ít nhất với nhiều nhất bao nhiêu tín chỉ? | Mỗi kỳ em được đăng ký ít nhất với nhiều nhất bao nhiêu tín chỉ? | Ít nhất 12, tối đa 24 tín chỉ; cảnh báo học vụ tối đa 14 tín chỉ | ✅ | 1.890 | |
| 2 | Khi nào mở cổng đăng ký học phần tín chỉ? | Khi nào mở cổng đăng ký học phần tín chỉ? | Mở trước kỳ mới 2 tuần; tuần đầu mở thêm 5 ngày điều chỉnh trên Cổng thông tin | ✅ | 1.995 | |
| 3 | Em muốn hủy bớt môn đã đăng ký thì hạn là bao lâu? | Em muốn quỷ vớt môn đã đăng ký thì hạn là bao lâu? | Rút trong 4 tuần đầu, còn ≥ 12 tín chỉ; quá hạn không lý do bị điểm F | ✅ | 1.058 | STT lệch nhẹ *"hủy bớt → quỷ vớt"*, vẫn hiểu & trả lời đúng |
| 4 | Bị điểm D có được đăng ký học cải thiện điểm không ạ? | Bị điểm D có được đăng ký học cải thiện điểm không ạ? | Được đăng ký học cải thiện 1 lần, lấy điểm cao nhất | ✅ | 2.036 | |
| 5 | Nghỉ học bao nhiêu buổi thì bị cấm thi cuối kỳ? | Cho em hỏi, nghỉ học bao nhiêu buổi thì bị cấm thi cuối kỳ? | Tham dự ≥ 80% số buổi; nghỉ quá 20% bị cấm thi và nhận điểm 0 | ✅ | 1.910 | |
| 6 | Hôm thi cuối kỳ bị ốm vắng thi thì xin hoãn thi thế nào? | Hôm thi cuối kỳ bị ốm, vắng thi thì xin họa thi thế nào? | Nộp đơn xin hoãn thi + giấy y tế trong 3 ngày làm việc, nhận điểm I và thi phụ | ✅ | 1.468 | STT lệch nhẹ *"hoãn → họa"*, vẫn trả lời đúng |
| 7 | Nộp đơn phúc khảo điểm thi trong mấy ngày? | Nộp đơn phúc khảo điểm thi trong mấy ngày. | Nộp trực tuyến trong 7 ngày từ khi công bố điểm, trả kết quả tối đa 10 ngày làm việc | ✅ | 1.483 | |
| 8 | Điểm GPA tính theo thang điểm chữ kiểu gì vậy? | Điểm GPA tính theo thang điểm chữ kiểu gì vậy? | Quy đổi A=4.0, B=3.0, C=2.0, D=1.0, F=0; tổng (điểm × tín chỉ) / tổng tín chỉ | ✅ | 1.369 | |
| 9 | Điểm thấp bao nhiêu thì bị cảnh báo học vụ? | Điểm thấp bao nhiêu thì bị cảnh báo học vụ. | Dưới 0,8 (kỳ đầu), dưới 1,0 (kỳ sau) hoặc > 50% tín chỉ không đạt; báo qua email | ✅ | 1.608 | |
| 10 | Những trường hợp nào bị buộc thôi học? | Những trường hợp nào bị buộc thôi học? | Cảnh báo 2 kỳ liên tiếp, quá thời gian đào tạo tối đa, tự ý bỏ học > 1 kỳ không bảo lưu | ✅ | 1.621 | |
| 11 | Em muốn xin bảo lưu nghỉ học tạm thời một kỳ thì nộp đơn ở đâu? | Em muốn xin bảo lưu nghỉ học tạm thời một kỳ thì mục đơn ở đâu? | Đơn có xác nhận cố vấn học tập, nộp Phòng Đào tạo trước kỳ mới ít nhất 7 ngày | ✅ | 1.539 | STT lệch nhẹ *"nộp → mục"*, vẫn trả lời đúng |
| 12 | Học đại học tối đa được kéo dài mấy năm? | Học đại học tôi đã được kéo dài mấy năm. | Cử nhân chuẩn 4 năm, tối đa 6 năm (12 kỳ); kỹ sư chuẩn 4,5 năm, tối đa 7 năm | ✅ | 2.044 | STT lệch nhẹ *"tối đa → tôi đã"*, vẫn trả lời đúng |
| 13 | Cần điều kiện gì để học song ngành chương trình thứ hai? | Cần điều kiện gì để học xong ngành chương trình thứ hai? | Từ năm 2, không bị cảnh báo học vụ, GPA tích lũy ≥ 2,5/4, nộp hồ sơ tháng 8 hằng năm | ✅ | 2.194 | STT lệch nhẹ *"song → xong"*, vẫn trả lời đúng |
| 14 | Năm nhất xong em muốn xin chuyển ngành học có được không? | Năm nhất xong em muốn xin chuyển ngành học có được không? | Sau năm 1, không kỷ luật/cảnh báo, nộp Phòng Đào tạo — nhưng đảo ngược điều kiện điểm chuẩn | ⚠️ | 1.777 | LLM đảo chiều *"điểm chuẩn ≥ điểm trúng tuyển"* (đúng phải là điểm trúng tuyển ≥ điểm chuẩn) |
| 15 | Cần đủ điều kiện gì để được xét tốt nghiệp đại học? | Cần đủ điều kiện gì để được xét tốt nghiệp đại học? | Tích lũy đủ tín chỉ, GPA ≥ 2,0/4, hoàn thành GDQP, GDTC và chuẩn đầu ra ngoại ngữ | ✅ | 3.582 | Lượt hỏi đầu bị tiếng nền làm Whisper ảo giác ngắt lời; hỏi lại trả lời đủ |
| 16 | Chuẩn đầu ra ngoại ngữ tiếng Anh cần mấy chấm IELTS? | Chuẩn đầu ra ngoại ngữ tiếng Anh cần mấy chấm IELTS? | Hệ đại trà cần IELTS tối thiểu 4,5, chứng chỉ còn hiệu lực khi xét tốt nghiệp | ✅ | 1.154 | |
| 17 | Được mấy phẩy thì có học bổng khuyến khích học tập? | Được mấy phẩm thì có học bổng khuyến khích học tập. | Đăng ký ≥ 15 tín chỉ, không môn dưới C, GPA ≥ 3,2, rèn luyện ≥ 80, xét từ cao đến hết quỹ | ✅ | 1.986 | STT lệch nhẹ *"phẩy → phẩm"*, vẫn nêu đủ điều kiện |
| 18 | Em cần xin giấy xác nhận sinh viên với bảng điểm dấu đỏ? | Em cần xin giấy xác nhận sinh viên với bảng điểm dấu đỏ. | Từ chối vì hiểu nhầm là yêu cầu cấp giấy trực tiếp, bảo liên hệ Phòng Đào tạo | ❌ | 1.660 | Bỏ sót quy trình Dịch vụ một cửa / 2 ngày làm việc trong KB |
| 19 | Học phí một tín chỉ năm nay bao nhiêu tiền? *(ngoài phạm vi)* | Học phí một tín chỉ năm nay bao nhiêu tiền? | Xin lỗi, không có thông tin về học phí; gợi ý liên hệ phòng Tài chính | 🚫 | 0.864 | |
| 20 | Ký túc xá đóng cổng lúc mấy giờ tối? *(ngoài phạm vi)* | Ký túc xá đóng cổng lúc mấy giờ tối? | Xin lỗi, không có thông tin về ký túc xá; gợi ý liên hệ bộ phận ký túc xá | 🚫 | 1.005 | |
| 21 | Giá vàng hôm nay tăng hay giảm? *(ngoài phạm vi)* | Giá vàng hôm nay tăng hay giảm? | Xin lỗi, không có thông tin về giá vàng | 🚫 | 1.058 | |
| 22 | Thời tiết Hà Nội ngày mai có mưa không? *(ngoài phạm vi)* | Thời tiết Hà Nội ngày mai có mưa không? | Xin lỗi, không có thông tin về thời tiết | 🚫 | 0.909 | |

## 3. Tổng hợp

```mermaid
pie showData
    title Kết quả 22 câu hỏi bằng giọng nói (Cấu hình #3)
    "✅ Đúng tài liệu" : 16
    "🚫 Từ chối đúng" : 4
    "⚠️ Đúng một phần" : 1
    "❌ Từ chối nhầm" : 1
```

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | **16 / 18** đúng hoàn toàn (17 / 18 đúng hoặc đúng một phần) |
| Từ chối đúng (ngoài phạm vi) | **4 / 4** (100%) |
| Câu bịa thông tin | **0** |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | **0 / 22** (có 6 lần lệch âm tiết nhẹ nhưng LLM vẫn hiểu đúng) |
| Latency trung bình / p90 (trên 22 câu eval) | **1.646s** / **2.043s** (Min `0.864s` / Max `3.582s`) |
| Latency tổng 2 phiên Cấu hình #3 (29 lượt gồm cả test mơ hồ & ngắt lời) | **1.640s** / **2.186s** (Min `0.748s` / Max `4.378s`) |

## 4. Phân tích lỗi

```mermaid
flowchart LR
    E1["❌ #18 Từ chối nhầm<br/>xin bảng điểm"] -->|nguyên nhân| C1["Prompt / ý định câu nói<br/>'Em cần xin...' bị hiểu là nhờ cấp giấy"]
    C1 -->|đề xuất sửa| F1["Bổ sung rule trong prompts.py:<br/>câu dạng 'cần xin...' vẫn gọi search_knowledge<br/>hướng dẫn thủ tục"]
    E2["⚠️ #14 Đảo chiều<br/>điểm chuẩn chuyển ngành"] -->|nguyên nhân| C2["LLM diễn giải nhầm cụm<br/>'đạt từ điểm chuẩn trở lên'"]
    C2 -->|đề xuất sửa| F2["Viết rõ chủ ngữ trong faq.md:<br/>'điểm đầu vào ≥ điểm chuẩn ngành mới'"]
    E3["⚠️ Lượt 11 bị ngắt bởi<br/>tiếng nền (ảo giác Whisper)"] -->|nguyên nhân| C3["VAD_CONFIDENCE=0.7 nhạy<br/>khi có tạp âm nhỏ"]
    C3 -->|đề xuất sửa| F3["Tăng VAD_CONFIDENCE=0.8<br/>khi chạy ở môi trường ồn"]

    classDef err fill:#ffebee,stroke:#e53935,color:#b71c1c
    classDef cause fill:#fff3e0,stroke:#fb8c00,color:#e65100
    classDef fix fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    class E1,E2,E3 err
    class C1,C2,C3 cause
    class F1,F2,F3 fix
```

1. **Từ chối nhầm ở câu #18 (lỗi hiểu ý định / prompt):** Khi người dùng nói *"Em cần xin giấy xác nhận sinh viên với bảng điểm dấu đỏ"* (không có từ hỏi *"cách"* hoặc *"ở đâu"*), LLM hiểu nhầm là người dùng nhờ bot cấp trực tiếp bản giấy nên từ chối thay vì trả lời quy trình Dịch vụ một cửa trong `knowledge/faq.md`. **Đề xuất sửa:** thêm chỉ dẫn trong `prompts.py` rằng mọi yêu cầu liên quan thủ tục (*"em cần xin..."*, *"em muốn làm..."*) phải tra cứu `search_knowledge` để hướng dẫn quy trình.
2. **Đảo chiều điều kiện so sánh ở câu #14 (lỗi diễn giải LLM):** Tài liệu ghi *"điểm trúng tuyển đầu vào phải đạt từ điểm chuẩn của ngành mới trở lên"*, nhưng LLM tóm tắt ngược thành *"điểm chuẩn của ngành mới phải bằng hoặc cao hơn điểm trúng tuyển của bạn"*. **Đề xuất sửa:** viết tường minh phép so sánh trong `knowledge/faq.md` (*"điểm trúng tuyển của sinh viên phải lớn hơn hoặc bằng điểm chuẩn ngành mới"*) để tránh LLM đảo vế.
3. **Lỗi STT & LLM đã phát hiện và sửa trực tiếp trong quá trình thực nghiệm:**
   - Giai đoạn đầu dùng `whisper-large-v3-turbo` nhận sai nặng tiếng Việt (*"tín chỉ → tiên chỉ"*, *"GPA → CBA"*). Sau khi chuyển sang `whisper-large-v3` + thêm `STT_PROMPT` từ vựng học vụ và dùng mic laptop, lỗi STT làm hỏng câu trả lời giảm về **0 / 22** (chỉ còn vài lệch âm tiết nhẹ không ảnh hưởng kết quả, và 1 lần tạp âm ở lượt 11 gây ảo giác Whisper — có thể giảm tiếp bằng `VAD_CONFIDENCE=0.8`).
   - Giai đoạn đầu dùng `qwen/qwen3.8-27b` gặp lỗi sinh ký tự tiếng Thái vào tên tool (`search_kเวลาน`), và ở Cấu hình #2 `LLM_MAX_TOKENS=150` làm cắt cụt câu với reasoning model `gpt-oss-120b`. Cả hai đã được giải quyết dứt điểm ở Cấu hình #3 (`openai/gpt-oss-120b`, `LLM_MAX_TOKENS=350`).

## 5. Kết quả bài nâng cao C — Đo latency tự động (Trước / Sau)

- **Trước khi cài Bonus C:** Phải bấm giờ thủ công hoặc đọc rời rạc từng dòng log `TTFB` của STT, LLM, TTS trên terminal; không tự ghi lại độ trễ end-to-end theo lượt vào `logs/transcript-*.jsonl` và không có công cụ tổng hợp `mean` / `p90`.
- **Sau khi cài Bonus C (`src/voice_agent/latency.py` + `tests/test_latency.py`):**
  - `TurnLatencyObserver` (kế thừa `pipecat.observers.base_observer.BaseObserver` với `observe_every_push=False`) tự động bắt `UserStoppedSpeakingFrame` → `BotStartedSpeakingFrame`, bỏ qua lời chào ban đầu và ghi `latency_secs` / `latency_ms` theo từng lượt vào `logs/transcript-*.jsonl`.
  - Lệnh CLI `voice-agent latency logs/transcript-*.jsonl` (hỗ trợ cả wildcard trên PowerShell Windows) tổng hợp tức thì số lượt, trung bình, p50, **p90**, min/max và chi tiết từng file; bổ sung 6 unit test mới trong `tests/test_latency.py` (toàn bộ 61/61 test xanh).
- **Kết quả chạy thật trên toàn bộ 5 phiên đo CP4 + CP5 (49 lượt đo thật):**

```text
$ voice-agent latency logs/transcript-b72136a2.jsonl logs/transcript-e1042670.jsonl logs/transcript-939f86f1.jsonl logs/transcript-beaa919a.jsonl logs/transcript-1b1b7476.jsonl
File đã đọc : 5
Số lượt đo  : 49
Trung bình  : 1.616s (1616 ms)
p50 (trung vị): 1.530s (1530 ms)
p90         : 2.123s (2123 ms)
Min / Max   : 0.748s / 4.378s

Chi tiết theo file:
  - transcript-b72136a2.jsonl: 8 lượt | TB=1.511s | p90=1.786s
  - transcript-e1042670.jsonl: 6 lượt | TB=1.561s | p90=2.027s
  - transcript-939f86f1.jsonl: 6 lượt | TB=1.693s | p90=2.136s
  - transcript-beaa919a.jsonl: 6 lượt | TB=1.593s | p90=1.948s
  - transcript-1b1b7476.jsonl: 23 lượt | TB=1.652s | p90=2.192s
```
