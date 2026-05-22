# UI Review Report - vite-app

**Ngày review:** 2026-05-07
**Branch:** feature/footer-i18n

## Tổng quan

- **Stack:** React 19 + TypeScript + Vite 7 + Tailwind CSS v4 + shadcn/ui (radix-nova)
- **i18n:** i18next (vi/en), 17 namespace cho cả hai ngôn ngữ
- **Theme:** Dark/light/system support

---

## 1. i18n - Các chuỗi chưa được dịch (Cao)

### Dashboard - Chuỗi cố định tiếng Việt

- `dashboard-date-range.ts:20-25` — Toàn bộ 6 label date range hardcode tiếng Việt (`"Hôm nay"`, `"Hôm qua"`, `"7 ngày gần đây"`, `"14 ngày gần đây"`, `"Tháng này"`, `"Tháng trước"`), không đi qua `t()`

### Dashboard - Chuỗi cố định tiếng Anh

- `dashboard-conversion-funnel-panel.tsx:15-23` — 7 label funnel stage hardcode tiếng Anh (`"Lead created"`, `"Contact collected"`, `"Chat interacted"`, `"Interest detected"`, `"Hot lead"`, `"Assigned"`, `"Contacted+"`)
- `dashboard-conversation-stats-panel.tsx:94-99` — Channel labels hardcode (`WEB`, `ZALO`, `FACEBOOK`, `TELEGRAM`)

### Staff - Role labels

- `staff-table.tsx:221` — `staff.role === "ADMIN" ? "Admin" : "Counselor"` hardcode
- `staff-form-dialog.tsx:216-217` — `<SelectItem>` label "Admin"/"Counselor" hardcode
- `staff-toolbar.tsx:61-62` — Tương tự

### Major type labels

- `major-type.tsx:54-58` — `"Undergraduate"`, `"Graduate"`, `"Certificate"` hardcode trong type file, không dùng i18n

### Scholarship type labels

- `scholarship-page.tsx:17-22` — `"Học bổng theo thành tích"`, `"Học bổng theo nhu cầu"`, `"Học bổng tài năng"`, `"Học bổng đặc biệt"` hardcode tiếng Việt

---

## 2. Accessibility - Vấn đề truy cập (Trung bình)

### Nút chỉ icon thiếu `aria-label`

- `header.tsx:74` — Avatar card link không có aria label
- `footer.tsx:48-56` — Các `<a>` link (NavLink) thiếu `aria-label` mô tả đích đến
- Staff/Major/Knowledge Chunk/Tuition Policy toolbar — Nút "X" clear filter không có `aria-label`
- Staff/Major/Knowledge Chunk/Tuition Policy table — Nút edit/delete icon thiếu `aria-label`

### Table row click không hỗ trợ bàn phím

- Dashboard daily table, Lead table, Major table, Knowledge Chunk table, Tuition Policy table — `onClick` trên `<TableRow>` nhưng không có `tabIndex={0}`, `role="button"`, hoặc `onKeyDown`

### Form labels không liên kết với input

- Lead detail panel — Dùng `<p>` thay vì `<label htmlFor="...">` cho ~20 fields (trường tên, email, phone, GPA, IELTS, SAT, ACT...)

### Error banners thiếu `role="alert"`

- Tất cả error banners trên 7 admin pages đều dùng `<div>` thường, không có `role="alert"` cho screen reader

---

## 3. UX Issues (Trung bình)

### Thiếu feedback khi thành công

- `staff-page.tsx` — Sau khi tạo/cập nhật staff thành công, chỉ đóng dialog, không hiện toast hay success banner (trừ major, knowledge-chunk, tuition-policy có success banner nhưng không tự dismiss)

### Success banner không tự ẩn

- `lead-page.tsx:244-248`, `major-page`, `knowledge-chunk-page`, `tuition-policy-page` — `actionSuccess` banner sẽ hiển thị mãi cho đến khi user làm action khác, không có `setTimeout` để auto-dismiss

### Nút "Learn more" không có hành động

- `programs-page.tsx:117` và `scholarship-page.tsx:125` — Nút "Learn more" trên card nhưng không có `onClick` hay link, button không làm gì cả

### Thiếu file type hint khi upload

- `knowledge-chunk-upload-dialog.tsx` — File input không có `accept` attribute, user không biết được file type nào được chấp nhận

### Nút Paperclip và Mic không hoạt động

- `home-chat-shell.tsx:684-699` — Hai nút Paperclip và Mic hiển thị nhưng không có `onClick` handler — dead buttons

---

## 4. Consistency Issues (Thấp)

### Kích thước heading trang không nhất quán

- Dashboard: `text-[18px]`, Staff: `text-[18px]`, Lead: `text-lg`, Hot Questions: `text-lg`, Knowledge Chunk: `text-[18px]`
- Nên thống nhất dùng `text-lg` (Tailwind class) hoặc `text-[18px]`

### Error banner styling không nhất quán

- Staff: `border-red-100 bg-red-50/80 text-red-600`
- Lead: `border-red-200 bg-red-50 text-red-700`
- Dashboard: `border-red-100 bg-red-50/80 text-red-600`
- Nên tạo một shared component `ErrorBanner`

### Description text size không nhất quán

- Staff: `text-[13px]`, Lead: `text-sm` — khác nhau nhưng gần giống

### CRUD action buttons không nhất quán

- Staff table: Có cả edit và delete icon buttons
- Major/Tuition Policy table: Chỉ có delete button, edit phải click vào row — user không biết row clickable

### Hàm `buildPageItems` bị lặp code

- Cùng một hàm `buildPageItems` được copy-paste ở 7 file table khác nhau (staff, lead, hot-questions, major, knowledge-chunk, tuition-policy, lead-activities). Nên extract ra shared utility.

---

## 5. CSS/Design Issues (Thấp)

### Footer không hỗ trợ dark mode

- `footer.tsx:68` — Hardcode `bg-white`, `text-slate-900` sẽ không thay đổi trong dark mode

### Header user card không hỗ trợ dark mode

- `header.tsx:74-89` — Hardcode `bg-white`, `border-slate-200`, `text-slate-950` cho user card

### Scholarship page không hỗ trợ dark mode

- `scholarship-page.tsx` — Toàn bộ page hardcode light colors (`bg-slate-50/30`, `from-amber-50 to-white`, v.v.)

### Programs page không hỗ trợ dark mode

- Tương tự scholarship page

### Position issue

- `dashboard-range-filter.tsx:32` — Element dùng `absolute` positioning nhưng parent div thiếu class `relative`

---

## 6. Ưu điểm

- **Component architecture** rõ ràng: feature-based, tách page/components/api/hooks/types
- **shadcn/ui** usage nhất quán across all admin pages
- **Loading states** tốt: Skeleton components, spinner trên buttons, loading text trong chat
- **Error handling** đầy đủ: Error banners, dialog errors, chat errors
- **Mobile responsive**: Header có mobile menu, grid layouts có responsive breakpoints
- **i18n coverage** khá tốt cho phần lớn text (trừ các hardcoded strings đã nêu)
- **Optimistic updates** trong chat: User và assistant messages hiển thị ngay, placeholder animation cho assistant

---

## Tóm tắt ưu tiên

| Mức ưu tiên | Vấn đề | Số file ảnh hưởng |
|---|---|---|
| **Cao** | Hardcoded strings cần i18n | ~10 files |
| **Trung bình** | Missing `aria-label` trên icon buttons | ~8 files |
| **Trung bình** | Table row click thiếu keyboard support | 6 tables |
| **Trung bình** | Dead buttons (Paperclip, Mic, Learn more) | 3 files |
| **Trung bình** | Staff page thiếu success feedback | 1 file |
| **Thấp** | Inconsistent heading/banner styling | Toàn bộ admin pages |
| **Thấp** | Duplicated `buildPageItems` | 7 files |
| **Thấp** | Dark mode support cho public pages | 3 files |
