"""
Generates educational PDF study materials for TutorNow RAG knowledge base.
Covers: Mathematics, Physics, Chemistry, Computer Science, Java, Python,
        C Programming, Data Structures
Run: python generate_study_pdfs.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from pathlib import Path

OUT_DIR = Path("study_materials")
OUT_DIR.mkdir(exist_ok=True)

# ── Style helpers ─────────────────────────────────────────────────────────

def make_styles():
    base = getSampleStyleSheet()
    title  = ParagraphStyle("MyTitle",  parent=base["Title"],   fontSize=20, spaceAfter=6,  textColor=colors.HexColor("#1e40af"))
    h1     = ParagraphStyle("MyH1",     parent=base["Heading1"],fontSize=14, spaceBefore=14, spaceAfter=4, textColor=colors.HexColor("#1e40af"))
    h2     = ParagraphStyle("MyH2",     parent=base["Heading2"],fontSize=12, spaceBefore=10, spaceAfter=3, textColor=colors.HexColor("#4338ca"))
    body   = ParagraphStyle("MyBody",   parent=base["Normal"],  fontSize=10, spaceAfter=6,  leading=15)
    bullet = ParagraphStyle("MyBullet", parent=base["Normal"],  fontSize=10, spaceAfter=4,  leftIndent=20, bulletIndent=10, leading=14)
    code   = ParagraphStyle("MyCode",   parent=base["Code"],    fontSize=9,  spaceAfter=6,  backColor=colors.HexColor("#f1f5f9"), leading=13, fontName="Courier")
    return title, h1, h2, body, bullet, code

def build_pdf(filename: str, subject: str, content_blocks: list):
    path = OUT_DIR / filename
    doc  = SimpleDocTemplate(str(path), pagesize=A4,
                              leftMargin=2*cm, rightMargin=2*cm,
                              topMargin=2*cm, bottomMargin=2*cm)
    T, H1, H2, B, BU, CO = make_styles()
    story = []
    story.append(Paragraph(subject, T))
    story.append(Paragraph("TutorNow Study Material", getSampleStyleSheet()["Normal"]))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#6366f1")))
    story.append(Spacer(1, 0.4*cm))
    for tag, text in content_blocks:
        if tag == "h1":  story.append(Paragraph(text, H1))
        elif tag == "h2": story.append(Paragraph(text, H2))
        elif tag == "p":  story.append(Paragraph(text, B))
        elif tag == "b":  story.append(Paragraph(f"• {text}", BU))
        elif tag == "c":  story.append(Paragraph(text, CO))
        elif tag == "sp": story.append(Spacer(1, 0.3*cm))
    doc.build(story)
    print(f"  ✓ {path}")
    return path


# ═══════════════════════════════════════════════════════════════════════════
# SUBJECT CONTENT
# ═══════════════════════════════════════════════════════════════════════════

def mathematics():
    return build_pdf("mathematics.pdf", "Mathematics – Complete Study Guide", [
        ("h1","Chapter 1: Algebra"),
        ("p","Algebra is the branch of mathematics that deals with symbols and the rules for manipulating those symbols to solve equations and explore mathematical relationships."),
        ("h2","Linear Equations"),
        ("p","A linear equation is an equation of the form ax + b = 0 where a ≠ 0. The solution is x = -b/a."),
        ("p","Example: Solve 3x + 6 = 0. Subtract 6: 3x = -6. Divide by 3: x = -2."),
        ("h2","Quadratic Equations"),
        ("p","A quadratic equation has the form ax² + bx + c = 0. It can be solved using the quadratic formula:"),
        ("p","x = (-b ± √(b² - 4ac)) / 2a"),
        ("p","The discriminant D = b² - 4ac determines the nature of roots: D > 0 means two real roots, D = 0 means one real root, D < 0 means no real roots."),
        ("p","Example: Solve x² - 5x + 6 = 0. Here a=1, b=-5, c=6. D = 25-24 = 1. x = (5±1)/2, so x = 3 or x = 2."),
        ("h2","Polynomials"),
        ("p","A polynomial is an expression of the form aₙxⁿ + aₙ₋₁xⁿ⁻¹ + ... + a₁x + a₀. The degree is the highest power. Factor theorem: (x-a) is a factor if f(a) = 0."),
        ("sp",""),
        ("h1","Chapter 2: Trigonometry"),
        ("p","Trigonometry studies the relationships between angles and sides of triangles."),
        ("h2","Basic Ratios"),
        ("b","sin θ = Opposite / Hypotenuse"),
        ("b","cos θ = Adjacent / Hypotenuse"),
        ("b","tan θ = Opposite / Adjacent = sin θ / cos θ"),
        ("b","cosec θ = 1/sin θ, sec θ = 1/cos θ, cot θ = 1/tan θ"),
        ("h2","Important Identities"),
        ("b","sin²θ + cos²θ = 1"),
        ("b","1 + tan²θ = sec²θ"),
        ("b","1 + cot²θ = cosec²θ"),
        ("h2","Standard Angles"),
        ("p","sin 0°=0, sin 30°=1/2, sin 45°=1/√2, sin 60°=√3/2, sin 90°=1"),
        ("p","cos 0°=1, cos 30°=√3/2, cos 45°=1/√2, cos 60°=1/2, cos 90°=0"),
        ("sp",""),
        ("h1","Chapter 3: Calculus"),
        ("h2","Differentiation"),
        ("p","The derivative of f(x) measures its rate of change. d/dx(xⁿ) = nxⁿ⁻¹."),
        ("b","d/dx(sin x) = cos x"),
        ("b","d/dx(cos x) = -sin x"),
        ("b","d/dx(eˣ) = eˣ"),
        ("b","d/dx(ln x) = 1/x"),
        ("p","Chain rule: d/dx[f(g(x))] = f'(g(x)) · g'(x)"),
        ("p","Product rule: d/dx[u·v] = u'v + uv'"),
        ("h2","Integration"),
        ("p","Integration is the reverse of differentiation. ∫xⁿ dx = xⁿ⁺¹/(n+1) + C"),
        ("b","∫sin x dx = -cos x + C"),
        ("b","∫cos x dx = sin x + C"),
        ("b","∫eˣ dx = eˣ + C"),
        ("p","Definite integral: ∫[a to b] f(x)dx = F(b) - F(a) where F is the antiderivative."),
        ("sp",""),
        ("h1","Chapter 4: Statistics and Probability"),
        ("h2","Measures of Central Tendency"),
        ("b","Mean = Sum of all values / Number of values"),
        ("b","Median = Middle value when data is sorted"),
        ("b","Mode = Most frequently occurring value"),
        ("h2","Probability"),
        ("p","Probability of an event A: P(A) = Number of favorable outcomes / Total outcomes. 0 ≤ P(A) ≤ 1."),
        ("p","P(A ∪ B) = P(A) + P(B) - P(A ∩ B). For independent events: P(A ∩ B) = P(A) × P(B)."),
    ])

def physics():
    return build_pdf("physics.pdf", "Physics – Complete Study Guide", [
        ("h1","Chapter 1: Mechanics – Newton's Laws"),
        ("h2","Newton's First Law (Law of Inertia)"),
        ("p","A body remains at rest or in uniform motion unless acted upon by an external force. Inertia is the resistance of an object to changes in its state of motion."),
        ("h2","Newton's Second Law"),
        ("p","The net force on an object equals its mass times acceleration: F = ma. Force is measured in Newtons (N). 1 N = 1 kg·m/s²."),
        ("p","Example: A 5 kg object accelerates at 3 m/s². Force = 5 × 3 = 15 N."),
        ("h2","Newton's Third Law"),
        ("p","For every action, there is an equal and opposite reaction. If body A exerts force on body B, body B exerts equal and opposite force on body A."),
        ("sp",""),
        ("h1","Chapter 2: Kinematics"),
        ("h2","Equations of Motion"),
        ("b","v = u + at"),
        ("b","s = ut + ½at²"),
        ("b","v² = u² + 2as"),
        ("b","s = (u + v)/2 × t"),
        ("p","Where u = initial velocity, v = final velocity, a = acceleration, s = displacement, t = time."),
        ("h2","Projectile Motion"),
        ("p","A projectile follows a parabolic path. Horizontal velocity is constant (no air resistance). Vertical motion is governed by gravity (g = 9.8 m/s²)."),
        ("p","Time of flight: T = 2u sinθ/g. Maximum height: H = u²sin²θ/2g. Range: R = u²sin2θ/g."),
        ("sp",""),
        ("h1","Chapter 3: Work, Energy and Power"),
        ("h2","Work"),
        ("p","Work = Force × Displacement × cos θ, where θ is angle between force and displacement. Unit: Joule (J)."),
        ("h2","Kinetic Energy"),
        ("p","KE = ½mv². The energy an object has due to its motion."),
        ("h2","Potential Energy"),
        ("p","Gravitational PE = mgh. The energy stored due to position."),
        ("h2","Conservation of Energy"),
        ("p","Total mechanical energy (KE + PE) remains constant when only conservative forces act."),
        ("h2","Power"),
        ("p","Power = Work / Time = Force × velocity. Unit: Watt (W). 1 W = 1 J/s."),
        ("sp",""),
        ("h1","Chapter 4: Waves and Sound"),
        ("p","A wave is a disturbance that transfers energy without transferring matter."),
        ("b","Transverse waves: particles vibrate perpendicular to wave direction (light waves)."),
        ("b","Longitudinal waves: particles vibrate parallel to wave direction (sound waves)."),
        ("h2","Wave Formula"),
        ("p","Speed = Frequency × Wavelength. v = fλ. Speed of sound in air ≈ 343 m/s at 20°C."),
        ("h2","Doppler Effect"),
        ("p","The change in frequency of a wave due to the motion of the source or observer. Frequency increases when they approach, decreases when they move apart."),
        ("sp",""),
        ("h1","Chapter 5: Electricity"),
        ("h2","Ohm's Law"),
        ("p","V = IR. Voltage equals current times resistance. Voltage in Volts (V), Current in Amperes (A), Resistance in Ohms (Ω)."),
        ("h2","Series and Parallel Circuits"),
        ("p","Series: Total resistance R = R1 + R2 + R3. Same current through all."),
        ("p","Parallel: 1/R = 1/R1 + 1/R2 + 1/R3. Same voltage across all."),
        ("h2","Power in Circuits"),
        ("p","P = VI = I²R = V²/R. Electrical energy E = Pt (Joules)."),
    ])

def chemistry():
    return build_pdf("chemistry.pdf", "Chemistry – Complete Study Guide", [
        ("h1","Chapter 1: Atomic Structure"),
        ("p","An atom consists of a nucleus containing protons and neutrons, surrounded by electrons in shells. Atomic number = number of protons. Mass number = protons + neutrons."),
        ("h2","Electron Configuration"),
        ("p","Electrons fill shells in order: 2, 8, 18, 32 (maximum electrons per shell). The outermost shell determines chemical properties."),
        ("p","Example: Carbon (Z=6): 2, 4. Sodium (Z=11): 2, 8, 1."),
        ("h2","Isotopes"),
        ("p","Atoms of same element with different mass numbers. Example: Carbon-12 and Carbon-14 are isotopes. Same protons, different neutrons."),
        ("sp",""),
        ("h1","Chapter 2: Chemical Bonding"),
        ("h2","Ionic Bond"),
        ("p","Formed by transfer of electrons from metal to non-metal. Creates oppositely charged ions attracted to each other. Example: NaCl – Na loses one electron to Cl."),
        ("h2","Covalent Bond"),
        ("p","Formed by sharing of electrons between non-metal atoms. Single bond: 1 pair shared. Double bond: 2 pairs. Triple bond: 3 pairs. Example: H2O, CO2."),
        ("h2","Metallic Bond"),
        ("p","Metal atoms share electrons in a 'sea of electrons'. This explains electrical conductivity and malleability of metals."),
        ("sp",""),
        ("h1","Chapter 3: Chemical Reactions"),
        ("h2","Types of Reactions"),
        ("b","Combination: A + B → AB (e.g., 2H2 + O2 → 2H2O)"),
        ("b","Decomposition: AB → A + B (e.g., CaCO3 → CaO + CO2)"),
        ("b","Displacement: A + BC → AC + B (e.g., Zn + CuSO4 → ZnSO4 + Cu)"),
        ("b","Neutralisation: Acid + Base → Salt + Water"),
        ("h2","Balancing Equations"),
        ("p","The number of atoms of each element must be equal on both sides. Law of conservation of mass: matter cannot be created or destroyed."),
        ("sp",""),
        ("h1","Chapter 4: Acids, Bases and Salts"),
        ("h2","Acids"),
        ("p","Substances that release H⁺ ions in solution. pH < 7. Strong acids: HCl, H2SO4, HNO3. Weak acids: CH3COOH (acetic acid)."),
        ("h2","Bases"),
        ("p","Substances that release OH⁻ ions in solution. pH > 7. Strong bases: NaOH, KOH. Weak bases: NH4OH."),
        ("h2","pH Scale"),
        ("p","pH = -log[H⁺]. pH 0-6: acidic. pH 7: neutral. pH 8-14: basic. pH of pure water = 7."),
        ("sp",""),
        ("h1","Chapter 5: Organic Chemistry Basics"),
        ("p","Organic chemistry studies carbon compounds. Carbon forms 4 bonds and can form chains and rings."),
        ("h2","Hydrocarbons"),
        ("b","Alkanes: CnH2n+2 (e.g., methane CH4, ethane C2H6) – single bonds only"),
        ("b","Alkenes: CnH2n (e.g., ethene C2H4) – contain one double bond"),
        ("b","Alkynes: CnH2n-2 (e.g., ethyne C2H2) – contain one triple bond"),
        ("h2","Functional Groups"),
        ("p","Alcohol (-OH), Aldehyde (-CHO), Ketone (>C=O), Carboxylic acid (-COOH), Amine (-NH2)."),
    ])

def computer_science():
    return build_pdf("computer_science.pdf", "Computer Science – Complete Study Guide", [
        ("h1","Chapter 1: Introduction to Computers"),
        ("p","A computer is an electronic device that processes data according to instructions (programs). It has input, processing, output, and storage components."),
        ("h2","CPU – Central Processing Unit"),
        ("p","The CPU executes instructions. It has ALU (Arithmetic Logic Unit) for calculations, CU (Control Unit) for directing operations, and registers for temporary storage."),
        ("h2","Memory Types"),
        ("b","RAM (Random Access Memory): Volatile, temporary storage during program execution"),
        ("b","ROM (Read Only Memory): Non-volatile, stores firmware"),
        ("b","Cache Memory: Very fast memory close to CPU"),
        ("b","Secondary Storage: HDD, SSD – permanent storage"),
        ("sp",""),
        ("h1","Chapter 2: Number Systems"),
        ("h2","Binary (Base 2)"),
        ("p","Uses digits 0 and 1. Each position is a power of 2. Example: 1011 = 1×8 + 0×4 + 1×2 + 1×1 = 11 in decimal."),
        ("h2","Hexadecimal (Base 16)"),
        ("p","Uses 0-9 and A-F. Each hex digit represents 4 binary bits. Example: FF = 255 in decimal."),
        ("h2","Conversions"),
        ("p","Decimal to Binary: Divide by 2, record remainders. Decimal to Hex: Divide by 16, record remainders using A-F for 10-15."),
        ("sp",""),
        ("h1","Chapter 3: Operating Systems"),
        ("p","An OS manages hardware and software resources and provides a user interface."),
        ("h2","Functions of OS"),
        ("b","Process management – creating, scheduling, terminating processes"),
        ("b","Memory management – allocating and freeing memory"),
        ("b","File system management – organising files and directories"),
        ("b","Device management – controlling I/O devices through drivers"),
        ("h2","Types of OS"),
        ("b","Batch OS – processes jobs in batches"),
        ("b","Time-sharing OS – multiple users share CPU time"),
        ("b","Real-time OS – immediate response (used in embedded systems)"),
        ("b","Distributed OS – manages multiple computers as one"),
        ("sp",""),
        ("h1","Chapter 4: Networking"),
        ("h2","Types of Networks"),
        ("b","LAN (Local Area Network): Small area like a building"),
        ("b","WAN (Wide Area Network): Large geographic area, e.g., Internet"),
        ("b","MAN (Metropolitan Area Network): City-wide"),
        ("h2","OSI Model (7 Layers)"),
        ("b","Physical – transmits raw bits"),
        ("b","Data Link – node-to-node delivery, MAC addresses"),
        ("b","Network – routing using IP addresses"),
        ("b","Transport – end-to-end communication, TCP/UDP"),
        ("b","Session – manages sessions between applications"),
        ("b","Presentation – data format translation"),
        ("b","Application – user interface, HTTP, FTP, DNS"),
        ("h2","TCP/IP"),
        ("p","The foundation of the internet. TCP provides reliable, ordered delivery. IP provides addressing and routing."),
        ("sp",""),
        ("h1","Chapter 5: Database Management"),
        ("p","A DBMS organises, stores, and retrieves data efficiently."),
        ("h2","SQL Basics"),
        ("c","SELECT * FROM students WHERE grade = 'A';\nINSERT INTO students (name, age) VALUES ('Mayuri', 20);\nUPDATE students SET grade='B' WHERE id=5;\nDELETE FROM students WHERE id=5;"),
        ("h2","Normalisation"),
        ("b","1NF: Atomic values, no repeating groups"),
        ("b","2NF: 1NF + no partial dependency"),
        ("b","3NF: 2NF + no transitive dependency"),
    ])

def java():
    return build_pdf("java.pdf", "Java Programming – Complete Study Guide", [
        ("h1","Chapter 1: Introduction to Java"),
        ("p","Java is an object-oriented, platform-independent programming language. Java programs are compiled to bytecode which runs on the JVM (Java Virtual Machine). Write Once, Run Anywhere."),
        ("h2","First Java Program"),
        ("c","public class HelloWorld {\n    public static void main(String[] args) {\n        System.out.println(\"Hello, World!\");\n    }\n}"),
        ("h2","Data Types"),
        ("b","Primitive: int, long, float, double, char, boolean, byte, short"),
        ("b","Reference: String, arrays, objects"),
        ("sp",""),
        ("h1","Chapter 2: Object-Oriented Programming"),
        ("h2","Classes and Objects"),
        ("p","A class is a blueprint. An object is an instance of a class."),
        ("c","public class Student {\n    String name;\n    int age;\n\n    public Student(String name, int age) {\n        this.name = name;\n        this.age = age;\n    }\n\n    public void display() {\n        System.out.println(name + \" is \" + age);\n    }\n}\n\n// Creating object\nStudent s = new Student(\"Mayuri\", 20);\ns.display();"),
        ("h2","Four Pillars of OOP"),
        ("b","Encapsulation: Wrapping data and methods together, using private fields with getters/setters"),
        ("b","Inheritance: A class inherits properties from another using 'extends'"),
        ("b","Polymorphism: Same method behaves differently (method overloading and overriding)"),
        ("b","Abstraction: Hiding implementation details using abstract classes and interfaces"),
        ("h2","Inheritance Example"),
        ("c","class Animal {\n    void speak() { System.out.println(\"Animal speaks\"); }\n}\n\nclass Dog extends Animal {\n    @Override\n    void speak() { System.out.println(\"Woof!\"); }\n}\n\nAnimal a = new Dog(); // Polymorphism\na.speak(); // prints: Woof!"),
        ("sp",""),
        ("h1","Chapter 3: Exception Handling"),
        ("c","try {\n    int result = 10 / 0;\n} catch (ArithmeticException e) {\n    System.out.println(\"Cannot divide by zero: \" + e.getMessage());\n} finally {\n    System.out.println(\"This always executes\");\n}"),
        ("p","Common exceptions: NullPointerException, ArrayIndexOutOfBoundsException, ClassCastException, IOException."),
        ("sp",""),
        ("h1","Chapter 4: Collections Framework"),
        ("h2","ArrayList"),
        ("c","import java.util.ArrayList;\nArrayList<String> list = new ArrayList<>();\nlist.add(\"Java\");\nlist.add(\"Python\");\nSystem.out.println(list.get(0)); // Java"),
        ("h2","HashMap"),
        ("c","import java.util.HashMap;\nHashMap<String, Integer> map = new HashMap<>();\nmap.put(\"Math\", 90);\nmap.put(\"Science\", 85);\nSystem.out.println(map.get(\"Math\")); // 90"),
        ("h2","Interfaces: List, Set, Map"),
        ("b","List: Ordered, allows duplicates. ArrayList, LinkedList"),
        ("b","Set: No duplicates. HashSet, TreeSet"),
        ("b","Map: Key-value pairs. HashMap, TreeMap"),
    ])

def python():
    return build_pdf("python.pdf", "Python Programming – Complete Study Guide", [
        ("h1","Chapter 1: Python Basics"),
        ("p","Python is a high-level, interpreted, dynamically-typed programming language known for its simplicity and readability."),
        ("h2","Variables and Data Types"),
        ("c","# Dynamic typing\nx = 10          # int\ny = 3.14        # float\nname = \"Mayuri\" # str\nflag = True     # bool\n\n# Type checking\nprint(type(x))  # <class 'int'>"),
        ("h2","String Operations"),
        ("c","s = \"Hello, World!\"\nprint(s.upper())       # HELLO, WORLD!\nprint(s.lower())       # hello, world!\nprint(s[0:5])          # Hello\nprint(s.replace(\"Hello\",\"Hi\")) # Hi, World!\nprint(len(s))          # 13"),
        ("sp",""),
        ("h1","Chapter 2: Control Flow"),
        ("h2","If-Elif-Else"),
        ("c","marks = 75\nif marks >= 90:\n    print(\"Grade A\")\nelif marks >= 75:\n    print(\"Grade B\")\nelif marks >= 60:\n    print(\"Grade C\")\nelse:\n    print(\"Fail\")"),
        ("h2","Loops"),
        ("c","# For loop\nfor i in range(1, 6):\n    print(i)  # 1 2 3 4 5\n\n# While loop\nn = 1\nwhile n <= 5:\n    print(n)\n    n += 1\n\n# List comprehension\nsquares = [x**2 for x in range(1,6)]\nprint(squares)  # [1, 4, 9, 16, 25]"),
        ("sp",""),
        ("h1","Chapter 3: Functions"),
        ("c","def greet(name, greeting=\"Hello\"):\n    \"\"\"Greet a person.\"\"\"\n    return f\"{greeting}, {name}!\"\n\nprint(greet(\"Mayuri\"))          # Hello, Mayuri!\nprint(greet(\"Ravi\", \"Hi\"))      # Hi, Ravi!\n\n# Lambda function\nsquare = lambda x: x**2\nprint(square(5))  # 25"),
        ("h2","*args and **kwargs"),
        ("c","def total(*args):\n    return sum(args)\n\nprint(total(1, 2, 3, 4))  # 10\n\ndef show_info(**kwargs):\n    for key, value in kwargs.items():\n        print(f\"{key}: {value}\")\n\nshow_info(name=\"Mayuri\", age=20)"),
        ("sp",""),
        ("h1","Chapter 4: Data Structures in Python"),
        ("h2","Lists"),
        ("c","fruits = [\"apple\", \"banana\", \"cherry\"]\nfruits.append(\"mango\")\nfruits.remove(\"banana\")\nfruits.sort()\nprint(fruits)  # ['apple', 'cherry', 'mango']"),
        ("h2","Dictionaries"),
        ("c","student = {\"name\": \"Mayuri\", \"marks\": 90, \"grade\": \"A\"}\nprint(student[\"name\"])     # Mayuri\nstudent[\"marks\"] = 95     # update\nfor key, val in student.items():\n    print(f\"{key}: {val}\")"),
        ("h2","Tuples and Sets"),
        ("c","t = (1, 2, 3)  # Immutable\ns = {1, 2, 2, 3}  # No duplicates → {1, 2, 3}"),
        ("sp",""),
        ("h1","Chapter 5: Object-Oriented Python"),
        ("c","class Animal:\n    def __init__(self, name):\n        self.name = name\n\n    def speak(self):\n        return f\"{self.name} makes a sound.\"\n\nclass Dog(Animal):\n    def speak(self):\n        return f\"{self.name} says Woof!\"\n\ndog = Dog(\"Buddy\")\nprint(dog.speak())  # Buddy says Woof!"),
        ("sp",""),
        ("h1","Chapter 6: File Handling and Exceptions"),
        ("c","# Writing to file\nwith open(\"data.txt\", \"w\") as f:\n    f.write(\"Hello from Python!\")\n\n# Reading from file\nwith open(\"data.txt\", \"r\") as f:\n    content = f.read()\n    print(content)\n\n# Exception handling\ntry:\n    num = int(input(\"Enter number: \"))\n    print(10 / num)\nexcept ValueError:\n    print(\"Not a valid number\")\nexcept ZeroDivisionError:\n    print(\"Cannot divide by zero\")"),
    ])

def c_programming():
    return build_pdf("c_programming.pdf", "C Programming – Complete Study Guide", [
        ("h1","Chapter 1: Introduction to C"),
        ("p","C is a general-purpose, procedural programming language developed by Dennis Ritchie. It is the foundation for many modern languages. C is fast, low-level access to memory, and widely used in system programming."),
        ("h2","Basic Structure"),
        ("c","#include <stdio.h>\n\nint main() {\n    printf(\"Hello, World!\\n\");\n    return 0;\n}"),
        ("h2","Data Types"),
        ("b","int: Integer (4 bytes). Example: int x = 10;"),
        ("b","float: Floating point (4 bytes). Example: float pi = 3.14;"),
        ("b","double: Double precision float (8 bytes)"),
        ("b","char: Single character (1 byte). Example: char c = 'A';"),
        ("sp",""),
        ("h1","Chapter 2: Control Structures"),
        ("h2","If-Else"),
        ("c","int marks = 75;\nif (marks >= 90) {\n    printf(\"Grade A\\n\");\n} else if (marks >= 75) {\n    printf(\"Grade B\\n\");\n} else {\n    printf(\"Fail\\n\");\n}"),
        ("h2","Loops"),
        ("c","// For loop\nfor (int i = 1; i <= 5; i++) {\n    printf(\"%d \", i);\n}\n\n// While loop\nint n = 1;\nwhile (n <= 5) {\n    printf(\"%d \", n);\n    n++;\n}\n\n// Do-while\ndo {\n    printf(\"Enter positive: \");\n    scanf(\"%d\", &n);\n} while (n <= 0);"),
        ("sp",""),
        ("h1","Chapter 3: Functions"),
        ("c","// Function declaration\nint add(int a, int b);\n\n// Function definition\nint add(int a, int b) {\n    return a + b;\n}\n\nint main() {\n    int result = add(5, 3);\n    printf(\"Sum = %d\\n\", result);  // Sum = 8\n    return 0;\n}"),
        ("h2","Recursion"),
        ("c","int factorial(int n) {\n    if (n == 0) return 1;\n    return n * factorial(n - 1);\n}\n\n// factorial(5) = 5*4*3*2*1 = 120"),
        ("sp",""),
        ("h1","Chapter 4: Arrays and Pointers"),
        ("h2","Arrays"),
        ("c","int arr[5] = {10, 20, 30, 40, 50};\nfor (int i = 0; i < 5; i++) {\n    printf(\"%d \", arr[i]);\n}\n\n// 2D Array\nint matrix[2][3] = {{1,2,3},{4,5,6}};"),
        ("h2","Pointers"),
        ("c","int x = 10;\nint *ptr = &x;   // ptr holds address of x\n\nprintf(\"%d\\n\", *ptr);  // 10 (dereferencing)\nprintf(\"%p\\n\", ptr);   // address of x\n\n*ptr = 20;  // changes x to 20"),
        ("p","Pointers and arrays: array name is a pointer to its first element. arr[i] is equivalent to *(arr+i)."),
        ("sp",""),
        ("h1","Chapter 5: Structures and File Handling"),
        ("h2","Structures"),
        ("c","struct Student {\n    char name[50];\n    int age;\n    float marks;\n};\n\nstruct Student s1;\nstrcpy(s1.name, \"Mayuri\");\ns1.age = 20;\ns1.marks = 95.5;\nprintf(\"%s: %.1f\\n\", s1.name, s1.marks);"),
        ("h2","File Handling"),
        ("c","FILE *fp = fopen(\"data.txt\", \"w\");\nif (fp != NULL) {\n    fprintf(fp, \"Hello, File!\\n\");\n    fclose(fp);\n}\n\nfp = fopen(\"data.txt\", \"r\");\nchar line[100];\nfgets(line, 100, fp);\nprintf(\"%s\", line);\nfclose(fp);"),
    ])

def data_structures():
    return build_pdf("data_structures.pdf", "Data Structures – Complete Study Guide", [
        ("h1","Chapter 1: Arrays"),
        ("p","An array is a collection of elements of the same data type stored in contiguous memory locations. Access time: O(1). Search time: O(n) linear, O(log n) binary search."),
        ("h2","Array Operations"),
        ("b","Access: arr[i] – O(1)"),
        ("b","Insertion at end: O(1) amortized"),
        ("b","Insertion at beginning/middle: O(n)"),
        ("b","Deletion: O(n)"),
        ("b","Search (unsorted): O(n), Search (sorted): O(log n)"),
        ("sp",""),
        ("h1","Chapter 2: Linked Lists"),
        ("p","A linked list consists of nodes where each node contains data and a pointer to the next node."),
        ("h2","Types"),
        ("b","Singly Linked List: Each node points to next only"),
        ("b","Doubly Linked List: Each node points to both next and previous"),
        ("b","Circular Linked List: Last node points back to first"),
        ("h2","Operations"),
        ("b","Insertion at head: O(1)"),
        ("b","Insertion at tail: O(n) singly, O(1) with tail pointer"),
        ("b","Deletion: O(1) if node reference known, O(n) for search"),
        ("b","Search: O(n)"),
        ("p","Advantage over arrays: Dynamic size, efficient insertion/deletion. Disadvantage: No random access."),
        ("sp",""),
        ("h1","Chapter 3: Stacks"),
        ("p","A stack is a LIFO (Last In, First Out) data structure. Operations: push (add), pop (remove), peek (view top)."),
        ("h2","Applications"),
        ("b","Function call management (call stack)"),
        ("b","Expression evaluation and conversion (infix to postfix)"),
        ("b","Undo/Redo operations"),
        ("b","Browser history (back button)"),
        ("h2","Implementation"),
        ("c","# Python Stack using list\nstack = []\nstack.append(10)  # push\nstack.append(20)\nstack.append(30)\nprint(stack.pop())  # 30 - pop\nprint(stack[-1])    # 20 - peek"),
        ("sp",""),
        ("h1","Chapter 4: Queues"),
        ("p","A queue is a FIFO (First In, First Out) data structure. Operations: enqueue (add to rear), dequeue (remove from front)."),
        ("h2","Types"),
        ("b","Simple Queue: Linear, one end in one end out"),
        ("b","Circular Queue: Rear wraps around to front"),
        ("b","Priority Queue: Elements have priorities, highest served first"),
        ("b","Deque (Double Ended Queue): Insert/delete from both ends"),
        ("sp",""),
        ("h1","Chapter 5: Trees"),
        ("h2","Binary Tree"),
        ("p","Each node has at most two children (left and right). Root is the topmost node. Leaf nodes have no children."),
        ("h2","Binary Search Tree (BST)"),
        ("p","For every node: all left subtree values < node value < all right subtree values."),
        ("b","Search: O(log n) average, O(n) worst case"),
        ("b","Insertion: O(log n) average"),
        ("b","Deletion: O(log n) average"),
        ("h2","Tree Traversals"),
        ("b","Inorder (Left-Root-Right): Gives sorted order for BST"),
        ("b","Preorder (Root-Left-Right): Used for copying tree"),
        ("b","Postorder (Left-Right-Root): Used for deleting tree"),
        ("sp",""),
        ("h1","Chapter 6: Sorting Algorithms"),
        ("h2","Bubble Sort – O(n²)"),
        ("c","def bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(0, n-i-1):\n            if arr[j] > arr[j+1]:\n                arr[j], arr[j+1] = arr[j+1], arr[j]\n    return arr"),
        ("h2","Quick Sort – O(n log n) average"),
        ("c","def quick_sort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr)//2]\n    left  = [x for x in arr if x < pivot]\n    mid   = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quick_sort(left) + mid + quick_sort(right)"),
        ("h2","Merge Sort – O(n log n)"),
        ("p","Divides array in half, recursively sorts each half, then merges. Always O(n log n) regardless of input. Requires O(n) extra space."),
        ("sp",""),
        ("h1","Chapter 7: Graphs"),
        ("p","A graph G = (V, E) consists of vertices V and edges E. Directed graphs have one-way edges; undirected graphs have two-way edges."),
        ("h2","Graph Traversals"),
        ("b","BFS (Breadth First Search): Uses queue. Visits level by level. Finds shortest path in unweighted graph. Time: O(V+E)."),
        ("b","DFS (Depth First Search): Uses stack/recursion. Explores as deep as possible before backtracking. Time: O(V+E)."),
        ("h2","Hashing"),
        ("p","A hash table stores key-value pairs. Hash function maps key to index. Ideal time complexity: O(1) for insert, delete, search."),
        ("p","Collision resolution: Chaining (linked lists at each index), Open addressing (linear/quadratic probing)."),
    ])

# ── Generate all PDFs ─────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Generating TutorNow study material PDFs...\n")
    files = [
        mathematics(),
        physics(),
        chemistry(),
        computer_science(),
        java(),
        python(),
        c_programming(),
        data_structures(),
    ]
    print(f"\n✅ Generated {len(files)} PDFs in '{OUT_DIR}/' folder.")
    print("\nNext steps:")
    print("1. Log in as Admin on TutorNow")
    print("2. Go to Admin → Knowledge Library")
    print("3. Upload each PDF with the matching subject")
    print("4. Students can then ask questions from these materials!")
