"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt).

    Ý tưởng: Duyệt tuyến tính danh sách chờ các cặp [tuyến, mã_khách] để tìm người chờ
    cùng tuyến. Thời gian tệ nhất O(n^2) khi ít/không ghép, bộ nhớ phụ O(n).
    """
    pairs = []
    waiting_entries = []  # [route, customer_id] theo thứ tự đặt

    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        matched_index = -1

        for idx, (queued_route, _) in enumerate(waiting_entries):
            if queued_route == route:
                matched_index = idx
                break

        if matched_index != -1:
            waiter_id = waiting_entries[matched_index][1]
            if waiter_id == customer_id:
                # Bẫy 3: khách gửi lại yêu cầu trên tuyến mình đang chờ -> bỏ qua
                continue
            pairs.append((waiter_id, customer_id))
            del waiting_entries[matched_index]
        else:
            waiting_entries.append([route, customer_id])

    waiting = [customer_id for _, customer_id in waiting_entries]
    return pairs, waiting


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1.

    Ý tưởng: Dùng bảng băm ánh xạ route -> chỉ số trong danh sách chờ để ghép O(1)
    trung bình, kết hợp cờ đánh dấu trên danh sách thứ tự để giữ nguyên thứ tự
    waiting. Thời gian kỳ vọng O(n), bộ nhớ phụ O(n).
    """
    pairs = []
    pending_index_by_route = {}
    waiting_slots = []  # [customer_id, is_matched]

    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        slot_idx = pending_index_by_route.get(route)

        if slot_idx is not None:
            waiter_id = waiting_slots[slot_idx][0]
            if waiter_id == customer_id:
                # Bẫy 3: bỏ qua yêu cầu trùng khách đang chờ trên cùng tuyến
                continue
            pairs.append((waiter_id, customer_id))
            waiting_slots[slot_idx][1] = True
            del pending_index_by_route[route]
        else:
            slot_idx = len(waiting_slots)
            waiting_slots.append([customer_id, False])
            pending_index_by_route[route] = slot_idx

    waiting = [customer_id for customer_id, is_matched in waiting_slots if not is_matched]
    return pairs, waiting


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối.

    Ý tưởng: Gọi match_v2 (O(n) kỳ vọng) để lấy cặp ghép và danh sách còn chờ,
    sau đó định dạng thành các dòng thông báo.
    """
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {waiter} + {joiner}" for waiter, joiner in pairs]
    if waiting:
        lines.append(f"Còn chờ: {', '.join(waiting)}")
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
