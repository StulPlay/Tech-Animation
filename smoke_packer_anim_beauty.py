# smoke_packer_anim_beauty_v2.py
# Manim Community (no-LaTeX). Антинаезды: сетка, паддинги, авто-скейл, проверки.
from manim import *

# ---------- THEME ----------
BG = "#0b1021"
CARD = "#121a33"
ACCENT = "#58a6ff"
ACCENT2 = "#2ea043"
MUTED = "#8b949e"
EDGE = "#30363d"

TITLE_SIZE = 36
TEXT_SIZE = 22
SMALL_SIZE = 18

SECTION_COLORS = [BLUE_D, TEAL_D, PURPLE_D, GREEN_D]

# ---------- UTILS ----------
def set_scene_style(scene: Scene, title_text: str):
    scene.camera.background_color = BG
    title = Text(title_text, font_size=TITLE_SIZE, color=ACCENT).to_edge(UP)
    underline = Line(title.get_left(), title.get_right(), color=ACCENT, stroke_opacity=0.25).next_to(title, DOWN, buff=0.12)
    scene.play(FadeIn(title, shift=UP*0.2), FadeIn(underline, lag_ratio=0.2))
    return title

def card(w=12, h=5, title=None):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.18,
                           stroke_color=EDGE, fill_color=CARD, fill_opacity=1).set_z_index(0)
    elems = VGroup(box)
    if title:
        cap = Text(title, font_size=TEXT_SIZE, color=MUTED).next_to(box.get_top(), DOWN, buff=0.2)
        elems.add(cap)
    return elems

def fit_text(rect: Mobject, txt: Text, pad=0.22, max_fs=None):
    max_w = rect.width - pad
    max_h = rect.height - pad
    if max_fs:
        txt.font_size = max_fs
    # подгоняем по ширине/высоте (не даём вылезти)
    if txt.width > max_w:
        txt.scale_to_fit_width(max_w)
    if txt.height > max_h:
        txt.scale_to_fit_height(max_h)
    txt.move_to(rect.get_center())
    return txt

def section_block(label, width=3.8, height=0.9, color=BLUE_D):
    r = RoundedRectangle(corner_radius=0.10, width=width, height=height,
                         stroke_color=EDGE, fill_color=color, fill_opacity=0.9).set_z_index(1)
    t = Text(label, color=WHITE)
    fit_text(r, t, pad=0.28, max_fs=TEXT_SIZE)
    return VGroup(r, t)

def lane_header(text, w=4.8, h=0.8):
    pill = RoundedRectangle(width=w, height=h, corner_radius=0.24,
                            stroke_color=EDGE, fill_color="#0f1730", fill_opacity=1).set_z_index(1)
    t = Text(text, color=WHITE)
    fit_text(pill, t, pad=0.4, max_fs=TEXT_SIZE)
    return VGroup(pill, t)

def label_outside_arrow(arr: Mobject, text: str, side="up"):
    lab = Text(text, font_size=SMALL_SIZE, color=MUTED)
    lab.next_to(arr, UP if side=="up" else DOWN, buff=0.1)
    return lab

def arrow_between(src: Mobject, dst: Mobject, curve=0, color=ACCENT, buff=0.18):
    if curve == 0:
        a = Arrow(src.get_right(), dst.get_left(), buff=buff, stroke_color=color).set_z_index(2)
    else:
        a = CurvedArrow(src.get_right(), dst.get_left(), angle=curve, stroke_color=color).set_z_index(2)
    return a

def safe_stack(vgroup: VGroup, container: Mobject, vbuff=0.16, top_shift=0):
    """Вертикально складывает элементы и центрирует в контейнере, не выходя за него."""
    vgroup.arrange(DOWN, buff=vbuff, aligned_edge=LEFT)
    vgroup.move_to(container.get_center()).shift(UP*top_shift)

    # если не помещается по высоте — скейлим
    pad = 0.4
    if vgroup.height > container.height - pad:
        scale_ratio = (container.height - pad) / vgroup.height
        vgroup.scale(scale_ratio)
        vgroup.move_to(container.get_center()).shift(UP*top_shift)
    return vgroup

# ---------- SCENE 1 ----------
class OriginalProgramScene(Scene):
    def construct(self):
        set_scene_style(self, "1. Получение исходной (неупакованной) программы")

        # левый столбец — секции
        left = card(6.6, 5.2, "Секции исходного файла")
        left_box = left[0].to_edge(LEFT, buff=0.7).shift(DOWN*0.2)

        sections = VGroup(
            section_block(".text (code)", color=SECTION_COLORS[0]),
            section_block(".rdata (imports/consts)", color=SECTION_COLORS[1]),
            section_block(".data (globals)", color=SECTION_COLORS[2]),
            section_block(".rsrc (resources)", color=SECTION_COLORS[3]),
        )
        safe_stack(sections, left_box, vbuff=0.18, top_shift=0.15)

        # правый столбец — бинарь
        right = card(4.0, 4.8, "exe (raw binary)")
        right_box = right[0].to_edge(RIGHT, buff=0.9).shift(DOWN*0.1)

        hint = lane_header("Toolchain: MSVC → build → exe").to_edge(DOWN, buff=0.4)

        # показываем
        self.play(FadeIn(left[0]), FadeIn(left[1]))
        self.play(LaggedStart(*[FadeIn(s, shift=UP*0.1) for s in sections], lag_ratio=0.06))
        self.play(FadeIn(right))
        self.play(FadeIn(hint, shift=DOWN*0.1))

        # стрелки — разные уровни, подписи снаружи
        a1 = arrow_between(sections[0], right_box, curve=0.15)
        l1 = label_outside_arrow(a1, "code → PE .text", side="up")
        a2 = arrow_between(sections[1], right_box, curve=-0.2)
        l2 = label_outside_arrow(a2, "imports/constants → tables", side="down")

        self.play(Create(a1), FadeIn(l1))
        self.play(Create(a2), FadeIn(l2))

        note = Text("Файл — набор секций, адресов и таблиц (схематично)", font_size=SMALL_SIZE, color=MUTED)
        note.next_to(hint, UP, buff=0.16)
        self.play(FadeIn(note))
        self.wait(0.6)

# ---------- SCENE 2 ----------
class PackingTransformationScene(Scene):
    def construct(self):
        set_scene_style(self, "2. Упаковка (симуляция): изменения в файле")

        # оригинал
        left = card(6.2, 5.0, "Оригинал")
        left_box = left[0].to_edge(LEFT, buff=0.7)
        orig = VGroup(
            section_block(".text", color=SECTION_COLORS[0]),
            section_block(".rdata", color=SECTION_COLORS[1]),
            section_block(".data", color=SECTION_COLORS[2]),
        )
        safe_stack(orig, left_box, vbuff=0.2, top_shift=0.1)

        # контейнер
        right = card(5.4, 4.4, "Упакованный контейнер (stub + payload)")
        right_box = right[0].to_edge(RIGHT, buff=0.9)

        stub    = section_block("stub (loader)", width=4.4, height=0.9, color="#ffb86b")
        payload = section_block("compressed payload", width=4.4, height=1.3, color="#bd93f9")
        packed_stack = VGroup(stub, payload)
        safe_stack(packed_stack, right_box, vbuff=0.2)

        self.play(FadeIn(left), LaggedStart(*[FadeIn(s) for s in orig], lag_ratio=0.07))
        self.play(FadeIn(right), FadeIn(packed_stack))

        # кривые соответствия с безопасными отступами
        arrows = VGroup()
        labels = VGroup()
        for i, sec in enumerate(orig):
            tgt = packed_stack.get_left() + UP*(0.55 - i*0.55)
            path = CurvedArrow(sec.get_right(), tgt, angle=0.45, stroke_color=ACCENT).set_z_index(2)
            lab = Text(f"часть {i+1} → payload", font_size=SMALL_SIZE, color=MUTED)
            lab.next_to(path, UP, buff=0.08)
            arrows.add(path); labels.add(lab)

        self.play(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.1),
                  LaggedStart(*[FadeIn(l) for l in labels], lag_ratio=0.1))
        info = Text("payload содержит сжатые .text/.data и метаданные", font_size=SMALL_SIZE, color=MUTED).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(info))
        self.wait(0.6)

# ---------- SCENE 3 ----------
class PackedRuntimeScene(Scene):
    def construct(self):
        set_scene_style(self, "3. Запуск упакованного файла — распаковка в памяти")

        # диск
        disk = card(5.8, 2.4, "На диске")
        disk_box = disk[0].to_edge(LEFT, buff=0.7).shift(UP*0.8)
        packed_file = section_block("packed.exe", width=4.8, height=1.0, color="#9d79d6")
        packed_file.move_to(disk_box.get_center())
        disk.add(packed_file)

        # память
        mem = card(7.4, 5.2, "Память процесса (виртуальная)")
        mem_box = mem[0].to_edge(RIGHT, buff=0.7)
        lanes = VGroup(
            lane_header(".text segment", w=6.2, h=0.9),
            lane_header(".code cache",   w=6.2, h=0.9),
            lane_header(".data segment", w=6.2, h=0.9),
        ).arrange(DOWN, buff=0.28).move_to(mem_box.get_center()).shift(UP*0.15)

        self.play(FadeIn(disk), FadeIn(mem))
        self.play(FadeIn(packed_file))
        self.play(LaggedStart(*[FadeIn(l) for l in lanes], lag_ratio=0.07))

        move = Arrow(disk_box.get_right(), mem_box.get_left(), stroke_color=ACCENT).set_z_index(0)
        self.play(Create(move))

        compressed = section_block("compressed payload", width=4.6, height=1.0, color="#bd93f9").next_to(packed_file, DOWN, buff=0.24)
        stub = section_block("stub (loader)", width=3.8, height=0.9, color="#ffb86b").next_to(compressed, DOWN, buff=0.16)
        self.play(FadeIn(compressed), FadeIn(stub))

        # перемещение и трансформация — строго в свободную дорожку
        mover = compressed.copy().set_z_index(3)
        self.play(mover.animate.move_to(lanes[1].get_center()))
        deco = Text("распаковка → восстановление .text", font_size=SMALL_SIZE, color=ACCENT2)
        deco.next_to(lanes[1], DOWN, buff=0.08)
        decompr = section_block(".text (decompressed)", width=6.0, height=0.9, color=SECTION_COLORS[0]).move_to(lanes[1].get_center())
        self.play(Transform(mover, decompr), FadeIn(deco))
        stub_act = Text("stub: пишет байты, настраивает EP", font_size=SMALL_SIZE, color=MUTED).next_to(stub, DOWN, buff=0.1)
        self.play(FadeIn(stub_act))
        self.wait(0.5)

# ---------- SCENE 4 ----------
class ChecksScene(Scene):
    def construct(self):
        set_scene_style(self, "4. Промежуточные проверки во время распаковки")

        rail = card(12.4, 2.4, "Поток выполнения (упрощённо)")
        rail_box = rail[0].to_edge(DOWN, buff=0.9)
        line = Line(LEFT*5.6, RIGHT*5.6, color=EDGE).move_to(rail_box.get_center())
        steps = ["start (stub)", "license", "password", "anti-debug", "restore EP"]
        dots, labels = VGroup(), VGroup()
        for i, s in enumerate(steps):
            d = Dot(line.point_from_proportion(i/(len(steps)-1)), color=ACCENT).set_z_index(2)
            t = Text(s, font_size=SMALL_SIZE, color=WHITE).next_to(d, UP, buff=0.14)
            dots.add(d); labels.add(t)

        self.play(FadeIn(rail), Create(line))
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05),
                  LaggedStart(*[FadeIn(t) for t in labels], lag_ratio=0.05))

        gate = RoundedRectangle(width=3.4, height=1.3, corner_radius=0.2,
                                stroke_color=EDGE, fill_color="#172140", fill_opacity=1).set_z_index(1)
        gate_label = Text("Anti-debug (soft check)", font_size=SMALL_SIZE, color=MUTED)
        gate_group = VGroup(gate, gate_label).arrange(DOWN, buff=0.1).next_to(labels[3], UP, buff=0.55)
        ok = Text("✔", font_size=48, color=ACCENT2).next_to(gate_group, RIGHT, buff=0.32)
        bad = Text("✖", font_size=48, color="#ff6b6b").next_to(gate_group, RIGHT, buff=0.32)

        self.play(FadeIn(gate_group))
        self.play(FadeIn(ok)); self.wait(0.3)
        self.play(ReplacementTransform(ok, bad)); self.wait(0.3)
        self.play(ReplacementTransform(bad, Text("✔", font_size=48, color=ACCENT2).next_to(gate_group, RIGHT, buff=0.32)))
        conclusion = Text("При успешных проверках: продолжаем распаковку и настраиваем EP", font_size=SMALL_SIZE, color=MUTED).to_edge(UP, buff=0.9)
        self.play(FadeIn(conclusion))
        self.wait(0.5)

# ---------- SCENE 5 ----------
class TransferEntryScene(Scene):
    def construct(self):
        set_scene_style(self, "5. Передача управления к оригинальному EP")

        mem = card(9.2, 4.8, "Процесс (виртуальная память)")
        mem_box = mem[0].move_to(ORIGIN).shift(DOWN*0.08)

        ep_box = section_block("EP (original entry point)", width=6.0, height=1.0, color=SECTION_COLORS[0]).move_to(UP*0.6)
        stub_box = section_block("stub (loader) — выполняется", width=6.0, height=1.0, color="#ffb86b").move_to(DOWN*0.8)

        self.play(FadeIn(mem))
        self.play(FadeIn(ep_box), FadeIn(stub_box))

        # стрела и подпись — всегда справа от стрелы, чтобы не наезжала на EP
        jmp = Arrow(stub_box.get_top(), ep_box.get_bottom(), buff=0.14, stroke_color=ACCENT).set_z_index(2)
        jmp_label = Text("jmp / transfer control", font_size=SMALL_SIZE, color=MUTED)
        jmp_label.next_to(jmp, RIGHT, buff=0.12)
        self.play(Create(jmp), FadeIn(jmp_label))

        final = Text("Оригинальная программа продолжает выполнение", font_size=TEXT_SIZE, color=WHITE).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(final))
        self.wait(0.8)
