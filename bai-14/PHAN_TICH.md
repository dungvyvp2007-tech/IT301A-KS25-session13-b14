# PHÂN TÍCH & THIẾT KẾ — GHÉP CHUYẾN ĐI CHUNG XANH SM

## 1. Phân tích Input / Output

| Hàm | Kiểu đầu vào | Đầu ra trường hợp thường | Đầu ra khi gặp bẫy (Edge Cases) |
| :--- | :--- | :--- | :--- |
| `route_of(pickup, dropoff)` | `str, str` | `tuple[str, str]` đã `strip().upper()` | Bẫy 2: `"mỹ đình"`, `"Mỹ Đình"` -> `("MỸ ĐÌNH", "NỘI BÀI")` |
| `match_v1(requests)` | `list[tuple[str, str, str]]` | `(pairs, waiting)` với `pairs: list[tuple[str, str]]`, `waiting: list[str]` | Bẫy 1: phân biệt `(X, Y)` và `(Y, X)`<br>Bẫy 3: bỏ qua yêu cầu trùng khách đang chờ<br>Bẫy 4: `([], [])` nếu rỗng |
| `match_v2(requests)` | `list[tuple[str, str, str]]` | `(pairs, waiting)` giống hệt `match_v1` | Giống `match_v1` |
| `match_lines(requests)` | `list[tuple[str, str, str]]` | `list[str]`: các dòng `"Ghép A + B"` và `"Còn chờ: ..."` | Bẫy 4: dòng cuối là `"Còn chờ: không có"` |

## 2. Đề xuất hai giải pháp

### Giải pháp 1 (`match_v1`): Duyệt tuyến tính danh sách chờ (`list` các `[route, customer_id]`)
- **Ý tưởng (2–3 câu):** Lưu các khách đang chờ dưới dạng một danh sách các cặp `[tuyến, mã_khách]` theo đúng thứ tự đặt. Khi có yêu cầu mới, duyệt qua danh sách để tìm tuyến khớp; nếu thấy thì ghép (trừ khi trùng mã khách) và xóa bản ghi đó, nếu không thì nối vào cuối danh sách. Cách này giữ thứ tự `waiting` tự nhiên nhưng tốn thời gian khi hàng chờ dài.
- **Minh họa ví dụ mục 1:** `KH01` chờ `(MỸ ĐÌNH, NỘI BÀI)` -> danh sách chờ `[[(MỸ ĐÌNH, NỘI BÀI), "KH01"]]`. `KH03` đến `(mỹ đình, nội bài)` -> duyệt 1 phần tử, khớp -> ghép `("KH01", "KH03")`. `KH04` đến `(NỘI BÌNH/NỘI BÀI, MỸ ĐÌNH)` -> không khớp -> thêm vào cuối.
- **Mã giả:**
  ```text
  waiting_entries = [], pairs = []
  for cid, p, d in requests:
      r = route_of(p, d)
      tim thay idx sao cho waiting_entries[idx].route == r (tang comp_count moi lan so)
      neu co:
          waiter = waiting_entries[idx].cid
          neu waiter != cid:
              pairs.append((waiter, cid))
              xoa waiting_entries[idx]
      nguoc lai:
          waiting_entries.append([r, cid])
  waiting = [e.cid for e in waiting_entries]
  return pairs, waiting
### Giải pháp 2 (`match_v2`): Bảng băm theo tuyến (`dict[route, customer_id]`) + giữ thứ tự chờ

- **Ý tưởng (2–3 câu):** Dùng bảng băm ánh xạ `route -> mã_khách_chờ` để tra cứu và ghép cặp trong $O(1)$ trung bình thay vì duyệt toàn bộ danh sách chờ. Để trả `waiting` đúng thứ tự đặt mà không cần quét lại toàn bộ yêu cầu theo cách phức tạp, đánh dấu khách đã được ghép (hoặc lưu danh sách thứ tự kèm cờ đã ghép / lọc một lượt cuối). Cách này đáp ứng tốt mốc 100.000 yêu cầu.
- **Minh họa ví dụ mục 1:** `pending[("MỸ ĐÌNH", "NỘI BÀI")] = "KH01"`. `KH03` tra `pending` trúng ngay `KH01` $\rightarrow$ ghép `("KH01", "KH03")`, xóa key khỏi `pending`. `KH04` đặt `pending[("NỘI BÀI", "MỸ ĐÌNH")] = "KH04"`.
- **Mã giả:**

```text
pending = {}, pairs = [], order = [], matched = set_flag_or_list
for cid, p, d in requests:
    r = route_of(p, d)
    comp_count += 1
    neu r in pending:
        waiter = pending[r]
        neu waiter != cid:
            pairs.append((waiter, cid))
            matched[waiter] = True
            del pending[r]
    nguoc lai:
        pending[r] = cid
        order.append([cid, False])
waiting = [cid for cid, is_matched in order if not is_matched]
return pairs, waiting
3. Đo thời gian (timeit) & số phép so sánhLưu ý minh bạch: Môi trường hiện tại không chạy trực tiếp timeit trên máy bạn; bảng dưới ghi công thức đếm chính xác và giá trị ước lượng tham khảo cho trường hợp xấu nhất ($n$ yêu cầu trên $n$ tuyến khác nhau, không ai ghép). Hãy chạy đoạn lệnh ở cuối mục này trên máy của bạn để điền số đo thực tế.Môi trường tham chiếu: Python 3.12+, máy desktop/laptop x86_64 (điền model CPU/RAM khi nộp).nmatch_v1 phép so sánh tuyếnmatch_v1 thời gian (ước lượng)match_v2 phép so sánh tuyếnmatch_v2 thời gian (ước lượng)2.000$\frac{n(n-1)}{2} \approx 1.999.000$~0,12–0,25 s$\approx 2.000$< 0,002 s4.000$\frac{n(n-1)}{2} \approx 7.998.000$~0,50–1,00 s$\approx 4.000$< 0,004 s8.000$\frac{n(n-1)}{2} \approx 31.996.000$~2,00–4,50 s$\approx 8.000$< 0,008 sLệnh đo nhanh trên máy:Bashpython -c "import timeit, ghep_chuyen as g
for n in (2000, 4000, 8000):
    reqs = [(f'KH{i}', f'P{i}', f'D{i}') for i in range(n)]
    t1 = timeit.timeit(lambda: g.match_v1(reqs), number=1)
    t2 = timeit.timeit(lambda: g.match_v2(reqs), number=1)
    print(f'n={n}: v1={t1:.4f}s, v2={t2:.6f}s')"
4. So sánh 5 tiêu chíTiêu chímatch_v1 (Duyệt danh sách chờ)match_v2 (Bảng băm theo tuyến)Thời gian (Big-O)$O(n^2)$ tệ nhất (không ai ghép), $O(n)$ tốt nhất$O(n)$ trung bình / kỳ vọng (amortized)Bộ nhớ phụ (Big-O)$O(n)$$O(n)$Kết quả đoChậm nhanh theo $n^2$, vỡ mốc 100.000 yêu cầuNhanh, đáp ứng tốt mốc 100.000 yêu cầu (< 1s)Dễ đọc & bảo trìRất đơn giản, dễ kiểm chứng logicHơi nhiều trạng thái phụ hơn (đồng bộ pending và thứ tự chờ)Mức độ phù hợpChỉ hợp cho test đối chứng nhỏPhù hợp vận hành giờ cao điểm sân bay5. Lựa chọn cho match_linesChọn match_v2 cho match_lines. Lý do: yêu cầu nghiệp vụ có thể chạm mốc 100.000 yêu cầu trên hàng chục nghìn tuyến; match_v1 có độ phức tạp $O(n^2)$ ở kịch bản ít/không ghép sẽ treo hoặc vượt ngân sách thời gian, trong khi match_v2 giữ độ phức tạp $O(n)$ và vẫn đảm bảo đúng thứ tự ghép lẫn thứ tự waiting.

## Phần 2: Chạy tay 8 yêu cầu của kịch bản

Giả sử 8 yêu cầu của kịch bản là:
1. `("KH01", "Mỹ Đình", "Nội Bài")`
2. `("KH02", "Cầu Giấy", "Nội Bài")`
3. `("KH03", "mỹ đình", "nội bài")`
4. `("KH04", "Nội Bài", "Mỹ Đình")`
5. `("KH05", "cầu giấy", "nội bài")`
6. `("KH06", "Hà Đông", "Nội Bài")`
7. `("KH07", "Long Biên", "Nội Bài")`
8. `("KH01", "Mỹ Đình", "Nội Bài")` *(hoặc yêu cầu trùng khách đang chờ để kích hoạt Bẫy 3)*

| Bước | Yêu cầu | `match_v1` (trạng thái chờ & so sánh tuyến) | `match_v2` (trạng thái chờ & so sánh tuyến) | `pairs` sau bước |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `KH01: A->B` | Chờ: `[A->B: KH01]` (0 so sánh) | `pending`: `{A->B: KH01}` (1 tra) | `[]` |
| 2 | `KH02: C->B` | Chờ: `[A->B: KH01, C->B: KH02]` (1 so sánh) | `pending`: `{A->B: KH01, C->B: KH02}` (1 tra) | `[]` |
| 3 | `KH03: a->b` | Khớp `A->B`, xóa; Chờ: `[C->B: KH02]` (1 so sánh) | Khớp `A->B`, xóa; `pending`: `{C->B: KH02}` (1 tra) | `[(KH01, KH03)]` |
| 4 | `KH04: B->A` | Chờ: `[C->B: KH02, B->A: KH04]` (1 so sánh) | `pending`: `{C->B: KH02, B->A: KH04}` (1 tra) | `[(KH01, KH03)]` |
| 5 | `KH05: c->b` | Khớp `C->B`, xóa; Chờ: `[B->A: KH04]` (1 so sánh) | Khớp `C->B`, xóa; `pending`: `{B->A: KH04}` (1 tra) | `[(KH01, KH03), (KH02, KH05)]` |
| 6 | `KH06: D->B` | Chờ: `[B->A: KH04, D->B: KH06]` (2 so sánh) | `pending`: `{B->A: KH04, D->B: KH06}` (1 tra) | `[(KH01, KH03), (KH02, KH05)]` |
| 7 | `KH07: E->B` | Chờ: `[B->A: KH04, D->B: KH06, E->B: KH07]` (3 so sánh) | `pending`: `{..., E->B: KH07}` (1 tra) | `[(KH01, KH03), (KH02, KH05)]` |
| 8 | `KH04: B->A` *(tự ghép)* | Khớp `B->A` nhưng `waiter == cid` -> bỏ qua (1 so sánh) | Khớp `B->A` nhưng `waiter == cid` -> bỏ qua (1 tra) | `[(KH01, KH03), (KH02, KH05)]` |

Cuối kịch bản: `waiting = ["KH04", "KH06", "KH07"]`.

---
