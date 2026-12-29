## Thay đổi

<!-- Người dùng hoặc người kia trong nhóm nhận được gì? -->

## Cách kiểm tra

<!-- Các bước bấm hoặc lệnh chạy lại được. -->

## Kết quả đo

<!-- Số trước và sau, tập dữ liệu, lệnh chạy. Ghi "Không đo" và lý do nếu không có. -->

## Trước khi merge

- [ ] `ruff check .`, `ruff format --check .`, `pytest -q` và build giao diện đều pass
- [ ] Có ảnh nếu đổi giao diện, chỉ dùng hợp đồng mẫu
- [ ] Đổi `types.py` thì đã đổi `contract.ts` và ghi quyết định trong `docs/architecture.md`
- [ ] Không có hợp đồng thật, khóa API, dataset hoặc weights
