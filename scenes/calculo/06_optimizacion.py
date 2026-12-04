"""Capítulo 6 — Optimización: procedimiento general y dos ejemplos resueltos."""

from manim import *

from animkit import BaseScene
from animkit import components as C
from animkit import theme as T


class ProcedimientoOptimizacion(BaseScene):
    def construct(self):
        self.chapter(6, "Optimización", "Encontrar el mejor valor posible")
        self.set_header("Procedimiento")

        items = [
            "Entiende el problema y haz un dibujo.",
            "Define las variables (con unidades).",
            "Escribe la función objetivo: lo que quieres maximizar o minimizar.",
            "Usa la restricción para dejarla en una sola variable.",
            "Determina el dominio válido de esa variable.",
            "Deriva e iguala a cero: obtén los puntos críticos.",
            "Verifica (2.ª derivada o extremos del dominio) y responde.",
        ]
        plan = C.steps(items, size=28, buff=0.28)
        C.place(plan)
        explanations = [
            "Visualizar la situación evita la mitad de los errores.",
            "Nombra cada cantidad que cambia.",
            "Es la cantidad que se pide optimizar: área, volumen, costo...",
            "Las condiciones del problema relacionan las variables entre sí.",
            "Las medidas físicas suelen exigir valores positivos y acotados.",
            "Los máximos y mínimos interiores ocurren donde f'(x) = 0.",
            "Confirma que es máximo o mínimo y contesta con unidades.",
        ]
        for row, msg in zip(plan, explanations, strict=True):
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=T.FAST)
            self.narrate(msg)
        self.pause(1)
        self.clear_all()


L = 12  # lado de la lámina (cm)
K = 0.3  # unidades de pantalla por cm


def volume(x: float) -> float:
    return x * (L - 2 * x) ** 2


class CajaSinTapa(BaseScene):
    def construct(self):
        self.set_header("Ejemplo 1: caja sin tapa")
        x = ValueTracker(1.0)

        # --- 1. Dibujo -----------------------------------------------------
        side = L * K
        sheet = Square(side, color=T.MUTED, fill_color=T.SURFACE, fill_opacity=1, stroke_width=2)
        sheet.move_to(LEFT * 3.6 + DOWN * 0.2)
        size_label = C.math(r"12\ \text{cm}", size=30, color=T.MUTED).next_to(sheet, UP, buff=0.2)

        def cut_squares():
            s, c, h = x.get_value() * K, sheet.get_center(), side / 2
            return VGroup(
                *(
                    Square(
                        s,
                        stroke_color=T.ACCENT,
                        fill_color=T.ACCENT,
                        fill_opacity=0.35,
                        stroke_width=2,
                    ).move_to(c + np.array([sx * (h - s / 2), sy * (h - s / 2), 0]))
                    for sx in (-1, 1)
                    for sy in (-1, 1)
                )
            )

        def folds():
            s = x.get_value() * K
            rect = Rectangle(
                width=side - 2 * s, height=side - 2 * s, color=T.SECONDARY, stroke_width=2
            )
            return DashedVMobject(rect, num_dashes=40).move_to(sheet.get_center())

        def sheet_labels():
            s, c, h = x.get_value() * K, sheet.get_center(), side / 2
            lx = C.math("x", size=30, color=T.ACCENT).next_to(
                c + np.array([-h + s / 2, h, 0]), UP, 0.1
            )
            lb = C.math("12 - 2x", size=30, color=T.SECONDARY).next_to(
                c + np.array([0, -h, 0]), DOWN, 0.15
            )
            return VGroup(lx, lb)

        self.play(FadeIn(sheet), Write(size_label))
        self.narrate("Con una lámina cuadrada de 12 cm se quiere hacer una caja sin tapa.")
        squares, fold, labels = (
            always_redraw(cut_squares),
            always_redraw(folds),
            always_redraw(sheet_labels),
        )
        self.play(FadeIn(squares), Create(fold), FadeIn(labels))
        self.narrate(
            "Cortamos un cuadrado de lado x en cada esquina y doblamos por las líneas punteadas."
        )

        # Caja en perspectiva (proyección oblicua) que depende de x
        KB = 0.3
        origin = np.array([1.0, -1.5, 0])

        def box_view():
            s = x.get_value()
            w, hgt = (L - 2 * s) * KB, s * KB
            ex, ey = RIGHT * w, UP * hgt
            ez = 0.45 * w * np.array([np.cos(PI / 5), np.sin(PI / 5), 0])
            o = origin
            opening = Polygon(
                o + ey,
                o + ex + ey,
                o + ex + ey + ez,
                o + ey + ez,
                stroke_color=T.PRIMARY,
                stroke_width=2,
                fill_color=T.BG,
                fill_opacity=1,
            )
            right_face = Polygon(
                o + ex,
                o + ex + ez,
                o + ex + ez + ey,
                o + ex + ey,
                stroke_color=T.PRIMARY,
                stroke_width=2,
                fill_color=T.PRIMARY,
                fill_opacity=0.25,
            )
            front = Polygon(
                o,
                o + ex,
                o + ex + ey,
                o + ey,
                stroke_color=T.PRIMARY,
                stroke_width=2,
                fill_color=T.PRIMARY,
                fill_opacity=0.45,
            )
            return VGroup(opening, right_face, front)

        box3d = always_redraw(box_view)
        vol = (
            VGroup(
                C.readout("V =", lambda: volume(x.get_value()), decimals=1, color=T.SUCCESS),
                C.math(r"\text{cm}^3", size=40),
            )
            .arrange(RIGHT, buff=0.15)
            .move_to(RIGHT * 3.4 + DOWN * 2.4)
        )
        self.play(FadeIn(box3d), FadeIn(vol))
        self.narrate("El volumen depende de x. Probemos varios cortes...", wait=0.3)
        self.play(x.animate.set_value(0.4), run_time=2.5)
        self.play(x.animate.set_value(4.5), run_time=4)
        self.play(x.animate.set_value(1.5), run_time=2.5)
        self.narrate("Cortes muy pequeños dan una caja plana; cortes grandes, una base diminuta.")
        self.dismiss(box3d, vol)

        # --- 2-5. Modelo --------------------------------------------------
        model = VGroup(
            VGroup(C.body("Altura:"), C.math("x", size=40)).arrange(RIGHT, buff=0.25),
            VGroup(C.body("Base:"), C.math(r"(12 - 2x) \times (12 - 2x)", size=40)).arrange(
                RIGHT, buff=0.25
            ),
            C.math(r"V(x) = x\,(12 - 2x)^2", size=46, color=T.PRIMARY),
            VGroup(C.body("Dominio:"), C.math(r"0 < x < 6", size=40)).arrange(RIGHT, buff=0.25),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        C.place(model, center=RIGHT * 3.3 + DOWN * 0.1, max_width=6.2)
        messages = [
            "Al doblar, la altura de la caja es x.",
            "A cada lado le quitamos dos cortes: la base mide 12 − 2x por 12 − 2x.",
            "Función objetivo: volumen = altura × área de la base.",
            "x debe ser positivo y menor que 6 (si no, no queda base).",
        ]
        for row, msg in zip(model, messages, strict=True):
            self.play(Write(row))
            self.narrate(msg)
        self.play(Create(C.box(model[2], T.PRIMARY)))
        self.pause()

        # --- Gráfica de V(x) ----------------------------------------------
        objective = model[2]
        self.dismiss(
            squares,
            fold,
            labels,
            sheet,
            size_label,
            model[0],
            model[1],
            model[3],
            *[m for m in self.mobjects if isinstance(m, SurroundingRectangle)],
        )
        self.play(objective.animate.scale(0.85).move_to(LEFT * 3.8 + UP * 2.0))

        axes = C.plane([0, 6, 1], [0, 140, 20], 6.0, 4.6).move_to(RIGHT * 3.4 + DOWN * 0.3)
        graph = axes.plot(volume, x_range=[0, 6], color=T.PRIMARY)
        x.set_value(0.2)
        dot = always_redraw(lambda: Dot(axes.i2gp(x.get_value(), graph), color=T.SECONDARY))
        stem = always_redraw(
            lambda: DashedLine(
                axes.c2p(x.get_value(), 0),
                axes.i2gp(x.get_value(), graph),
                color=T.SECONDARY,
                stroke_width=2,
            )
        )
        readouts = (
            VGroup(
                C.readout("x =", x.get_value, decimals=2, color=T.SECONDARY),
                C.readout("V(x) =", lambda: volume(x.get_value()), decimals=1, color=T.SUCCESS),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            .move_to(LEFT * 3.8 + DOWN * 0.2)
        )

        self.play(Create(axes), Create(graph), run_time=T.SLOW)
        self.add(stem, dot)
        self.play(FadeIn(readouts))
        self.play(x.animate.set_value(5.8), run_time=5, rate_func=linear)
        self.play(x.animate.set_value(2.3), run_time=2)
        self.narrate("Hay un máximo cerca de x = 2. Para hallarlo con exactitud, derivamos.")
        self.dismiss(readouts, dot, stem)

        # --- 6. Derivada ----------------------------------------------------
        chain = C.equation_chain(
            "V'(x)", [r"(12 - 2x)^2 - 4x\,(12 - 2x)", r"(12 - 2x)(12 - 6x)"], size=36, buff=0.3
        )
        C.place(chain, center=LEFT * 3.6 + DOWN * 0.1, max_width=6.4)
        self.play(Write(chain[0]))
        self.narrate("Regla del producto, con regla de la cadena para (12 − 2x)².")
        self.play(Write(chain[1]))
        self.narrate("Sacamos (12 − 2x) como factor común.")

        solve = VGroup(
            C.math(r"V'(x) = 0 \;\Rightarrow\;", size=36),
            C.math("x = 2", size=36, color=T.SUCCESS),
            C.text("o", 26),
            C.math("x = 6", size=36, color=T.ACCENT),
        ).arrange(RIGHT, buff=0.2)
        solve.next_to(chain, DOWN, buff=0.5).align_to(chain, LEFT)
        self.play(Write(solve))
        self.narrate(
            "x = 6 es el borde del dominio (la caja no tiene base, V = 0). Candidato: x = 2."
        )

        # --- 7. Verificación ---------------------------------------------
        self.dismiss(chain)
        self.play(solve.animate.next_to(objective, DOWN, buff=0.45).align_to(objective, LEFT))
        check = VGroup(
            C.math(r"V''(x) = 24x - 96", size=36),
            VGroup(C.math(r"V''(2) = -48 < 0", size=36), C.text("⇒ máximo", 26, T.SUCCESS)).arrange(
                RIGHT, buff=0.25
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        check.next_to(solve, DOWN, buff=0.45).align_to(objective, LEFT)
        self.play(Write(check[0]))
        self.play(Write(check[1]))
        self.narrate(
            "La segunda derivada es negativa en x = 2: la curva es ∩, así que es un máximo."
        )

        peak = Dot(axes.c2p(2, 128), color=T.SUCCESS, radius=0.1)
        peak_label = C.math("(2,\\ 128)", size=32, color=T.SUCCESS).next_to(peak, UP, buff=0.15)
        guides = axes.get_lines_to_point(axes.c2p(2, 128), color=T.SUCCESS)
        self.play(FadeIn(peak, scale=0.5), Create(guides), Write(peak_label))

        answer = C.card(
            VGroup(
                C.text("Cortar cuadrados de 2 cm", 28),
                C.math(r"V_{\max} = 2\,(12 - 4)^2 = 128\ \text{cm}^3", size=38, color=T.SUCCESS),
            ).arrange(DOWN, buff=0.2),
            T.SUCCESS,
            pad=0.3,
        )
        answer.next_to(check, DOWN, buff=0.5).align_to(objective, LEFT)
        self.play(FadeIn(answer, shift=UP * 0.2))
        self.narrate("Respuesta: cortes de 2 cm dan la caja de máximo volumen, 128 cm³.")
        self.clear_all()


class CercaRectangular(BaseScene):
    def construct(self):
        self.set_header("Ejemplo 2: cerca junto a un río")
        x = ValueTracker(10.0)
        K = 0.05
        top_left = np.array([-6.2, 1.4, 0])

        river = Rectangle(
            width=6.8, height=0.6, stroke_width=0, fill_color=T.PRIMARY, fill_opacity=0.25
        )
        river.move_to(top_left + RIGHT * 3.2 + UP * 0.3)
        waves = VGroup(
            *(
                FunctionGraph(
                    lambda t, k=k: 0.05 * np.sin(5 * t + k),
                    x_range=[-6.5, 0.3],
                    color=T.PRIMARY,
                    stroke_width=2,
                ).shift(UP * (1.55 + 0.18 * k))
                for k in range(3)
            )
        )
        river_label = (
            C.text("río", 24, T.PRIMARY).next_to(river, UP, buff=0.1).align_to(river, RIGHT)
        )

        def field():
            xv = x.get_value()
            w, h = (100 - 2 * xv) * K, xv * K
            tl = top_left
            tr, bl = tl + RIGHT * w, tl + DOWN * h
            br = bl + RIGHT * w
            area = Polygon(tl, tr, br, bl, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.15)
            fence = VMobject(stroke_color=T.SECONDARY, stroke_width=5).set_points_as_corners(
                [tl, bl, br, tr]
            )
            lx = C.math("x", size=32, color=T.SECONDARY).next_to(Line(tl, bl), LEFT, buff=0.15)
            ly = C.math("y", size=32, color=T.SECONDARY).next_to(Line(bl, br), DOWN, buff=0.15)
            return VGroup(area, fence, lx, ly)

        plot = always_redraw(field)
        readouts = VGroup(
            C.readout("x =", x.get_value, decimals=1, color=T.SECONDARY, size=34),
            C.readout(
                "y =", lambda: 100 - 2 * x.get_value(), decimals=1, color=T.SECONDARY, size=34
            ),
            C.readout(
                "A =",
                lambda: x.get_value() * (100 - 2 * x.get_value()),
                decimals=0,
                color=T.SUCCESS,
                size=34,
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        readouts.move_to(LEFT * 4.6 + DOWN * 2.0)

        self.play(FadeIn(river), Create(waves), FadeIn(river_label))
        self.play(FadeIn(plot), FadeIn(readouts))
        self.narrate(
            "Tenemos 100 m de cerca para un terreno rectangular. El lado del río no se cerca."
        )
        self.play(x.animate.set_value(40), run_time=4)
        self.play(x.animate.set_value(15), run_time=3)
        self.narrate("Al cambiar x cambia la forma del terreno... y también su área.")

        steps = VGroup(
            C.math(r"2x + y = 100", size=38),
            C.math(r"\Rightarrow\; y = 100 - 2x", size=38),
            C.math(r"A = x\,y = x\,(100 - 2x)", size=38),
            C.math(r"A(x) = 100x - 2x^2", size=40, color=T.PRIMARY),
            C.math(r"A'(x) = 100 - 4x = 0 \;\Rightarrow\; x = 25", size=38),
            VGroup(C.math(r"A''(x) = -4 < 0", size=38), C.text("⇒ máximo", 26, T.SUCCESS)).arrange(
                RIGHT, buff=0.25
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        C.place(steps, center=RIGHT * 3.5 + DOWN * 0.1, max_width=6.4)
        messages = [
            "Restricción: la cerca cubre dos lados x y un lado y.",
            "Despejamos y para quedarnos con una sola variable.",
            "Función objetivo: el área del rectángulo.",
            ("Dominio: 0 < x < 50.", "Dominio: equis debe estar entre cero y cincuenta."),
            "Derivamos e igualamos a cero.",
            "A'' < 0 en todo punto: la parábola abre hacia abajo, es un máximo.",
        ]
        for row, msg in zip(steps, messages, strict=True):
            self.play(Write(row))
            self.narrate(msg)

        self.play(x.animate.set_value(25), run_time=2)
        self.play(Indicate(readouts[2], color=T.SUCCESS))
        answer = C.math(
            r"x = 25\ \text{m},\quad y = 50\ \text{m},\quad A_{\max} = 1250\ \text{m}^2",
            size=36,
            color=T.SUCCESS,
        )
        C.place(answer, center=RIGHT * 3.5 + DOWN * 2.75, max_width=6.6)
        self.play(FadeOut(steps[:3]), steps[3:].animate.shift(UP * 2.0))
        self.play(Write(answer), Create(C.box(answer, T.SUCCESS, buff=0.15)))
        self.narrate("Respuesta: lados de 25 m y 50 m, con área máxima de 1250 m².")
        self.clear_all()
