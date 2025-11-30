from manim import *

# -------- стиль/цвета --------
BG = "#0b1021"
EDGE = "#cfd6e4"

LEFT_STROKE   = "#7ec2ff"   # голубая рамка левого блока
MID_STROKE    = "#ffb25a"   # оранжевая рамка среднего
RIGHT_STROKE  = "#c2a4ff"   # лиловая рамка правого

TEXT_COLOR    = WHITE
SUBTLE        = "#d7e2ff"

TITLE_FS = 25
LABEL_FS = 20
SMALL_FS = 15
HEX_FS   = 15

T_FAST = 0.8
T_MED  = 1.2

def title(text: str):
    return Text(text, font_size=TITLE_FS, color=TEXT_COLOR)

def frame(w, h, stroke, title_text):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.2,
                           stroke_color=stroke, fill_opacity=0, stroke_width=4)
    ttl = title(title_text).next_to(box, UP, buff=0.2)
    return VGroup(box, ttl)

def pill(label, w, h, stroke="#9aa4b2", fill="#1b2239"):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.15,
                         stroke_color=stroke, fill_color=fill, fill_opacity=1)
    t = Text(label, font_size=LABEL_FS, color=TEXT_COLOR)
    if t.width > w - 0.3:
        t.scale_to_fit_width(w - 0.3)
    t.move_to(r.get_center())
    return VGroup(r, t)

class UPXIntro(Scene):
    def construct(self):
        self.camera.background_color = BG

        # ---- три основные рамки колонок (уже и ближе к центру) ----
        # ширина ~5.8, высота ~6 — спокойно влезают в кадр 16:9
        left  = frame(4, 6.0, LEFT_STROKE,  "Исходное приложение (PE)")
        mid   = frame(4, 6.0, MID_STROKE,   "UPX Упаковщик")
        right = frame(4, 6.0, RIGHT_STROKE, "Упакованное приложение")

        # расположение: слева, центр, справа — без наложений
        left.move_to(LEFT*4.4 + DOWN*0.1)
        mid.move_to(DOWN*0.1)
        right.move_to(RIGHT*4.4 + DOWN*0.1)

        for grp in (left, mid, right):
            self.play(Create(grp[0], run_time=T_FAST),
                      FadeIn(grp[1], run_time=T_FAST))
        self.wait(0.2)

        # >>> КАРТИНКА В БЛОКЕ "UPX Упаковщик" <<<
        mid_box = mid[0]

        img = ImageMobject("upx.png")  # <-- сюда подставь своё имя файла
        img.scale(2)  # подгон по высоте

        # чтобы не вылезала по ширине
        if img.width > mid_box.width - 0.3:
            img.scale_to_fit_width(mid_box.width - 0.3)

        img.move_to(mid_box.get_center() + DOWN * 0.1)

        # показываем картинку ДО UPX0/1/2
        self.play(FadeIn(img, run_time=T_MED))
        # <<< конец блока с картинкой >>>

        # ---- содержимое левого блока (.text + hex + "остальные секции") ----
        left_box = left[0]

        # область .text поменьше, чтобы точно влезала внутрь рамки
        text_area = RoundedRectangle(
            width=3, height=2.8, corner_radius=0.12,
            stroke_color="#8fd18b", fill_opacity=0
        ).move_to(left_box.get_center() + UP*1.0)

        text_title = Text(".text", font_size=LABEL_FS, color=TEXT_COLOR)\
            .next_to(text_area, UP, buff=0.12)

        hex_str = (
            "7A 1F C3 8E 42 AD 91 6B\n"
            "F4 3C 57 02 D9 A1 6E B7\n"
            "8B 44 1A EF 75 29 CC 93\n"
            "D1 6F 8C 34 AA 50 12 FE\n"
            "39 D7 B2 0E 6C 84 F1 5A\n"
            "E3 9A 27 4D 58 C8 73 11\n"
            "BC F5 03 9E 24 67 A9 D2\n"
            "4F 80 5C EB 3B 16 DA 7C"
        )

        # Разбиваем на строки и байты
        lines = hex_str.strip().splitlines()
        rows = len(lines)
        cols = max(len(line.split()) for line in lines)  # должно быть 8

        # Немного отступов внутри прямоугольника
        margin_x = 0.2
        margin_y = 0.2

        cell_w = (text_area.width - 2 * margin_x) / cols
        cell_h = (text_area.height - 2 * margin_y) / rows

        byte_texts = VGroup()

        # Верхний левый угол области .text
        ul = text_area.get_corner(UL)

        for r, line in enumerate(lines):
            bytes_in_line = line.split()
            for c, byte in enumerate(bytes_in_line):
                t = Text(byte, font_size=HEX_FS, color=TEXT_COLOR, font="Consolas")
                # поджимаем, если вдруг не влезет в ячейку
                if t.width > cell_w * 0.9:
                    t.scale_to_fit_width(cell_w * 0.9)

                x = ul[0] + margin_x + cell_w * (c + 0.5)
                y = ul[1] - margin_y - cell_h * (r + 0.5)
                t.move_to([x, y, 0])

                byte_texts.add(t)

        other = pill("Остальные секции",
                     w=3, h=1.1,
                     stroke="#b8c0d0", fill="#111624")
        other.move_to(left_box.get_center() + DOWN*1.3)

        # стрелка "Точка входа"
        ep_tip = text_area.get_left() + UP*1.2 + RIGHT*0.35
        ep_arrow = Arrow(
            start=ep_tip + UP*0.45 + LEFT*0.28,
            end=ep_tip,
            buff=0,
            stroke_width=6,
            color=YELLOW
        )
        ep_label = Text("Точка входа", font_size=SMALL_FS, color=YELLOW)\
            .next_to(ep_arrow, UP, buff=0.05)

        self.play(Create(text_area, run_time=T_FAST),
                  FadeIn(text_title, run_time=T_FAST))

        # Появление всех байтов в .text
        self.play(
            LaggedStart(
                *[Write(bt) for bt in byte_texts],
                lag_ratio=0.02,
                run_time=2.0
            )
        )
        self.wait(0.3)

        self.play(Create(ep_arrow, run_time=T_FAST),
                  FadeIn(ep_label, run_time=T_FAST))
        self.play(FadeIn(other, run_time=T_FAST))
        self.wait(0.6)

        # ---- правый блок: сначала пустой ----
        self.wait(1.0)

        # ---- затем три блока UPX0 / UPX1 / UPX2 внутри правого ----
        right_box = right[0]

        # UPX0 и UPX2 как раньше — текст внутри
        upx0 = pill("UPX0", w=3, h=1.1,
                    stroke="#b8b9c9", fill="#1a2136")

        upx2 = pill("UPX2", w=3, h=1.1,
                    stroke="#ffc27a", fill="#2a1f12")

        # UPX1: только рамка, текст сверху
        upx1_rect = RoundedRectangle(
            width=3, height=2, corner_radius=0.15,
            stroke_color="#9be0d3", fill_color="#142429", fill_opacity=1
        )
        upx1_label = Text("UPX1", font_size=LABEL_FS, color=TEXT_COLOR)\
            .next_to(upx1_rect, UP, buff=0.08)
        upx1 = VGroup(upx1_rect, upx1_label)

        # расположение в колонку
        col = VGroup(upx0, upx1, upx2).arrange(DOWN, buff=0.3)
        col.move_to(right_box.get_center() + DOWN*0.3)

        # анимация появления
        for b in (upx0, upx1, upx2):
            rect = b[0]
            self.play(Create(rect, run_time=T_MED))
            if len(b) > 1:
                txt = b[1]
                self.play(Write(txt, run_time=T_MED))
            self.wait(0.3)

        # ---- ТЕПЕРЬ уже упаковываем байты (жёлтые квадраты) ----
        pack_icons = VGroup()
        for bt in byte_texts:
            icon = Square(
                side_length=0.18,
                stroke_color=YELLOW,
                fill_color=YELLOW,
                fill_opacity=0.9
            ).set_z_index(3)
            icon.move_to(bt.get_center() + UP * 0.03)
            pack_icons.add(icon)

        self.play(
            LaggedStart(
                *[FadeIn(ic) for ic in pack_icons],
                lag_ratio=0.01,
                run_time=2.0
            )
        )
        self.wait(0.5)

        #Центр блока "UPX Упаковщик"
        upx_center = mid_box.get_center()

        # Поочередный полёт всех квадратиков в упаковщик + смена цвета на оранжевый
        for icon in pack_icons:
            self.play(
                icon.animate
                    .move_to(upx_center)
                    .set_fill(MID_STROKE, 1.0)    # оранжевая заливка
                    .set_stroke(MID_STROKE, 2.5), # оранжевая рамка
                run_time=0.05
            )
        self.wait(1.0)

        # === ИЗ УПАКОВЩИКА В UPX1: формируем 2 строки ===

        # Берём первые 2 строки исходного hex
        first_lines = lines[:2]
        rows_upx1 = len(first_lines)  # 2
        cols_upx1 = 8  # по 8 байт в строке

        # Геометрия области внутри прямоугольника UPX1
        margin_x2 = 0.2
        margin_y2 = 0.3
        cell_w2 = (upx1_rect.width - 2 * margin_x2) / cols_upx1
        height_for_rows = upx1_rect.height * 0.55
        cell_h2 = (height_for_rows - 2 * margin_y2) / rows_upx1

        ul2 = upx1_rect.get_corner(UL)

        row_spacing_k = 1.2  # коэффициент расстояния между строками (1.0 = впритык, 1.2–1.3 комфортно)

        target_positions = []
        for r in range(rows_upx1):
            for c in range(cols_upx1):
                x2 = ul2[0] + margin_x2 + cell_w2 * (c + 0.5)
                y2 = ul2[1] - margin_y2 - cell_h2 * (r + 0.5) * row_spacing_k
                target_positions.append([x2, y2, 0])

        # Плоский список первых 16 байт (2 строки по 8)
        flat_bytes = []
        for line in first_lines:
            flat_bytes.extend(line.split())

        # Берём столько квадратиков, сколько байт (16)
        icons_for_upx1 = pack_icons[:len(flat_bytes)]

        # 1) Оранжевые квадраты вылетают из упаковщика и раскладываются в 2 строки в UPX1
        for icon, pos in zip(icons_for_upx1, target_positions):
            icon.set_z_index(5)  # второй слой, поверх всего
            self.play(
                icon.animate.move_to(pos),
                run_time=0.08,
            )

        # 2) На этих местах прорисовываем байты (2 строки)
        upx1_bytes_texts = VGroup()
        for byte, pos in zip(flat_bytes, target_positions):
            t = Text(byte, font_size=HEX_FS, color=TEXT_COLOR, font="Consolas")
            if t.width > cell_w2 * 0.9:
                t.scale_to_fit_width(cell_w2 * 0.9)
            t.move_to(pos)
            upx1_bytes_texts.add(t)

        self.play(
            LaggedStart(
                *[Write(t) for t in upx1_bytes_texts],
                lag_ratio=0.02,
                run_time=1.4,
            )
        )

        # 3) Все квадраты исчезают, остаются только числа
        self.play(FadeOut(pack_icons, run_time=0.4))
        self.wait(0.6)

        # 4) Под двумя строками в UPX1 появляется нужная картинка
        upx1_inner_center = upx1_rect.get_center()

        img_upx1 = ImageMobject("UPX0.png")  # <- положи файл рядом и переименуй как нужно
        img_upx1.scale_to_fit_width(upx1_rect.width * 0.9)

        # Сдвигаем картинку чуть вниз относительно центра UPX1,
        # чтобы она была под двумя строками
        img_upx1.move_to(upx1_inner_center + DOWN * 0.45)

        self.play(FadeIn(img_upx1, run_time=0.8))
        self.wait(1.2)

        # === Анимация для UPX0: превращаем "UPX0" в "?? ?? ...", добавляем подпись сверху ===

        # исходный текст внутри UPX0 (то, что мы писали через pill)
        upx0_inner_label = upx0[1]
        upx0_rect = upx0[0]

        # новый текст-строка из 16 "??"
        upx0_bytes_text = Text(
            "?? " * 8,
            font_size=HEX_FS,
            color=TEXT_COLOR,
            font="Consolas"
        )
        upx0_bytes_text.scale_to_fit_width(upx0_rect.width * 0.9)
        upx0_bytes_text.move_to(upx0_rect.get_center())

        # подпись над блоком: "UPX0 неинициализированные данные"
        # Две строки над UPX0: "UPX0" и "неинициализированные данные"
        upx0_header_line1 = Text(
            "UPX0",
            font_size=LABEL_FS,
            color=TEXT_COLOR,
        )
        upx0_header_line2 = Text(
            "неинициализированные данные",
            font_size=SMALL_FS,  # можно LABEL_FS, если хочешь одинаковый размер
            color=TEXT_COLOR,
        )

        # Собираем их в вертикальную группу, центр по X общий
        upx0_header = VGroup(upx0_header_line1, upx0_header_line2).arrange(
            DOWN,
            buff=0.05,  # расстояние между строками
            center=True  # выравнивание по центру
        )

        # Ставим весь заголовок над прямоугольником UPX0
        upx0_header.next_to(upx0_rect, UP, buff=0.15)

        # 1) Убираем старую надпись "UPX0" внутри блока
        self.play(FadeOut(upx0_inner_label, run_time=0.4))

        # 2) Появляется строка "?? ?? ?? ..."
        self.play(Write(upx0_bytes_text, run_time=1.0))

        # 3) Над блоком выезжает пояснение
        self.play(FadeIn(upx0_header, run_time=0.6))

        self.wait(0.8)

        # === Анимация для UPX2: выносим надпись вверх и вставляем картинку внутрь ===

        upx2_rect = upx2[0]
        upx2_inner_label = upx2[1]

        # Надпись НАД блоком
        upx2_header = Text(
            "UPX2",
            font_size=LABEL_FS,
            color=TEXT_COLOR,
        )
        upx2_header.next_to(upx2_rect, UP, buff=0.05)

        # Картинка внутри UPX2
        img_upx2 = ImageMobject("UPX2.png")  # <- название своего файла
        img_upx2.scale_to_fit_width(upx2_rect.width * 0.9)
        # чуть ниже центра, чтобы смотрелось приятно
        img_upx2.move_to(upx2_rect.get_center() + DOWN * 0.02)

        # 1) Убираем старую надпись "UPX2" внутри рамки
        self.play(FadeOut(upx2_inner_label, run_time=0.4))

        # 2) Появляется картинка ВНУТРИ блока
        self.play(FadeIn(img_upx2, run_time=0.8))

        # 3) Появляется надпись "UPX2" над блоком
        self.play(FadeIn(upx2_header, run_time=0.6))

        self.wait(0.8)