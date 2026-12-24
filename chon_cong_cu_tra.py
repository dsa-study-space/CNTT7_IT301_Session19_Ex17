"""Ba cách tra mã vận đơn ở kho GHN (tuần tự, nhị phân, set) và báo cáo chi phí của từng cách."""

METHODS = ("tuần tự", "nhị phân", "tập hợp")


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def prepare(raw_codes):
    """Chuẩn hóa mã, bỏ mã rỗng và mã trùng; trả (list mã đã xếp tăng dần không trùng, số mã bị bỏ)."""
    seen = set()
    dropped = 0
    # Chuẩn hóa một lượt, đếm cả mã rỗng lẫn mã trùng vào dropped.
    for raw in raw_codes:
        code = normalize(raw)
        if not code or code in seen:
            dropped += 1
        else:
            seen.add(code)
    return sorted(seen), dropped


def linear_lookup(codes, code):
    """(True/False, số lần so sánh) khi tìm tuần tự code trong codes."""
    steps = 0
    for item in codes:
        steps += 1  # Đếm mỗi lần so sánh một mã.
        if item == code:
            return True, steps
    return False, steps


def binary_lookup(codes, code):
    """(True/False, số lần xét codes[mid]) khi tìm nhị phân code trong codes đã xếp tăng dần."""
    lo = 0
    hi = len(codes) - 1
    steps = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1  # Đếm mỗi lần xét codes[mid], kể cả lần tìm thấy.
        if codes[mid] == code:
            return True, steps
        if codes[mid] < code:
            lo = mid + 1
        else:
            hi = mid - 1
    return False, steps


def run_batch(raw_codes, queries, method):
    """Dòng báo cáo "<cách>: <k>/<q> mã có, <s> bước, bỏ <d> mã trùng hoặc rỗng"; cách sai trả thông báo."""
    method_norm = method.strip().lower()
    if method_norm not in METHODS:
        return f"Cách tra không hợp lệ: {method}"

    # Chuẩn bị dữ liệu một lần duy nhất cho cả lô tra cứu.
    codes, dropped = prepare(raw_codes)
    code_set = set(codes) if method_norm == "tập hợp" else None

    found = 0
    total_steps = 0
    for query in queries:
        code = normalize(query)
        if method_norm == "tuần tự":
            ok, steps = linear_lookup(codes, code)
        elif method_norm == "nhị phân":
            ok, steps = binary_lookup(codes, code)
        else:
            ok = code in code_set
            steps = 1  # Theo quy ước, mỗi lần tra set tính là 1 bước.
        if ok:
            found += 1
        total_steps += steps

    return f"{method_norm}: {found}/{len(queries)} mã có, {total_steps} bước, bỏ {dropped} mã trùng hoặc rỗng"


if __name__ == "__main__":
    raw = ["GH10088", "gh10021 ", "GH10230", "GH10047", "GH10088", "", "GH10160", "GH10052"]
    queries = ["GH10021", "GH10230", " gh10052", "GH10100"]
    for method in ["tuần tự", "Nhị phân", "tập hợp", "băm"]:
        print(run_batch(raw, queries, method))
    print(prepare(raw))
