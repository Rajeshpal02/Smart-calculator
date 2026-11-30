from pyscript import document, when
from pyodide.ffi import create_proxy

mode = None
display = document.querySelector("#display")
arithmetics = document.querySelector("#arithmetics")
operation = document.querySelector("#operation")
multidisplay = document.querySelector(".multidisplay")

active_display = display


def set_active_display(event):
    global active_display
    active_display = event.target


display.addEventListener("focus", create_proxy(set_active_display))


# common functon of 2d and 3d 
def create_inputs(selected_mode, placeholders):
    global mode, active_display
    mode = selected_mode
    display.value = ""

    inputs_html = "".join(
        f'<input type="text" placeholder="{p}" readonly>' for p in placeholders
    )
    multidisplay.innerHTML = f'<div class="dualdisplay">{inputs_html}</div>'

    inputs = document.querySelectorAll(".dualdisplay input")
    if inputs.length > 0:
        active_display = inputs[0]
        active_display.focus()

    proxy_fn = create_proxy(set_active_display)
    for inp in inputs:
        inp.addEventListener("click", proxy_fn)
        inp.addEventListener("focus", proxy_fn)


@when("click", "#addition,#multiplication,#subtraction,#division,#modulus")
def operation_input(event):
    start = active_display.selectionStart or len(active_display.value)
    end = active_display.selectionEnd or len(active_display.value)
    value = active_display.value
    operator = event.target.innerText

    active_display.value = value[:start] + operator + value[end:]
    position = start + len(operator)
    active_display.focus()
    active_display.setSelectionRange(position, position)


def select_category(selected):
    global active_display, mode
    categories = ["arithmetics", "logical", "binary", "mensuration"]
    for category in categories:
        button = document.querySelector("#" + category)
        if button:
            if category == selected:
                button.classList.add("selected")
            else:
                button.classList.remove("selected")

    active_display = display
    mode = None


select_category("arithmetics")


@when("click", "#num0,#num1,#num2,#num3,#num4,#num5,#num6,#num7,#num8,#num9,#num00,#point")
def number_input(event):
    number = event.target.innerText

    start = active_display.selectionStart if active_display.selectionStart is not None else len(active_display.value)
    end = active_display.selectionEnd if active_display.selectionEnd is not None else len(active_display.value)

    value = active_display.value
    active_display.value = value[:start] + number + value[end:]

    position = start + len(number)
    active_display.focus()
    active_display.setSelectionRange(position, position)


@when("click", "#delete")
def delete(event):
    active_display.value = active_display.value[:-1]


@when("click", "#allclear")
def allclear(event):
    display.value = ""
    for inp in document.querySelectorAll(".dualdisplay input"):
        inp.value = ""


@when("click", "#bracket")
def bracket(event):
    start = active_display.selectionStart or len(active_display.value)
    end = active_display.selectionEnd or len(active_display.value)
    value = active_display.value

    active_display.value = value[:start] + "()" + value[end:]
    active_display.focus()
    active_display.setSelectionRange(start + 1, start + 1)


@when("click", "#arithmetics")
def arithematics(event):
    select_category("arithmetics")
    multidisplay.innerHTML = ""
    operation.innerHTML = """
    <div class="oprow">
     <button id="addition">+</button>
     <button id="subtraction">-</button>
     <button id="multiplication">*</button>
     <button id="division">/</button>
     <button id="modulus">%</button>
    </div>
    """

    @when("click", ".oprow button")
    def operation_new(event):
        operation_input(event)


@when("click", "#logical")
def logical(event):
    select_category("logical")
    multidisplay.innerHTML = ""
    operation.innerHTML = """
    <div class="oprow2">
     <button> and </button>
     <button> or </button>
     <button id="not"> not </button>
     <button id="xor"> xor </button>
     <button id="xnor"> xnor </button>
    </div>
    """

    @when("click", ".oprow2 button")
    def operation_click(event):
        display.value += " " + event.target.innerText + " "

    @when("click", "#not")
    def select_not(event):
        global mode
        mode = "not"

    @when("click", "#xor")
    def select_xor(event):
        global mode
        mode = "xor"

    @when("click", "#xnor")
    def select_xnor(event):
        global mode
        mode = "xnor"


def logical_xor():
    xor_expression = display.value.split("xor")
    first = bool(eval(xor_expression[0].strip()))
    second = bool(eval(xor_expression[1].strip()))
    display.value = str(first != second)


def logical_xnor():
    xnor_expression = display.value.split("xnor")
    first = bool(eval(xnor_expression[0].strip()))
    second = bool(eval(xnor_expression[1].strip()))
    display.value = str(first == second)


def logical_not():
    display.value = str(eval(display.value))


@when("click", "#binary")
def binary(event):
    select_category("binary")
    multidisplay.innerHTML = ""
    operation.innerHTML = """
    <p id="p1">Bitwise Operations</p>
    <div class="oprow3">
     <button>&</button>
     <button>|</button>
     <button>~</button>
     <button><<</button>
     <button>>></button>
    </div>
    <p id="p2">Binary Convertion and Arithmetics</p>
    <div class="oprow5">
     <button id="bindec">bin->dec</button>
     <button id="decbin">dec->bin</button>
     <button id="bin-add">bin(+)</button>
     <button id="bin-sub">bin(-)</button>
    </div>
    """

    @when("click", ".oprow3 button")
    def binay_new(event):
        display.value += " " + event.target.innerText + " "

    @when("click", "#bindec")
    def select_bin_dec(event):
        global mode
        mode = "bin_dec"

    @when("click", "#decbin")
    def select_dec_bin(event):
        global mode
        mode = "dec_bin"

    @when("click", "#bin-add")
    def select_binay_add(event):
        global mode
        mode = "bin_add"
        display.value += " + "

    @when("click", "#bin-sub")
    def select_binary_sub(event):
        global mode
        mode = "bin_sub"
        display.value += " - "


def bin_to_dec():
    display.value = str(int(display.value, 2))


def dec_to_bin():
    display.value = bin(int(display.value))[2:]


def binary_add():
    binary_expression = display.value.split("+")
    answer = sum(int(b.strip(), 2) for b in binary_expression)
    display.value = bin(answer)[2:]


def binary_subtraction():
    binary_sub_expression = display.value.split("-")
    answer = int(binary_sub_expression[0].strip(), 2)
    for b in binary_sub_expression[1:]:
        answer -= int(b.strip(), 2)

    if answer < 0:
        display.value = "-" + bin(abs(answer))[2:]
    else:
        display.value = bin(answer)[2:]


@when("click", "#mensuration")
def mensuration(event):
    select_category("mensuration")
    multidisplay.innerHTML = ""
    operation.innerHTML = """
    <div class="oprow4">
     <button id="dd">2D</button>
     <button id="ddd">3D</button>
    </div>
    <div id="opr_mensuration"></div>
    """
    opr_mensuration = document.querySelector("#opr_mensuration")

    @when("click", "#dd")
    def select_2d(event):
        opr_mensuration.innerHTML = """
        <div class="oprow6">
         <button id="area">Area</button>
         <button id="perimeter">Perimeter</button>
         <button id="circumference">Circumference</button>
        </div>
        <div id="dd_mensuration"></div>
        """
        dd_mensuration = document.querySelector("#dd_mensuration")

        @when("click", "#area")
        def select_area(event):
            dd_mensuration.innerHTML = """
            <p id="p1">Area's</p>
            <div class="oprow7">
             <button id="a_rectangle">Rectangle</button>
             <button id="a_square">Square</button>
            </div>
            <div class="oprow7">
             <button id="a_circle">Circle</button>
             <button id="a_triangle">Triangle</button>
            </div>
            """

            @when("click", "#a_rectangle")
            def a_rectangle(event):
                create_inputs("a_rectangle", ["length..", "breadth.."])

            @when("click", "#a_triangle")
            def a_triangle(event):
                create_inputs("a_triangle", ["base..", "height.."])

            @when("click", "#a_square")
            def a_square(event):
                create_inputs("a_square", ["Enter side of Square.."])

            @when("click", "#a_circle")
            def a_circle(event):
                create_inputs("a_circle", ["Enter radius of circle.."])

        @when("click", "#perimeter")
        def select_perimerter(event):
            dd_mensuration.innerHTML = """
            <p id="p2">Perimeter's</p>
            <div class="oprow7">
             <button id="p_rectangle">Rectangle</button>
             <button id="p_square">Square</button>
            </div>
            <div class="oprow7">
             <button id="p_parallelogram">parallelogram</button>
             <button id="p_triangle">Triangle</button>
            </div>
            """

            @when("click", "#p_rectangle")
            def p_rectangle(event):
                create_inputs("p_rectangle", ["length...", "breadth..."])

            @when("click", "#p_square")
            def p_square(event):
                create_inputs("p_square", ["Enter side of Square.."])

            @when("click", "#p_parallelogram")
            def p_parallelogram(event):
                create_inputs("p_rectangle", ["length...", "breadth..."])

            @when("click", "#p_triangle")
            def p_triangle(event):
                create_inputs("p_triangle", ["side(a)..", "side(b)..", "side(c).."])

        @when("click", "#circumference")
        def select_circumference(event):
            dd_mensuration.innerHTML = """
            <p id="p1">Circumference</p>
            <div class="oprow7">
              <button id="c_circle">circle</button>
            </div>
            """

            @when("click", "#c_circle")
            def c_circle(event):
                create_inputs("c_circle", ["Enter radius of circle.."])

    @when("click", "#ddd")
    def select_3d(event):
        opr_mensuration.innerHTML = """
        <div class="oprow6">
         <button id="cube">cube□</button>
         <button id="cuboid">cuboid▱</button>
         <button id="cylinder">cylinder○</button>
        </div>
        <div class="oprow6">
         <button id="cone">cone▲</button>
         <button id="sphere">sphere●</button>
         <button id="hemisphere">hemisphere◒</button>
        </div>
        <div id="ddd_mensuration"></div>
        """
        ddd_mensuration = document.querySelector("#ddd_mensuration")

        @when("click", "#cube")
        def select_cube(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="cube_volume">Volume of cube</button>
             <button id="cube_TSA">TS Area of cube</button>
            </div>
            """

            @when("click", "#cube_volume")
            def cube_volume(event):
                create_inputs("v_cube", ["Enter side of cube.."])

            @when("click", "#cube_TSA")
            def cube_TSA(event):
                create_inputs("cube_TSA", ["Enter side of cube.."])

        @when("click", "#cuboid")
        def select_cuboid(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="cuboid_volume">Volume of cuboid</button>
             <button id="cuboid_TSA">TS Area of cuboid</button>
            </div>
            """

            @when("click", "#cuboid_volume")
            def cuboid_volume(event):
                create_inputs("cuboid_volume", ["length..", "breadth..", "height.."])

            @when("click", "#cuboid_TSA")
            def cuboid_TSA(event):
                create_inputs("cuboid_TSA", ["enter(l*b)..", "enter(b*h)..", "enter(h*l).."])

        @when("click", "#cylinder")
        def select_cylinder(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="cylinder_volume">Volume of cylinder</button>
             <button id="cylinder_TSA">TS Area of cylinder</button>
            </div>
            <div class="oprow7">
             <button id="cylinder_CSA">CS Area of cylinder</button>
            </div>
            """

            @when("click", "#cylinder_volume")
            def cylinder_volume(event):
                create_inputs("cylinder_volume", ["radius...", "height..."])

            @when("click", "#cylinder_TSA")
            def cylinder_TSA(event):
                create_inputs("cylinder_TSA", ["radius...", "height..."])

            @when("click", "#cylinder_CSA")
            def cylinder_CSA(event):
                create_inputs("cylinder_CSA", ["radius...", "height..."])

        @when("click", "#sphere")
        def select_sphere(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="sphere_volume">Volume of sphere</button>
             <button id="sphere_SA">surface Area of sphere</button>
            </div>
            """

            @when("click", "#sphere_volume")
            def sphere_volume(event):
                create_inputs("sphere_volume", ["Enter radius of sphere.."])

            @when("click", "#sphere_SA")
            def sphere_SA(event):
                create_inputs("sphere_SA", ["Enter radius of sphere.."])

        @when("click", "#cone")
        def select_cone(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="cone_volume">Volume of cone</button>
             <button id="cone_TSA">TS Area of cone</button>
            </div>
            <div class="oprow7">
             <button id="cone_CSA">CS Area of cone</button>
            </div>
            """

            @when("click", "#cone_volume")
            def cone_volume(event):
                create_inputs("cone_volume", ["radius...", "height..."])

            @when("click", "#cone_TSA")
            def cone_TSA(event):
                create_inputs("cone_TSA", ["radius...", "slant height..."])

            @when("click", "#cone_CSA")
            def cone_CSA(event):
                create_inputs("cone_CSA", ["radius...", "slant height..."])

        @when("click", "#hemisphere")
        def select_hemisphere(event):
            ddd_mensuration.innerHTML = """
            <p id="p1">Find↴____</p>
            <div class="oprow7">
             <button id="hemisphere_volume">Volume of hemisphere</button>
             <button id="hemisphere_TSA">TS Area of hemispherer</button>
            </div>
            <div class="oprow7">
             <button id="hemisphere_CSA">CS Area of hemisphere</button>
            </div>
            """

            @when("click", "#hemisphere_volume")
            def hemisphere_volume(event):
                create_inputs("hemisphere_volume", ["Enter radius of hemisphere.."])

            @when("click", "#hemisphere_TSA")
            def hemisphere_TSA(event):
                create_inputs("hemisphere_TSA", ["Enter radius of hemisphere.."])

            @when("click", "#hemisphere_CSA")
            def hemisphere_CSA(event):
                create_inputs("hemisphere_CSA", ["Enter radius of hemisphere.."])


@when("click", "#result")
def result(event):
    global mode
    inputs = document.querySelectorAll(".dualdisplay input")

    if mode == "a_rectangle":
        try:
            length = float(inputs[0].value)
            breadth = float(inputs[1].value)
            area = length * breadth
            display.value = int(area) if area.is_integer() else round(area, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid length & breadth"

    elif mode == "a_triangle":
        try:
            base = float(inputs[0].value)
            height = float(inputs[1].value)
            area = 1/2 * (base * height)
            display.value = int(area) if area.is_integer() else round(area, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid base & height"

    elif mode == "a_square":
        try:
            side = float(inputs[0].value)
            area = (side**2)
            display.value = int(area) if area.is_integer() else round(area, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of Square"

    elif mode == "a_circle":
        try:
            radius = float(inputs[0].value)
            area = (22/7) * (radius**2)
            display.value = int(area) if area.is_integer() else round(area, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius of circle"

    elif mode == "p_rectangle":
        try:
            length = float(inputs[0].value)
            breadth = float(inputs[1].value)
            perimeter = 2 * (length + breadth)
            display.value = int(perimeter) if perimeter.is_integer() else round(perimeter, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid length & breadth"

    elif mode == "p_square":
        try:
            side = float(inputs[0].value)
            perimeter = (side * 4)
            display.value = int(perimeter) if perimeter.is_integer() else round(perimeter, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of Square"

    elif mode == "p_triangle":
        try:
            side_a = float(inputs[0].value)
            side_b = float(inputs[1].value)
            side_c = float(inputs[2].value)
            perimeter = side_a + side_b + side_c
            display.value = int(perimeter) if perimeter.is_integer() else round(perimeter, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side's(a,b,c)."

    elif mode == "c_circle":
        try:
            radius = float(inputs[0].value)
            circumference = 2 * (22/7) * (radius)
            display.value = int(circumference) if circumference.is_integer() else round(circumference, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius of circle"

    elif mode == "v_cube":
        try:
            side = float(inputs[0].value)
            volume = (side**3)
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of cube"

    elif mode == "cube_TSA":
        try:
            side = float(inputs[0].value)
            TSA = (6 * (side**2))
            display.value = int(TSA) if TSA.is_integer() else round(TSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of cube"

    elif mode == "cuboid_volume":
        try:
            length = float(inputs[0].value)
            breadth = float(inputs[1].value)
            height = float(inputs[2].value)
            volume = length * breadth * height
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid length, breadth & heigth"

    elif mode == "cuboid_TSA":
        try:
            lb = float(inputs[0].value)
            bh = float(inputs[1].value)
            hl = float(inputs[2].value)
            TSA = 2 * (lb + bh + hl)
            display.value = int(TSA) if TSA.is_integer() else round(TSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid l*b, b*h & h*l"

    elif mode == "cylinder_volume":
        try:
            radius = float(inputs[0].value)
            height = float(inputs[1].value)
            volume = 22/7 * (radius**2 * height)
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "cylinder_CSA":
        try:
            radius = float(inputs[0].value)
            height = float(inputs[1].value)
            TSA = (2 * (22/7) * radius * height)
            display.value = int(TSA) if TSA.is_integer() else round(TSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "cylinder_TSA":
        try:
            radius = float(inputs[0].value)
            height = float(inputs[1].value)
            CSA = (2 * (22/7) * radius * (radius + height))
            display.value = int(CSA) if CSA.is_integer() else round(CSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "sphere_volume":
        try:
            radius = float(inputs[0].value)
            volume = 4/3 * ((22/7) * (radius**3))
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius"

    elif mode == "sphere_SA":
        try:
            radius = float(inputs[0].value)
            SA = 4 * (22/7) * (radius**2)
            display.value = int(SA) if SA.is_integer() else round(SA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius"

    elif mode == "cone_volume":
        try:
            radius = float(inputs[0].value)
            height = float(inputs[1].value)
            volume = (1/3) * (22/7) * (radius**2 * height)
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "cone_CSA":
        try:
            radius = float(inputs[0].value)
            slant_height = float(inputs[1].value)
            CSA = 22/7 * radius * slant_height
            display.value = int(CSA) if CSA.is_integer() else round(CSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "cone_TSA":
        try:
            radius = float(inputs[0].value)
            slant_height = float(inputs[1].value)
            TSA = ((22/7) * radius * (radius + slant_height))
            display.value = int(TSA) if TSA.is_integer() else round(TSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid radius & heigth"

    elif mode == "hemisphere_volume":
        try:
            radius = float(inputs[0].value)
            volume = 2/3 * 22/7 * radius**3
            display.value = int(volume) if volume.is_integer() else round(volume, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of cube"

    elif mode == "hemisphere_TSA":
        try:
            radius = float(inputs[0].value)
            TSA = 3 * 22/7 * radius**2
            display.value = int(TSA) if TSA.is_integer() else round(TSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of cube"

    elif mode == "hemisphere_CSA":
        try:
            radius = float(inputs[0].value)
            CSA = 2 * 22/7 * radius**2
            display.value = int(CSA) if CSA.is_integer() else round(CSA, 4)
        except (ValueError, AttributeError, IndexError):
            display.value = "Enter valid side of cube"

    elif mode == "xor":
        try:
            logical_xor()
        except (ValueError, SyntaxError):
            display.value = "In-valid expression"
        finally:
            mode = None

    elif mode == "not":
        try:
            logical_not()
        except (ValueError, SyntaxError):
            display.value = "In-valid expression"
        finally:
            mode = None

    elif mode == "xnor":
        try:
            logical_xnor()
        except (ValueError, SyntaxError):
            display.value = "In-valid expression"
        finally:
            mode = None

    elif mode == "bin_dec":
        try:
            bin_to_dec()
        except ValueError:
            display.value = "In-valid Binary"
        finally:
            mode = None

    elif mode == "dec_bin":
        try:
            dec_to_bin()
        except ValueError:
            display.value = "In-valid Decimal"
        finally:
            mode = None

    elif mode == "bin_add":
        try:
            binary_add()
        except ValueError:
            display.value = "In-valid Binary"
        finally:
            mode = None

    elif mode == "bin_sub":
        try:
            binary_subtraction()
        except ValueError:
            display.value = "In-valid Binary"
        finally:
            mode = None

    else:
        try:
            expression = display.value
            answer = eval(expression)
            display.value = int(answer) if answer == int(answer) else round(answer, 5)
        except ZeroDivisionError:
            display.value = "ZeroDivisionError"
        except SyntaxError:
            display.value = "In-valid expression"
        except NameError:
            display.value = "Invalid Input"
        except TypeError:
            display.value = "Type Error"
