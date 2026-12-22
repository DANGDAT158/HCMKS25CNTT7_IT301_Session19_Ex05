"""Hợp nhất nhật ký giao dịch vé từ hai máy chủ FUTA."""


def merge_logs(log_a, log_b):
    """Trộn hai nhật ký đã xếp theo thời điểm; cùng thời điểm thì A trước; bỏ mã trùng."""
    i = 0
    j = 0
    merged = []
    seen = set()
    dropped = 0

    # Trộn hai danh sách; dấu <= bảo đảm A được lấy trước khi cùng thời điểm.
    while i < len(log_a) and j < len(log_b):
        if log_a[i][0] <= log_b[j][0]:
            record = log_a[i]
            i += 1
        else:
            record = log_b[j]
            j += 1

        transaction_id = record[1]

        # Dùng set để phát hiện mã đã xuất hiện ở bất kỳ vị trí nào.
        if transaction_id in seen:
            dropped += 1
        else:
            merged.append(record)
            seen.add(transaction_id)

    # Phần còn lại của A vẫn phải được kiểm tra trùng.
    while i < len(log_a):
        record = log_a[i]
        transaction_id = record[1]

        if transaction_id in seen:
            dropped += 1
        else:
            merged.append(record)
            seen.add(transaction_id)

        i += 1

    # Phần còn lại của B vẫn phải được kiểm tra trùng.
    while j < len(log_b):
        record = log_b[j]
        transaction_id = record[1]

        if transaction_id in seen:
            dropped += 1
        else:
            merged.append(record)
            seen.add(transaction_id)

        j += 1

    return merged, dropped


def valid_tickets(log):
    """Duyệt nhật ký đã hợp nhất; trả vé còn hiệu lực và cảnh báo."""
    active = {}
    warnings = []

    for record in log:
        time, transaction_id, action, ticket_id = record

        if action == "bán":
            if ticket_id in active:
                warnings.append(
                    f"{time} {transaction_id}: vé {ticket_id} đã bán"
                )
            else:
                active[ticket_id] = True

        elif action == "hủy":
            if ticket_id in active:
                del active[ticket_id]
            else:
                warnings.append(
                    f"{time} {transaction_id}: hủy vé {ticket_id} chưa bán"
                )

        else:
            warnings.append(
                f"{time} {transaction_id}: loại giao dịch lạ {action}"
            )

    return list(active.keys()), warnings


def report(log_a, log_b):
    """Tạo các dòng báo cáo đối soát cuối ngày."""
    merged, dropped = merge_logs(log_a, log_b)
    active, warnings = valid_tickets(merged)

    result = [
        f"Giao dịch: {len(merged)} | "
        f"Bỏ trùng: {dropped} | "
        f"Vé còn hiệu lực: {len(active)}"
    ]

    for warning in warnings:
        result.append("Cảnh báo " + warning)

    return result


if __name__ == "__main__":
    log_a = [
        ("07:00:05", "G01", "bán", "V101"),
        ("07:00:09", "G02", "bán", "V102"),
        ("07:02:00", "G04", "hủy", "V101"),
        ("07:05:30", "G06", "hủy", "V109")
    ]

    log_b = [
        ("07:00:05", "G01", "bán", "V101"),
        ("07:00:09", "G03", "bán", "V103"),
        ("07:02:00", "G04", "hủy", "V101"),
        ("07:03:10", "G05", "bán", "V102"),
        ("07:07:00", "G07", "đổi", "V103")
    ]

    merged, dropped = merge_logs(log_a, log_b)

    print(
        "Thứ tự:",
        ", ".join(record[1] for record in merged),
        "| bỏ",
        dropped
    )

    print("\n".join(report(log_a, log_b)))
    print(report([], []))
