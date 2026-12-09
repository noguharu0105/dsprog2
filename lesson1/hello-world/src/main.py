from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors.ORANGE
    color: ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors.BLUE_GREY_100
    color: ft.Colors.BLACK


@ft.control
class CalculatorApp(ft.Container):

    def init(self):
        self.reset()

        self.width = 400
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        self.scientific_mode = False
        self.degrees = True

        self.expression = ""
        self.pending_scientific = None

        # 計算式表示
        self.expression_text = ft.Text(
            value="",
            color="#888888",
            size=16,
        )

        # 計算結果表示
        self.result = ft.Text(
            value="0",
            color=ft.Colors.WHITE,
            size=30,
        )

        # 科学計算ボタン
        self.scientific_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(controls=[
                    ExtraActionButton(content="sin", on_click=self.button_clicked),
                    ExtraActionButton(content="cos", on_click=self.button_clicked),
                    ExtraActionButton(content="tan", on_click=self.button_clicked),
                    ExtraActionButton(content="√", on_click=self.button_clicked),
                ]),
                ft.Row(controls=[
                    ExtraActionButton(content="x²", on_click=self.button_clicked),
                    ExtraActionButton(content="x³", on_click=self.button_clicked),
                    ExtraActionButton(content="log", on_click=self.button_clicked),
                    ExtraActionButton(content="ln", on_click=self.button_clicked),
                ]),
                ft.Row(controls=[
                    ExtraActionButton(content="1/x", on_click=self.button_clicked),
                    ExtraActionButton(content="n!", on_click=self.button_clicked),
                    ExtraActionButton(content="π", on_click=self.button_clicked),
                    ExtraActionButton(content="e", on_click=self.button_clicked),
                ]),
                ft.Row(controls=[
                    ExtraActionButton(content="DEG", on_click=self.toggle_angle_mode),
                    ExtraActionButton(content="SCI OFF", on_click=self.toggle_scientific),
                ]),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ActionButton(content="SCI", on_click=self.toggle_scientific),
                    ]
                ),

                ft.Row(
                    controls=[self.expression_text],
                    alignment=ft.MainAxisAlignment.END,
                ),

                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                self.scientific_panel,

                ft.Row(controls=[
                    ExtraActionButton(content="AC", on_click=self.button_clicked),
                    ExtraActionButton(content="+/-", on_click=self.button_clicked),
                    ExtraActionButton(content="%", on_click=self.button_clicked),
                    ActionButton(content="÷", on_click=self.button_clicked),
                ]),

                ft.Row(controls=[
                    DigitButton(content="7", on_click=self.button_clicked),
                    DigitButton(content="8", on_click=self.button_clicked),
                    DigitButton(content="9", on_click=self.button_clicked),
                    ActionButton(content="×", on_click=self.button_clicked),
                ]),

                ft.Row(controls=[
                    DigitButton(content="4", on_click=self.button_clicked),
                    DigitButton(content="5", on_click=self.button_clicked),
                    DigitButton(content="6", on_click=self.button_clicked),
                    ActionButton(content="-", on_click=self.button_clicked),
                ]),

                ft.Row(controls=[
                    DigitButton(content="1", on_click=self.button_clicked),
                    DigitButton(content="2", on_click=self.button_clicked),
                    DigitButton(content="3", on_click=self.button_clicked),
                    ActionButton(content="+", on_click=self.button_clicked),
                ]),

                ft.Row(controls=[
                    DigitButton(content="0", expand=2, on_click=self.button_clicked),
                    DigitButton(content=".", on_click=self.button_clicked),
                    ActionButton(content="=", on_click=self.button_clicked),
                ]),
            ]
        )

    # リセット
    def reset(self):
        self.operator = None
        self.operand1 = None
        self.new_operand = True
        self.expression = ""
        self.pending_scientific = None

    # 科学計算モード切り替え
    def toggle_scientific(self, e):
        self.scientific_mode = not self.scientific_mode
        self.scientific_panel.visible = self.scientific_mode
        self.update()

    # DEG / RAD 切り替え
    def toggle_angle_mode(self, e):
        self.degrees = not self.degrees

        self.scientific_panel.controls[3].controls[0].content = (
            "DEG" if self.degrees else "RAD"
        )

        self.update()

    # 数値の表示形式
    def format_number(self, num):
        if isinstance(num, float):
            if not math.isfinite(num):
                return "Error"

            if num.is_integer():
                return str(int(num))

            return f"{num:.10g}"

        return str(num)

    # 科学計算
    def scientific_calculate(self, data, num):

        if data == "sin":
            if self.degrees:
                num = math.radians(num)
            return math.sin(num)

        elif data == "cos":
            if self.degrees:
                num = math.radians(num)
            return math.cos(num)

        elif data == "tan":
            if self.degrees:
                num = math.radians(num)

            if abs(math.cos(num)) < 1e-12:
                raise ValueError

            return math.tan(num)

        elif data == "√":
            return math.sqrt(num)

        elif data == "x²":
            return num ** 2

        elif data == "x³":
            return num ** 3

        elif data == "log":
            return math.log10(num)

        elif data == "ln":
            return math.log(num)

        elif data == "1/x":
            return 1 / num

        elif data == "n!":
            if num < 0 or not num.is_integer() or num > 170:
                raise ValueError

            return math.factorial(int(num))

        elif data == "π":
            return math.pi

        elif data == "e":
            return math.e

    # ボタン処理
    def button_clicked(self, e):

        data = e.control.content

        if self.result.value == "Error" and data != "AC":
            self.reset()
            self.result.value = "0"
            self.expression_text.value = ""

        if data == "AC":
            self.reset()
            self.result.value = "0"
            self.expression_text.value = ""

        elif data in (
            "0", "1", "2", "3", "4",
            "5", "6", "7", "8", "9", "."
        ):

            if self.new_operand:
                self.result.value = data
                self.new_operand = False

            else:
                if data == "." and "." in self.result.value:
                    return

                self.result.value += data

        elif data in ("+", "-", "×", "÷"):

            if self.operator is not None and not self.new_operand:
                self.calculate_result()

            self.operand1 = float(self.result.value)

            self.operator = {
                "×": "*",
                "÷": "/",
            }.get(data, data)

            self.expression_text.value = (
                f"{self.result.value} {data}"
            )

            self.new_operand = True

        elif data == "=":

            if self.pending_scientific is not None:
                self.calculate_scientific_result()

            elif self.operator is not None:
                self.expression_text.value = (
                    f"{self.expression_text.value} {self.result.value} ="
                )
                self.calculate_result()
                self.operator = None

        elif data in (
            "sin", "cos", "tan", "√",
            "x²", "x³", "log", "ln",
            "1/x", "n!", "π", "e"
        ):

            if data in ("π", "e"):
                self.result.value = str(
                    self.format_number(
                        math.pi if data == "π" else math.e
                    )
                )
                self.new_operand = True

            else:
                num = float(self.result.value)

                symbols = {
                    "sin": "sin",
                    "cos": "cos",
                    "tan": "tan",
                    "√": "√",
                    "x²": "²",
                    "x³": "³",
                    "log": "log",
                    "ln": "ln",
                    "1/x": "1/",
                    "n!": "!",
                }

                if data in ("x²", "x³", "n!"):
                    self.expression_text.value = (
                        f"{self.format_number(num)}{symbols[data]}"
                    )

                elif data == "1/x":
                    self.expression_text.value = f"1/{self.format_number(num)}"

                elif data == "√":
                    self.expression_text.value = f"√{self.format_number(num)}"

                else:
                    self.expression_text.value = (
                        f"{symbols[data]}({self.format_number(num)})"
                    )

                self.pending_scientific = (data, num)
                self.new_operand = True

        elif data == "%":

            num = float(self.result.value)
            self.result.value = self.format_number(num / 100)
            self.new_operand = True

        elif data == "+/-":

            num = float(self.result.value)
            self.result.value = self.format_number(-num)

        self.update()

    # 科学計算の実行
    def calculate_scientific_result(self):

        data, num = self.pending_scientific

        try:
            result = self.scientific_calculate(data, num)
            self.result.value = self.format_number(result)

        except (ValueError, ZeroDivisionError, OverflowError):
            self.result.value = "Error"

        self.pending_scientific = None
        self.new_operand = True

    # 四則演算
    def calculate_result(self):

        if self.operator is None or self.operand1 is None:
            return

        num = float(self.result.value)

        if self.operator == "+":
            result = self.operand1 + num

        elif self.operator == "-":
            result = self.operand1 - num

        elif self.operator == "*":
            result = self.operand1 * num

        elif self.operator == "/":

            if num == 0:
                self.result.value = "Error"
                self.reset()
                return

            result = self.operand1 / num

        else:
            return

        self.result.value = self.format_number(result)

        self.operand1 = None
        self.operator = None
        self.new_operand = True


def main(page: ft.Page):

    page.title = "電卓アプリ"
    page.theme_mode = ft.ThemeMode.DARK

    calc = CalculatorApp()

    page.add(
        ft.Row(
            controls=[calc],
            alignment=ft.MainAxisAlignment.CENTER,
        )
    )


if __name__ == "__main__":
    ft.run(main)