import math
import random
import heapq
import tkinter as tk
from tkinter import simpledialog, messagebox

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
from matplotlib.widgets import Button, TextBox

BAN_KINH_DINH = 0.14


# ======================= LỚP ĐỒ THỊ ==========================
class DoThi:
    def __init__(self, so_dinh: int, co_huong: bool = True):
        self.so_dinh = so_dinh
        self.co_huong = co_huong
        self.ds_canh = []     # (u, v, w)
        self.ds_ke = [[] for _ in range(so_dinh + 1)]

    def cap_nhat_ds_ke(self):
        """Cập nhật lại danh sách kề theo ds_canh và trạng thái có_hướng / vô_hướng."""
        self.ds_ke = [[] for _ in range(self.so_dinh + 1)]
        if self.so_dinh == 0:
            return

        if self.co_huong:
            # Có hướng: chỉ u -> v
            for u, v, w in self.ds_canh:
                if 1 <= u <= self.so_dinh and 1 <= v <= self.so_dinh:
                    self.ds_ke[u].append((v, w))
        else:
            # Vô hướng: xem mỗi cạnh là 2 chiều
            for u, v, w in self.ds_canh:
                if 1 <= u <= self.so_dinh and 1 <= v <= self.so_dinh:
                    self.ds_ke[u].append((v, w))
                    self.ds_ke[v].append((u, w))

    def them_canh(self, u: int, v: int, w: float):
        """Thêm hoặc cập nhật cạnh u -> v (ds_canh chỉ lưu 1 chiều)."""
        for i, (x, y, _) in enumerate(self.ds_canh):
            if x == u and y == v:
                self.ds_canh[i] = (u, v, w)
                self.cap_nhat_ds_ke()
                return

        self.ds_canh.append((u, v, w))
        self.cap_nhat_ds_ke()

    def xoa_canh(self, u: int, v: int):
        """Xóa cạnh u -> v trong dữ liệu."""
        self.ds_canh = [(x, y, w) for (x, y, w) in self.ds_canh if not (x == u and y == v)]
        self.cap_nhat_ds_ke()

    def xoa_dinh(self, u: int):
        """
        Xóa đỉnh u:
        - Xóa các cạnh liên quan
        - Giảm số đỉnh
        - Đánh lại số đỉnh 1..n
        - Cập nhật lại cạnh theo số mới
        """
        if self.so_dinh == 0:
            return
        if not (1 <= u <= self.so_dinh):
            return

        # Xóa mọi cạnh liên quan đến đỉnh u
        self.ds_canh = [(x, y, w) for (x, y, w) in self.ds_canh if x != u and y != u]

        # Giảm số đỉnh
        self.so_dinh -= 1

        # Hàm remap: các đỉnh > u sẽ dồn xuống 1
        def remap(x):
            return x - 1 if x > u else x

        new_edges = []
        for x, y, w in self.ds_canh:
            new_edges.append((remap(x), remap(y), w))

        self.ds_canh = new_edges
        self.cap_nhat_ds_ke()

    def xoa_toan_bo(self):
        """Xóa toàn bộ đỉnh & cạnh."""
        self.ds_canh = []
        self.so_dinh = 0
        self.ds_ke = [[]]

    def dijkstra(self, s: int):
        INF = 10**15
        d = [INF] * (self.so_dinh + 1)
        truoc = [-1] * (self.so_dinh + 1)
        if not (1 <= s <= self.so_dinh):
            return d, truoc

        d[s] = 0
        heap = [(0, s)]

        while heap:
            du, u = heapq.heappop(heap)
            if du != d[u]:
                continue
            for v, w in self.ds_ke[u]:
                if d[u] + w < d[v]:
                    d[v] = d[u] + w
                    truoc[v] = u
                    heapq.heappush(heap, (d[v], v))

        return d, truoc

    def toa_do_ngau_nhien(self):
        td = {}
        MIN_DIST = 0.45
        for i in range(1, self.so_dinh + 1):
            while True:
                x = random.uniform(-1.0, 1.0)
                y = random.uniform(-1.0, 1.0)
                if all(math.hypot(x - px, y - py) >= MIN_DIST for px, py in td.values()):
                    td[i] = (x, y)
                    break
        return td


# ====================== VẼ ĐỒ THỊ ============================
def ve_do_thi(ax, G: DoThi, td, dinh_noi_bat=None, canh_dd=None, tong=None):

    if dinh_noi_bat is None:
        dinh_noi_bat = []
    if canh_dd is None:
        canh_dd = []

    ax.clear()
    ax.set_facecolor("white")
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)

    ve_roi_vo_huong = set()

    # Vẽ cạnh
    for u, v, w in G.ds_canh:

        # bỏ các cạnh chứa đỉnh đã bị xóa khỏi td
        if u not in td or v not in td:
            continue

        # Tránh vẽ 2 lần nếu vô hướng
        if not G.co_huong:
            key = tuple(sorted((u, v)))
            if key in ve_roi_vo_huong:
                continue
            ve_roi_vo_huong.add(key)

        x1, y1 = td[u]
        x2, y2 = td[v]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1

        start = (x1 + BAN_KINH_DINH * dx / dist, y1 + BAN_KINH_DINH * dy / dist)
        end   = (x2 - BAN_KINH_DINH * dx / dist, y2 - BAN_KINH_DINH * dy / dist)

        is_path = (u, v) in canh_dd or (not G.co_huong and (v, u) in canh_dd)
        color = "red" if is_path else "black"
        lw = 2 if is_path else 1

        if G.co_huong:
            # Có hướng → mũi tên
            arrow = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, linewidth=lw, color=color)
            ax.add_patch(arrow)
        else:
            # Vô hướng → chỉ vẽ gạch
            ax.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=lw)

        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        ax.text(mx, my, f"{w:.1f}", fontsize=9,
                ha="center", va="center",
                bbox=dict(facecolor="white", edgecolor="black", boxstyle="round,pad=0.2"))

    # Vẽ đỉnh (chỉ vẽ những đỉnh còn trong td)
    for u, (x, y) in td.items():
        if dinh_noi_bat:
            if u == dinh_noi_bat[0]:
                c = "green"
            elif len(dinh_noi_bat) > 1 and u == dinh_noi_bat[1]:
                c = "red"
            else:
                c = "skyblue"
        else:
            c = "skyblue"

        ax.add_patch(Circle((x, y), BAN_KINH_DINH, facecolor=c, edgecolor="black"))
        ax.text(x, y, str(u), fontsize=10, ha="center", va="center")

    if tong is not None:
        ax.text(0, 1.35, f"Tổng: {tong:.2f}",
                fontsize=12, ha="center",
                bbox=dict(facecolor="yellow", edgecolor="black"))

    plt.draw()


def dinh_gan(td, x, y, nguong=0.2):
    best = float("inf")
    res = None
    for u, (px, py) in td.items():
        kc = math.hypot(px - x, py - y)
        if kc < best:
            best = kc
            res = u
    return res if best <= nguong else None


# ======================= GIAO DIỆN ===========================
def main():
    root = tk.Tk()
    root.withdraw()

    fig = plt.figure(figsize=(13, 7))
    ax = fig.add_axes([0.20, 0.20, 0.75, 0.75])

    G = DoThi(5, True)
    td = G.toa_do_ngau_nhien()
    G.cap_nhat_ds_ke()

    mode = "them"
    dinh_chon = []
    canh_dd = []
    tong = None
    keo = False
    dinh_keo = None

    # ========== HÀM PHỤ ==========
    def dinh_noi_bat():
        arr = []
        try:
            if txt_s.text:
                arr.append(int(txt_s.text))
            if txt_t.text:
                arr.append(int(txt_t.text))
        except:
            pass
        return arr

    def cap_nhat():
        ve_do_thi(ax, G, td, dinh_noi_bat(), canh_dd, tong)

    def doi_so_dinh(text):
        nonlocal G, td, canh_dd, tong
        try:
            n = int(text)
            if n < 0:
                return
        except:
            return

        G = DoThi(n, G.co_huong)
        td = G.toa_do_ngau_nhien() if n > 0 else {}
        G.cap_nhat_ds_ke()
        canh_dd.clear()
        tong = None
        txt_s.set_val("")
        txt_t.set_val("")
        cap_nhat()

    def chay_dijkstra(event):
        nonlocal canh_dd, tong
        try:
            s = int(txt_s.text)
            t = int(txt_t.text)
        except:
            return

        if s not in td or t not in td:
            messagebox.showerror("Lỗi", "Đỉnh bắt đầu / kết thúc đã bị xóa hoặc không tồn tại.")
            canh_dd = []
            tong = None
            cap_nhat()
            return

        d, truoc = G.dijkstra(s)
        if d[t] >= 10**14:
            messagebox.showinfo("Kết quả", "Không có đường đi.")
            canh_dd = []
            tong = None
        else:
            path = []
            cur = t
            while cur != -1:
                path.append(cur)
                if cur == s:
                    break
                cur = truoc[cur]
            path.reverse()
            canh_dd = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
            tong = d[t]

        cap_nhat()

    # ===== CHUYỂN HƯỚNG =====
    def chuyen_huong(event):
        G.co_huong = not G.co_huong
        G.cap_nhat_ds_ke()
        cap_nhat()

    # ===== CHỌN MODE =====
    def set_them(event):
        nonlocal mode
        mode = "them"

    def set_xoa_canh(event):
        nonlocal mode
        mode = "xoa_canh"

    def set_keo(event):
        nonlocal mode
        mode = "keo"

    def set_xoa_dinh(event):
        nonlocal mode
        mode = "xoa_dinh"

    # ===== XOÁ TẤT CẢ =====
    def xoa_all(event):
        nonlocal td, canh_dd, tong
        if messagebox.askyesno("Xác nhận", "Xóa toàn bộ đỉnh và cạnh?"):
            G.xoa_toan_bo()
            td.clear()
            canh_dd = []
            tong = None
            txt_s.set_val("")
            txt_t.set_val("")
            txt_n.set_val("0")
            cap_nhat()

    # ===== CLICK ĐỈNH =====
    def xu_ly_click_dinh(u):
        nonlocal td, dinh_chon

        if mode == "xoa_dinh":
            if messagebox.askyesno("Xác nhận", f"Xóa đỉnh {u}?"):
                # Xóa trong model + đánh lại số
                G.xoa_dinh(u)

                # Remap tọa độ td theo đánh lại số
                new_td = {}
                for old_u, (x, y) in td.items():
                    if old_u == u:
                        continue
                    new_index = old_u - 1 if old_u > u else old_u
                    if 1 <= new_index <= G.so_dinh:
                        new_td[new_index] = (x, y)
                td = new_td

                # Cập nhật TextBox Số đỉnh
                txt_n.set_val(str(G.so_dinh))

                # Clear đường đi cũ nếu không còn hợp lệ
                nonlocal canh_dd, tong
                canh_dd = []
                tong = None

                # Xóa start/end nếu vượt quá số đỉnh mới
                try:
                    if txt_s.text and int(txt_s.text) > G.so_dinh:
                        txt_s.set_val("")
                    if txt_t.text and int(txt_t.text) > G.so_dinh:
                        txt_t.set_val("")
                except:
                    pass

                cap_nhat()
            return

        dinh_chon.append(u)
        if len(dinh_chon) < 2:
            return

        a, b = dinh_chon
        dinh_chon = []

        if mode == "them":
            w = simpledialog.askfloat("Trọng số", f"Nhập trọng số {a} → {b}", minvalue=0)
            if w is not None:
                G.them_canh(a, b, w)

        elif mode == "xoa_canh":
            G.xoa_canh(a, b)

        cap_nhat()

    # ===== SỰ KIỆN CHUỘT =====
    def on_press(event):
        nonlocal keo, dinh_keo
        if event.inaxes != ax or event.xdata is None:
            return
        u = dinh_gan(td, event.xdata, event.ydata)
        if u is None:
            return
        if mode == "keo":
            keo = True
            dinh_keo = u
        else:
            xu_ly_click_dinh(u)

    def on_motion(event):
        if not keo or event.inaxes != ax or event.xdata is None:
            return
        td[dinh_keo] = (event.xdata, event.ydata)
        cap_nhat()

    def on_release(event):
        nonlocal keo, dinh_keo
        keo = False
        dinh_keo = None

    # ===== UI BÊN TRÁI =====
    fig.text(0.03, 0.72, "Số đỉnh", fontsize=12)
    ax_n = fig.add_axes([0.12, 0.69, 0.12, 0.06])
    txt_n = TextBox(ax_n, "", initial="5")
    txt_n.on_submit(doi_so_dinh)

    fig.text(0.03, 0.62, "Bắt đầu", fontsize=12)
    ax_s = fig.add_axes([0.12, 0.59, 0.12, 0.06])
    txt_s = TextBox(ax_s, "", initial="")

    fig.text(0.03, 0.52, "Kết thúc", fontsize=12)
    ax_t = fig.add_axes([0.12, 0.49, 0.12, 0.06])
    txt_t = TextBox(ax_t, "", initial="")

    # ===== NÚT HÀNG 1 =====
    btn_add = Button(fig.add_axes([0.28, 0.10, 0.15, 0.07]), "Thêm cạnh")
    btn_add.on_clicked(set_them)

    btn_del_e = Button(fig.add_axes([0.45, 0.10, 0.15, 0.07]), "Xóa cạnh")
    btn_del_e.on_clicked(set_xoa_canh)

    btn_move = Button(fig.add_axes([0.62, 0.10, 0.15, 0.07]), "Di chuyển")
    btn_move.on_clicked(set_keo)

    btn_dir = Button(fig.add_axes([0.79, 0.10, 0.15, 0.07]), "Chuyển hướng")
    btn_dir.on_clicked(chuyen_huong)

    # ===== NÚT HÀNG 2 =====
    btn_run = Button(fig.add_axes([0.28, 0.02, 0.15, 0.07]), "Chạy Dijkstra")
    btn_run.on_clicked(chay_dijkstra)

    btn_del_v = Button(fig.add_axes([0.45, 0.02, 0.15, 0.07]), "Xóa đỉnh")
    btn_del_v.on_clicked(set_xoa_dinh)

    btn_clear = Button(fig.add_axes([0.62, 0.02, 0.15, 0.07]), "Xóa toàn bộ")
    btn_clear.on_clicked(xoa_all)

    # ===== GẮN SỰ KIỆN =====
    fig.canvas.mpl_connect("button_press_event", on_press)
    fig.canvas.mpl_connect("motion_notify_event", on_motion)
    fig.canvas.mpl_connect("button_release_event", on_release)

    cap_nhat()
    plt.show()


if __name__ == "__main__":
    main()
