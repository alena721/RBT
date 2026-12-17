# Написать приложение, которое по заданному массиву данных строит красно-черное дерево (максимальное количество чисел – 15).

import os        
from typing import Callable, Iterable, List, Optional, Tuple                            
import tkinter as tk                         
from tkinter import messagebox               
from tkinter import font as tkfont

import matplotlib                          
matplotlib.use("TkAgg")                       # чтобы matplotlib рисовал внутри окна tkinter
from matplotlib.figure import Figure          # холст на котором рисуем дерево
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # вставляет график в окно tkinter
from matplotlib.axes import Axes


STEP_MS = 2000              

BG = "#0f0f13"              # фон всего окна
PANEL = "#1a1a22"           # фон панелей 
ACCENT = "#ff2e4d"          # кнопки и красные узлы дерева
TEXT_MAIN = "#ffffff"       # основной текст
TEXT_DIM = "#b3b3b3"        # подсказки и статус
EDGE = "#e0e0e8"            # линии рёбер между узлами
NODE_BLACK = "#1a1a22"      # цвет черных узлов RBT
CANVAS_BG = "#22222c"       # фон области графика


class Node_RBT:
    """Узел красно-чёрного дерева."""

    def __init__(self, key: Optional[int], color: str = "RED",
                 parent: Optional["Node_RBT"] = None) -> None:
        """
        param: key - число; color - "RED"/"BLACK"; parent - родитель.
        return: None; создаёт узел.
        """
        self.key = key
        self.color = color
        self.parent = parent
        self.left = None
        self.right = None


class RBT:
    """Красно-чёрное дерево с записью кадров анимации."""

    def __init__(self) -> None:
        """
        param: -
        return: None; создаёт пустое дерево со служебным узлом nil
                и пустым списком кадров.
        """
        self.nil = Node_RBT(None, "BLACK")
        self.nil.left = self.nil.right = self.nil.parent = self.nil
        self.root = self.nil
        self.frames = []  # кадры анимации

    def snapshot(self) -> List[Tuple[int, str, Optional[int]]]:
        """
        param: -
        return: list; список (key, color, parent_key) — снимок дерева для отрисовки.
        """
        out = []
        def walk(n, pkey):
            if n is not self.nil:
                out.append((n.key, n.color, pkey))
                walk(n.left, n.key)
                walk(n.right, n.key)
        walk(self.root, None)
        return out

    def step(self, text: str, active: Iterable[Node_RBT] = (),
             action: Optional[Callable[[], None]] = None) -> None:
        """
        param: text - описание шага; active - узлы для подсветки;
               action - функция, выполняемая перед сохранением кадра.
        return: None; сохраняет кадр анимации.
        """
        if action:
            action()
        active_keys = [n.key for n in active]
        self.frames.append((text, self.snapshot(), active_keys))

    def find_parent(self, key: int) -> Node_RBT:
        """
        param: key - искомый ключ.
        return: Node_RBT; родитель для вставки или существующий узел с этим ключом.
        """
        parent, cur = self.nil, self.root
        while cur is not self.nil:
            if key == cur.key:
                return cur
            parent = cur
            cur = cur.left if key < cur.key else cur.right
        return parent

    def insert(self, key: int) -> Optional[Node_RBT] :
        """
        param: key - число для вставки.
        return: Node_RBT; существующий узел, если ключ уже есть,
                иначе новый узел после балансировки.
        """
        parent = self.find_parent(key)
        
        if parent is not self.nil and parent.key == key:
            return parent

        node = Node_RBT(key, parent=parent)
        node.left = node.right = self.nil

        if parent is self.nil:
            self.root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node

        self.fix_insert(node)

        is_root = parent is self.nil
        msg = f"Был вставлен узел {key}"
        if is_root:
            msg += " (корень)"
        self.step(msg, [node])

    def fix_insert(self, node: Node_RBT) -> None:
        """
        param: node - новый узел, нарушивший свойства дерева.
        return: None; восстанавливает свойства дерева,
                записывая шаги для анимации.
        """
        while node is not self.root and node.parent.color == "RED":
            parent = node.parent
            grand = node.parent.parent
            is_left = parent is grand.left
            uncle = grand.right if is_left else grand.left

            self.step(f"Нарушение: Родитель ({parent.key}) узла ({node.key}) - красный", [])

            # Случай 1: дядя красный
            if uncle.color == "RED":
                def recolor():
                    parent.color = uncle.color = "BLACK"
                    grand.color = "RED"
                self.step(
                    f"Случай 1 (Дядя красный): красим Родителя ({parent.key}) и Дядю ({uncle.key}) \n в чёрный, Деда ({grand.key}) в красный",
                    [parent, uncle, grand],
                    action=recolor
                )
                node = grand
                continue

            # Случаи 2 и 3: дядя чёрный
            rot = self.rotate_left if is_left else self.rotate_right

            # Случай 2: зигзаг
            is_zigzag = (is_left and node is parent.right) or (not is_left and node is parent.left)
            if is_zigzag:
                node = parent
                self.step(
                    f"Случай 2(Зигзаг): малый поворот вокруг {node.key}",
                    [node],
                    action=lambda: rot(node)
                )

            # Случай 3: линия
            new_parent = node.parent
            def finish():
                new_parent.color = "BLACK"
                grand.color = "RED"
                (self.rotate_right if is_left else self.rotate_left)(grand)
            self.step(
                f"Случай 3 (Линия): красим {new_parent.key} в чёрный, деда в красный и поворот",
                [new_parent],
                action=finish
            )

        if self.root.color == "RED":
            self.step("Корень делаем чёрным", [self.root],
                      action=lambda: setattr(self.root, "color", "BLACK"))

    def rotate_left(self, n: Node_RBT) -> None:
        """
        param: n - узел, вокруг которого поворот.
        return: None; делает левый поворот.
        """
        y = n.right
        n.right = y.left
        if y.left is not self.nil:
            y.left.parent = n
        self._hang(n.parent, y, n)
        y.left = n
        n.parent = y

    def rotate_right(self, n: Node_RBT) -> None:
        """
        param: n - узел, вокруг которого поворот.
        return: None; делает правый поворот.
        """
        y = n.left
        n.left = y.right
        if y.right is not self.nil:
            y.right.parent = n
        self._hang(n.parent, y, n)
        y.right = n
        n.parent = y

    def _hang(self, old: Node_RBT, new: Node_RBT, n: Node_RBT) -> None:
        """
        param: old - прежний родитель; new - узел, занимающий место n; n - старый узел.
        return: None; подвешивает new вместо n.
        """
        new.parent = old
        if old is self.nil:
            self.root = new
        elif old.left is n:
            old.left = new
        else:
            old.right = new


class TreeAnimator:
    """Проигрывает кадры анимации на matplotlib-холсте"""

    def __init__(self, tree: RBT) -> None:
        """
        param: tree - объект RBT.
        return: None; готовит анимацию к использованию.
        """
        self.tree = tree       # сохраняем дерево внутри анимации. Теперь можно в любой момент взять список записанных кадров (self.tree.frames) - и показать их
        self.root_win = None   # ссылка на окно tkinter, где будет идти анимация
        self.ax = None         # ось matplotlib
        self.canvas = None     # холст (FigureCanvasTkAgg), который переносит нарисованное в окно tkinter ез него нельзя вызвать draw_idle()
        self.job_id = 0        # номер (id) запланированного таймера
        self.idx = 0           # индекс текущего кадра: какой по счёту шаг анимации показываем прямо сейчас, с 0 
        self.paused = False    # флаг паузы, False - анимация идёт, True - стоит

    def build(self, keys: List[int]) -> None:
        """
        param: keys - список чисел.
        return: None; вставляет ключи в дерево и накапливает кадры.
        """
        for k in keys: 
            self.tree.insert(k)
        self.tree.step("Готово")

    def play(self, root_win: tk.Tk, ax: Axes, canvas: FigureCanvasTkAgg) -> None:
        """
        param: root_win - окно tkinter; ax - ось matplotlib; canvas - холст.
        return: None; запускает анимацию с первого кадра.
        """
        self.root_win = root_win
        self.ax = ax
        self.canvas = canvas
        self.idx, self.paused = 0, False
        self._tick()

    def _tick(self) -> None:
        """
        param: -
        return: None; рисует текущий кадр и планирует следующий.
        """
        if self.paused:
            return
        if self.idx < len(self.tree.frames):
            text, snap, active = self.tree.frames[self.idx]
            TreeAnimator._draw(self.ax, text, snap, active)
            self.canvas.draw_idle()
            self.idx += 1
            self.job_id = self.root_win.after(STEP_MS, self._tick)

    def stop(self) -> None:
        """
        param: -
        return: None; останавливает анимацию.
        """
        if self.job_id:
            self.root_win.after_cancel(self.job_id)
        self.job_id = 0
        self.paused = False

    def pause(self) -> None:
        """
        param: -
        return: None; ставит анимацию на паузу.
        """
        self.stop()
        self.paused = True

    def resume(self) -> None:
        """
        param: -
        return: None; продолжает анимацию.
        """
        self.paused = False
        self._tick()

    @staticmethod
    def _draw(ax: Axes, text: str, snap: List[Tuple[int, str, Optional[int]]], active: List[int]) -> None:
        """
        param: ax - ось; text - заголовок шага; snap - снимок дерева;
               active - ключи узлов для подсветки.
        return: None; рисует один кадр: рёбра, узлы, подписи.
        """
        ax.clear()
        ax.axis("off")
        ax.set_title(f"Шаг: {text}" if snap else "Дерево пустое",
                     fontsize=13, loc="left", color=TEXT_MAIN)
        if not snap:
            ax.set_xlim(0, 1)
            ax.set_ylim(-2, 1.4)
            return

        par = {k: p for k, _c, p in snap}
        depth = lambda k: 0 if par[k] is None else depth(par[k]) + 1
        sorted_keys = sorted([k for k, _, _ in snap])
        pos = {k: (i + 0.5, -depth(k)) for i, k in enumerate(sorted_keys)}

        max_depth = max(depth(k) for k in pos)
        ax.set_xlim(-0.5, len(snap) + 0.5)
        ax.set_ylim(-max_depth - 1.2, 1.4)

        # рёбра
        for k, _c, p in snap:
            if p is not None:
                ax.plot([pos[k][0], pos[p][0]], [pos[k][1], pos[p][1]],
                        color=EDGE, lw=1.6, zorder=1)

        # узлы
        for k, c, _p in snap:
            x, y = pos[k]
            ring = k in active
            face = ACCENT if c == "RED" else NODE_BLACK
            edge = "#ffd54f" if ring else "#a8a8b4"
            lw = 3.5 if ring else 1.2
            ax.scatter([x], [y], s=1700, c=face, edgecolors=edge,
                       linewidths=lw, zorder=2)
            ax.text(x, y, str(k), color=TEXT_MAIN, ha="center", va="center",
                    fontsize=11, fontweight="bold", zorder=3)


class TreeApp:
    """Интерфейс, ввод пользователя, запуск анимации."""

    def __init__(self, root: tk.Tk) -> None:
        """
        param: root - корневое окно tkinter.
        return: None; собирает интерфейс и показывает стартовый экран.
        """
        self.root = root
        self.animator = None
        FAMILIES = set(tkfont.families())
        

        root.title("Красно-чёрное дерево")
        root.geometry("1100x760")
        root.configure(bg=BG)

        # заголовок с логотипом
        header = tk.Frame(root, bg=BG, height=100)
        header.pack(side=tk.TOP, fill=tk.X)
        header.pack_propagate(False)

        self.logo_img = None
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, "logo.png")
            photo = tk.PhotoImage(file=logo_path)
            k = max(1, max(photo.width(), photo.height()) // 400)
            if k > 1:
                photo = photo.subsample(k, k)
            self.logo_img = photo
            lbl = tk.Label(header, image=self.logo_img, bg=BG)
            lbl.image = self.logo_img  # сохраняем ссылку
            lbl.pack(side=tk.LEFT, anchor="w", padx=10)
        except tk.TclError:
            pass

        HEADER_FONT = "Champignon script" if "Champignon script" in FAMILIES else "Calibri"

        
        tk.Label(header, text="КрасноЧёрное дерево. Итоговый проект", bg=BG, fg=ACCENT,
                 font=(HEADER_FONT, 28, "bold")).pack(side=tk.LEFT, padx=(10, 0))

        # панель ввода и кнопок 
        panel = tk.Frame(root, bg=BG, padx=20, pady=15)
        panel.pack(fill=tk.X)

        tk.Label(panel, text="Числа через пробел, максимум 15:",
                 bg=BG, fg=TEXT_DIM).pack(anchor="w")

        self.entry = tk.Entry(panel, bg=PANEL, fg=TEXT_MAIN,
                              insertbackground=TEXT_MAIN, relief="flat",
                              font=("Consolas", 12))
        self.entry.pack(fill=tk.X, ipady=6, pady=4)

        # кнопки
        btns = tk.Frame(panel, bg=BG)
        btns.pack(pady=8)

        def make_btn(text, cmd) -> tk.Button:
            """
            param: text - надпись; cmd - функция при нажатии.
            return: tk.Button; созданная кнопка.
            """
            b = tk.Button(btns, text=text, command=cmd,
                          bg=ACCENT, fg=TEXT_MAIN,
                          relief="flat", padx=14, pady=6)
            b.pack(side=tk.LEFT, padx=4)
            return b

        make_btn("Построить", self.build)
        make_btn("Очистить", self.reset)
        self.pause_btn = make_btn("Пауза", self.toggle_pause)

        self.status = tk.Label(panel, bg=BG, fg=TEXT_DIM,
                               text="Введите до 15 чисел и нажмите «Построить»")
        self.status.pack(anchor="w", pady=(4, 0))

        # холст для дерева 
        self.fig = Figure(figsize=(10, 6), dpi=100, facecolor=CANVAS_BG)
        self.ax = self.fig.add_subplot(111, facecolor=CANVAS_BG)
        self.ax.axis("off")
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.reset()

    @staticmethod
    def parse_keys(text: str) -> List[int]:
        """
        param: text - строка с числами через пробел.
        return: list; список чисел.
        raises: ValueError - если встретилось не число.
        """
        keys = []
        for tok in text.strip().split():
            try:
                keys.append(int(tok))
            except ValueError:
                raise ValueError(f"«{tok}» не является целым числом")
        return keys

    def build(self) -> None:
        """
        param: -
        return: None; читает ввод, строит дерево и запускает анимацию.
        raises: ничего - все ошибки пользовательского ввода обрабатываются здесь.
        """
        txt = self.entry.get().strip()
        if not txt:
            messagebox.showwarning("Пусто", "Введите хотя бы одно число.")
            return
        try:
            keys = self.parse_keys(txt)
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректный ввод: {e}")
            return

        if len(keys) > 15:
            messagebox.showwarning(
                "Много чисел",
                f"Введено {len(keys)} чисел, построим по первым {15}.")
            keys = keys[:15]


        if self.animator:
            self.animator.stop()

        tree = RBT()
        self.animator = TreeAnimator(tree)
        self.animator.build(keys)
        self.animator.play(self.root, self.ax, self.canvas)

        self.status.config(text=f"Построено дерево из {len(keys)} элементов "
                                f"(кадров: {len(tree.frames)}).")

    def reset(self) -> None:
        """
        param: -
        return: None; останавливает анимацию, очищает холст и поле ввода.
        """
        if self.animator:
            self.animator.stop()
        self.animator = None
        TreeAnimator._draw(self.ax, "—", [], [])
        self.canvas.draw_idle()
        self.entry.delete(0, tk.END)
        self.status.config(text="Дерево очищено. Введите числа и нажмите «Построить».")

    def toggle_pause(self) -> None:
        """
        param: -
        return: None; ставит анимацию на паузу или снимает с паузы,
                обновляя текст кнопки.
        """
        if not self.animator:
            return
        if self.animator.paused:
            self.animator.resume()
            self.pause_btn.config(text="Пауза")
        else:
            self.animator.pause()
            self.pause_btn.config(text="Продолжить")


def main() -> None:
    """
    param: -
    return: None; точка входа программы
    """
    root = tk.Tk()
    TreeApp(root)
    root.mainloop()
main()

