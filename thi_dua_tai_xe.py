"""Bảng thi đua tài xế FUTA: xếp nhiều tiêu chí bằng sorted, key và tính ổn định."""

RULES = ("thi đua", "danh bạ")


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def valid_drivers(drivers):
    """Trả (list tài xế hợp lệ, list thông báo bỏ qua); điểm phải từ 0 đến 5, số chuyến không âm."""
    good = []
    skipped = []
    for driver in drivers:
        code, _name, trips, score = driver
        # Kiểm tra điểm trước, số chuyến sau theo đúng yêu cầu nghiệp vụ
        if not (0 <= score <= 5):
            skipped.append(f"Bỏ qua {code}: điểm {score}")
        elif trips < 0:
            skipped.append(f"Bỏ qua {code}: số chuyến {trips}")
        else:
            good.append(driver)
    return good, skipped


def _sort_drivers(drivers, norm_rule):
    """Hàm hỗ trợ sắp xếp danh sách tài xế mà không làm thay đổi list gốc."""
    if norm_rule == "thi đua":
        # Điểm giảm (-d[3]), cùng điểm thì số chuyến giảm (-d[2]), cùng nữa thì mã tăng (d[0])
        return sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
    # Quy tắc "danh bạ": dùng tính ổn định của Timsort qua 2 lượt
    # Lượt 1: tiêu chí phụ — mã tăng dần
    by_code = sorted(drivers, key=lambda d: d[0])
    # Lượt 2: tiêu chí chính — tên giảm dần (giữ nguyên mã tăng dần khi cùng tên)
    return sorted(by_code, key=lambda d: d[1], reverse=True)


def rank_drivers(drivers, rule):
    """List mã tài xế theo quy tắc; quy tắc sai trả thông báo "Quy tắc không hợp lệ: ..."."""
    norm_rule = normalize(rule)
    if norm_rule not in RULES:
        return f"Quy tắc không hợp lệ: {norm_rule}"
    ranked = _sort_drivers(drivers, norm_rule)
    return [d[0] for d in ranked]


def board(drivers, rule, k):
    """Bảng k dòng "1. TX098 Hưng 4.9 điểm, 61 chuyến" sau khi bỏ bản ghi lỗi, rồi các dòng "Bỏ qua ..."."""
    norm_rule = normalize(rule)
    if norm_rule not in RULES:
        return [f"Quy tắc không hợp lệ: {norm_rule}"]

    good, skipped = valid_drivers(drivers)
    ranked = _sort_drivers(good, norm_rule)
    top = ranked[:k] if k > 0 else []

    lines = [
        f"{idx}. {code} {name} {score} điểm, {trips} chuyến"
        for idx, (code, name, trips, score) in enumerate(top, start=1)
    ]
    return lines + skipped


if __name__ == "__main__":
    drivers = [("TX204", "Minh", 52, 4.8), ("TX117", "Khang", 61, 4.9), ("TX309", "Long", 48, 4.8),
               ("TX150", "Minh", 52, 4.8), ("TX221", "Tâm", 40, 4.6), ("TX098", "Hưng", 61, 4.9),
               ("TX999", "Phúc", 30, 5.5)]
    print("\n".join(board(drivers, "Thi đua", 4)))
    print("Danh bạ:", rank_drivers(valid_drivers(drivers)[0], " danh bạ "))
    print(board(drivers, "doanh thu", 3))
    print(len(board(drivers, "thi đua", 0)), len(board(drivers, "thi đua", 99)))
