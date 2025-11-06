# smoke_packer_anim_nolatex.py
# Версия без LaTeX: используется только Text (Pango), никаких Title/Tex/MathTex
from manim import *

def section_rect(label, width=3.5, height=0.8, color=BLUE_D):
    rect = RoundedRectangle(corner_radius=0.08, width=width, height=height, color=color)
    txt = Text(label, font_size=24)
    grp = VGroup(rect, txt)
    txt.move_to(rect.get_center())
    return grp

def arrow_with_label(start_mobj, end_mobj, label_text, buff=0.1):
    arr = Arrow(start_mobj.get_right(), end_mobj.get_left(), buff=buff, max_tip_length_to_length_ratio=0.08)
    lbl = Text(label_text, font_size=20).next_to(arr, UP, buff=0.05)
    return VGroup(arr, lbl)

class OriginalProgramScene(Scene):
    def construct(self):
        title = Text("1. Получение исходной (неупакованной) программы", font_size=36).to_edge(UP)
        self.play(FadeIn(title))

        ide_box = RoundedRectangle(width=11, height=4, corner_radius=0.12).to_edge(DOWN)
        ide_label = Text("MSVC / Toolchain: source → build → exe", font_size=20).move_to(ide_box.get_top() + DOWN*0.3)
        self.play(Create(ide_box), Write(ide_label))

        sec_text = section_rect(".text (code)", width=4.5).move_to(LEFT*3 + UP*0.5)
        sec_rdata = section_rect(".rdata (imports/consts)", width=3.8).next_to(sec_text, DOWN, buff=0.2)
        sec_data  = section_rect(".data (globals)", width=2.8).next_to(sec_rdata, DOWN, buff=0.2)
        sec_rsrc  = section_rect(".rsrc (resources)", width=2.2).next_to(sec_data, DOWN, buff=0.2)

        self.play(FadeIn(sec_text), FadeIn(sec_rdata), FadeIn(sec_data), FadeIn(sec_rsrc))

        bin_box = RoundedRectangle(width=3, height=4, corner_radius=0.08).to_edge(RIGHT)
        bin_label = Text("exe (raw binary)", font_size=18).next_to(bin_box, UP)
        a1 = arrow_with_label(sec_text,  bin_box, "code → PE sections")
        a2 = arrow_with_label(sec_rdata, bin_box, "imports/constants")
        grp = VGroup(a1, a2).arrange(DOWN, center=False).move_to(RIGHT*0.2 + UP*0.4)

        self.play(Create(bin_box), Write(bin_label),
                  Create(a1[0]), Write(a1[1]), Create(a2[0]), Write(a2[1]))

        note = Text("Файл — набор секций, адресов и таблиц (символически)", font_size=18).to_edge(DOWN)
        self.play(Write(note))
        self.wait(1)

class PackingTransformationScene(Scene):
    def construct(self):
        title = Text("2. Упаковка (симуляция): преобразования в файле", font_size=36).to_edge(UP)
        self.play(FadeIn(title))

        orig = VGroup(
            section_rect(".text", 3.8).shift(LEFT*4 + UP*1.2),
            section_rect(".rdata", 3.0).shift(LEFT*4 + DOWN*0.2),
            section_rect(".data", 2.4).shift(LEFT*4 + DOWN*1.6),
        )
        for o in orig:
            self.play(FadeIn(o), run_time=0.2)

        packed_blob = RoundedRectangle(width=4.4, height=3.6)
        packed_label = Text("UPX-like container\n(compressed blob + stub)", font_size=18).next_to(packed_blob, UP)
        packed_blob.move_to(RIGHT*3)
        self.play(Create(packed_blob), Write(packed_label))

        for i, sec in enumerate(orig):
            arrow = DashedLine(sec.get_right(), packed_blob.get_left() + UP*(0.8 - 0.9*i))
            tag = Text(f"часть {i+1} → packed", font_size=18).next_to(arrow, UP, buff=0.05)
            self.play(Create(arrow), Write(tag), run_time=0.25)

        stub    = section_rect("stub (loader)", width=3.6, height=0.7).move_to(RIGHT*3 + UP*0.9)
        payload = section_rect("compressed payload", width=3.6, height=1.4).next_to(stub, DOWN, buff=0.15)
        self.play(FadeIn(stub), FadeIn(payload))

        link = arrow_with_label(payload, orig[0], "contains compressed .text/.data")
        self.play(Create(link[0]), Write(link[1]))
        self.wait(0.5)

class PackedRuntimeScene(Scene):
    def construct(self):
        title = Text("3. Запуск упакованной программы — распаковка в памяти", font_size=36).to_edge(UP)
        self.play(FadeIn(title))

        on_disk = section_rect("packed.exe (on disk)", width=4.6).shift(LEFT*4 + UP*1)
        self.play(FadeIn(on_disk))

        mem_box = RoundedRectangle(width=6, height=4)
        mem_label = Text("Память процесса (виртуальное)", font_size=20).next_to(mem_box, UP)
        mem_box.move_to(RIGHT*2)
        self.play(Create(mem_box), Write(mem_label))

        arrow = Arrow(on_disk.get_right(), mem_box.get_left(), buff=0.1)
        self.play(Create(arrow))

        compressed = section_rect("compressed payload", width=3.4, height=1.0).move_to(on_disk.get_right()+RIGHT*1.2)
        stub = section_rect("stub (loader)", width=2.6, height=0.7).next_to(compressed, DOWN, buff=0.2)
        self.play(FadeIn(compressed), FadeIn(stub))

        mem_slot_text = Rectangle(width=4.8, height=0.9).move_to(RIGHT*2 + UP*1.0)
        mem_slot_code = Rectangle(width=4.8, height=0.9).move_to(RIGHT*2 + DOWN*0.1)
        mem_slot_data = Rectangle(width=4.8, height=0.9).move_to(RIGHT*2 + DOWN*1.2)
        self.play(Create(mem_slot_text), Create(mem_slot_code), Create(mem_slot_data))

        mover = compressed.copy()
        self.play(mover.animate.move_to(mem_slot_code.get_center()))
        decompress_label = Text("распаковка → original .text", font_size=20).next_to(mem_slot_code, UP, buff=0.05)
        decompr = section_rect(".text (decompressed)", width=4.6, height=0.9).move_to(mem_slot_code.get_center())
        self.play(Transform(mover, decompr), Write(decompress_label))
        stub_act = Text("stub: пишет байты, фиксирует EP", font_size=18).next_to(stub, DOWN, buff=0.05)
        self.play(Write(stub_act))
        self.wait(0.5)

class ChecksScene(Scene):
    def construct(self):
        title = Text("4. Промежуточные проверки в процессе распаковки", font_size=36).to_edge(UP)
        self.play(FadeIn(title))

        timeline = Line(LEFT*5, RIGHT*5).shift(UP*0.5)
        self.play(Create(timeline))
        steps = ["start (stub)", "check: license", "check: password", "check: anti-debug", "restore EP"]
        dots = VGroup(*[Dot(point=timeline.point_from_proportion(i/(len(steps)-1))).scale(1.1) for i in range(len(steps))])
        labels = VGroup(*[Text(s, font_size=20).next_to(dots[i], DOWN, buff=0.1) for i,s in enumerate(steps)])
        for d,l in zip(dots, labels):
            self.play(FadeIn(d), Write(l), run_time=0.2)

        gate = Rectangle(width=2.6, height=1.2).next_to(dots[2], UP, buff=0.6)
        gate_label = Text("Anti-debug (soft check)", font_size=18).move_to(gate.get_center())
        self.play(Create(gate), Write(gate_label))

        # Вместо MathTex используем юникод ✔ и ✖
        mark = Text("✔", font_size=48).next_to(gate, RIGHT, buff=0.3)
        cross = Text("✖", font_size=48).next_to(gate, RIGHT, buff=0.3)
        self.play(FadeIn(mark))
        self.wait(0.4)
        self.play(ReplacementTransform(mark, cross))
        self.wait(0.4)
        self.play(ReplacementTransform(cross, Text("✔", font_size=48).next_to(gate, RIGHT, buff=0.3)))
        self.wait(0.3)

        conclusion = Text("При успешных проверках — распаковка и переход к оригинальному EP", font_size=20).to_edge(DOWN)
        self.play(Write(conclusion))
        self.wait(0.5)

class TransferEntryScene(Scene):
    def construct(self):
        title = Text("5. Передача управления → оригинальный EP", font_size=36).to_edge(UP)
        self.play(FadeIn(title))

        mem = RoundedRectangle(width=6, height=3.8)
        mem_label = Text("Процесс (виртуальная память)", font_size=20).next_to(mem, UP)
        mem.move_to(ORIGIN)
        self.play(Create(mem), Write(mem_label))

        ep_box = section_rect("EP (original entry point)", width=4.6).move_to(UP*0.6)
        stub_box = section_rect("stub (loader) — выполняется", width=4.6).move_to(DOWN*0.8)
        self.play(FadeIn(ep_box), FadeIn(stub_box))

        arrow = Arrow(stub_box.get_top(), ep_box.get_bottom(), buff=0.1)
        arrow_label = Text("jmp / transfer control", font_size=20).next_to(arrow, RIGHT, buff=0.05)
        self.play(Create(arrow), Write(arrow_label))

        final = Text("Оригинальная программа выполняется как будто она всегда была на месте", font_size=20).to_edge(DOWN)
        self.play(Write(final))
        self.wait(0.6)
