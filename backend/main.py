import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import engine, Base, SessionLocal
import models
import auth as auth_utils
from routers import auth, tutors, availability, bookings, payments, reviews, admin, notifications, tracking, video, uploads, rag
from websocket import manager


def ensure_admin_exists():
    """Auto-create the one predefined Admin account if it doesn't already exist."""
    db = SessionLocal()
    try:
        admin_user = db.query(models.User).filter(models.User.role == "Admin").first()
        if not admin_user:
            hashed_pw = auth_utils.get_password_hash("Admin@TutorNow2024!")
            admin_user = models.User(
                name="System Admin",
                email="admin@tutornow.com",
                mobile="9000000000",
                password=hashed_pw,
                role="Admin",
                is_suspended=False,
            )
            db.add(admin_user)
            db.commit()
            print("[SUCCESS] Admin account created: admin@tutornow.com / Admin@TutorNow2024!")
        else:
            print(f"[OK] Admin account already exists: {admin_user.email}")
    finally:
        db.close()


def ensure_rag_seeded():
    """
    Auto-seed the RAG knowledge base from embedded study content on every startup.
    If the DB already has chunks, this is a no-op (idempotent).
    This ensures the knowledge base survives Render free-tier restarts.
    """
    import re, math, uuid as _uuid
    db = SessionLocal()
    try:
        existing = db.query(models.RAGChunk).count()
        if existing > 0:
            print(f"[OK] RAG knowledge base already has {existing} chunks — skipping seed.")
            return

        print("[RAG] Knowledge base empty — seeding study materials...")

        # ── Embedded study content (key topics per subject) ───────────────
        STUDY_CONTENT = {
            "Mathematics": """
Mathematics is the study of numbers equations and logical reasoning.
Chapter 1: Algebra. A linear equation has the form ax + b = 0. Solution: x = -b/a.
A quadratic equation has the form ax squared plus bx plus c equals zero.
The quadratic formula is x equals negative b plus or minus square root of b squared minus 4ac divided by 2a.
The discriminant D equals b squared minus 4ac. If D greater than 0 two real roots. If D equals 0 one root. If D less than 0 no real roots.
Example: Solve x squared minus 5x plus 6 equals 0. Answer x equals 3 or x equals 2.
Polynomials: degree is highest power. Factor theorem: x minus a is a factor if f of a equals 0.

Chapter 2: Trigonometry. sin theta equals opposite over hypotenuse.
cos theta equals adjacent over hypotenuse. tan theta equals sin over cos.
Identities: sin squared theta plus cos squared theta equals 1.
1 plus tan squared theta equals sec squared theta.
Standard angles: sin 30 equals half, sin 45 equals 1 over root 2, sin 60 equals root 3 over 2.

Chapter 3: Calculus. Differentiation: d by dx of x to the power n equals n times x to the power n minus 1.
Derivative of sin x is cos x. Derivative of cos x is negative sin x. Derivative of e to x is e to x.
Integration: integral of x to n dx equals x to n plus 1 over n plus 1 plus C.
Chain rule: derivative of f of g of x equals f prime of g of x times g prime of x.
Product rule: derivative of u times v equals u prime v plus u v prime.

Chapter 4: Statistics. Mean equals sum of values divided by number of values.
Median is the middle value when data is sorted. Mode is the most frequent value.
Probability: P of A equals favorable outcomes divided by total outcomes. Range is 0 to 1.
            """,

            "Physics": """
Physics is the science of matter energy and their interactions.
Chapter 1: Newton's Laws of Motion.
Newton's First Law: A body stays at rest or uniform motion unless acted on by external force. This is inertia.
Newton's Second Law: F equals m times a. Force equals mass times acceleration. Unit is Newton. 1 Newton equals 1 kg m per s squared.
Newton's Third Law: Every action has equal and opposite reaction.
Example: A 5 kg object accelerates at 3 m/s squared. Force equals 5 times 3 equals 15 N.

Chapter 2: Kinematics - Equations of Motion.
v equals u plus at. s equals ut plus half at squared. v squared equals u squared plus 2as.
Where u is initial velocity, v is final velocity, a is acceleration, s is displacement, t is time.
Projectile motion: horizontal velocity is constant. Vertical motion uses gravity g equals 9.8 m/s squared.
Time of flight T equals 2u sin theta over g. Range R equals u squared sin 2 theta over g.

Chapter 3: Work Energy Power.
Work equals Force times displacement times cos theta. Unit is Joule.
Kinetic energy KE equals half mv squared. Potential energy PE equals mgh.
Conservation of energy: total mechanical energy KE plus PE remains constant.
Power equals work divided by time. Unit is Watt. 1 Watt equals 1 Joule per second.

Chapter 4: Waves. Speed equals frequency times wavelength v equals f lambda.
Sound speed in air is 343 m/s. Transverse waves: light. Longitudinal waves: sound.
Ohm's Law: V equals IR. Voltage equals current times resistance.
Series resistance: R total equals R1 plus R2 plus R3.
Parallel resistance: 1 over R equals 1 over R1 plus 1 over R2.
            """,

            "Chemistry": """
Chemistry is the science of matter its properties and reactions.
Chapter 1: Atomic Structure. Atom has nucleus with protons and neutrons, electrons in shells.
Atomic number equals number of protons. Mass number equals protons plus neutrons.
Electron shells fill as 2 8 18 32. Carbon Z equals 6 configuration is 2 4. Sodium Z equals 11 is 2 8 1.
Isotopes: same element different mass number. Carbon-12 and Carbon-14 are isotopes.

Chapter 2: Chemical Bonding. Ionic bond: transfer of electrons from metal to non-metal. Example NaCl.
Covalent bond: sharing electrons between non-metals. Example H2O water CO2 carbon dioxide.
Metallic bond: sea of electrons. Explains conductivity and malleability.

Chapter 3: Chemical Reactions.
Combination: A plus B gives AB. Example 2H2 plus O2 gives 2H2O.
Decomposition: AB gives A plus B. Example CaCO3 gives CaO plus CO2.
Displacement: Zn plus CuSO4 gives ZnSO4 plus Cu.
Neutralisation: acid plus base gives salt plus water.
Law of conservation of mass: matter cannot be created or destroyed.

Chapter 4: Acids Bases Salts.
Acids release H plus ions. pH less than 7. Strong acids: HCl H2SO4 HNO3.
Bases release OH minus ions. pH greater than 7. Strong bases: NaOH KOH.
pH scale: 0 to 6 acidic. 7 neutral. 8 to 14 basic. Pure water pH equals 7.

Chapter 5: Organic Chemistry.
Alkanes formula CnH2n plus 2. Methane CH4 Ethane C2H6. Single bonds only.
Alkenes formula CnH2n. Ethene C2H4. One double bond.
Alkynes formula CnH2n minus 2. Ethyne C2H2. One triple bond.
Functional groups: Alcohol OH, Aldehyde CHO, Ketone C equals O, Carboxylic acid COOH, Amine NH2.
            """,

            "Computer Science": """
Computer Science is the study of computation algorithms and programming.
Chapter 1: Computer Basics. CPU has ALU for calculations and CU control unit.
RAM is volatile temporary memory. ROM is non-volatile firmware. Cache is fast memory near CPU.
Secondary storage: HDD SSD permanent storage.

Chapter 2: Number Systems.
Binary base 2 uses digits 0 and 1. Each position is power of 2.
Example binary 1011 equals 1 times 8 plus 0 times 4 plus 1 times 2 plus 1 equals 11 decimal.
Hexadecimal base 16 uses 0 to 9 and A to F. FF equals 255 decimal.
Decimal to binary: divide by 2 record remainders.

Chapter 3: Operating Systems. OS manages hardware software resources.
Process management: creating scheduling terminating processes.
Memory management: allocating freeing memory.
File system management: organising files directories.
Batch OS: processes jobs in batches. Time-sharing OS: multiple users share CPU time.
Real-time OS: immediate response used in embedded systems. Distributed OS: manages multiple computers.

Chapter 4: Networking. LAN local area network small area building.
WAN wide area network large geographic area internet.
OSI model 7 layers: Physical Data Link Network Transport Session Presentation Application.
IP address used for routing. TCP provides reliable ordered delivery. UDP faster no guarantee.

Chapter 5: Database SQL.
SELECT star FROM students WHERE grade equals A.
INSERT INTO students values. UPDATE students SET grade. DELETE FROM students.
Normalisation: 1NF atomic values no repeating. 2NF no partial dependency. 3NF no transitive dependency.
            """,

            "Java": """
Java is an object oriented programming language used for building applications.
Chapter 1: Java Introduction. Java is object-oriented platform-independent language.
Java programs compile to bytecode running on JVM Java Virtual Machine. Write once run anywhere.
Data types: int long float double char boolean byte short are primitive types.
Hello World: public class HelloWorld with public static void main String args println Hello World.

Chapter 2: Object Oriented Programming OOP.
Class is a blueprint. Object is an instance of a class.
Constructor initialises object fields. this keyword refers to current object.
Four pillars of OOP:
Encapsulation: wrapping data and methods together using private fields with getters and setters.
Inheritance: a class inherits properties from another using extends keyword. Child class extends parent class.
Polymorphism: same method behaves differently. Method overloading same name different parameters. Method overriding subclass redefines parent method.
Abstraction: hiding implementation using abstract classes and interfaces.

Chapter 3: Exception Handling.
try block contains risky code. catch block handles specific exception. finally always executes.
Common exceptions: NullPointerException ArrayIndexOutOfBoundsException ClassCastException IOException.
throw keyword throws exception. throws keyword in method signature declares exceptions.

Chapter 4: Collections Framework.
ArrayList is dynamic array. add remove get methods. Allows duplicates ordered.
HashMap stores key value pairs. put get containsKey methods. Fast O1 lookup.
List interface: ArrayList LinkedList. Set interface: HashSet TreeSet no duplicates.
Map interface: HashMap TreeMap key value pairs.
Iterator is used to traverse collections.
            """,

            "Python": """
Python is a high-level interpreted programming language known for simplicity.
Chapter 1: Python Basics. Python is high-level interpreted dynamically typed language.
Variables: x equals 10 integer. y equals 3.14 float. name equals string. flag equals boolean True False.
String methods: upper lower replace len split join. Slicing s colon 5 gets first 5 characters.

Chapter 2: Control Flow.
if elif else conditions. Comparison operators: equals equals, not equals, greater less.
for loop: for i in range 1 6 print i gives 1 to 5.
while loop: while condition execute block.
List comprehension: squares equals x squared for x in range 1 6.
break exits loop. continue skips to next iteration.

Chapter 3: Functions in Python.
def keyword defines a function. def greet name: return Hello plus name.
Default parameters: def greet name greeting equals Hello colon.
Lambda function: square equals lambda x colon x squared. Anonymous functions.
args accepts variable positional arguments. kwargs accepts variable keyword arguments.
Return statement returns value from function.

Chapter 4: Python Data Structures.
List: ordered mutable allows duplicates. append remove sort methods.
Dictionary: key value pairs. dict name colon value. get update items methods.
Tuple: immutable ordered. Cannot change after creation.
Set: unordered no duplicates. add remove union intersection methods.

Chapter 5: OOP in Python. class keyword defines class. __init__ is constructor.
self refers to current instance. Inheritance: class Dog Animal colon inherits from Animal.
Override methods in child class. super() calls parent class method.

Chapter 6: File Handling. open function with mode r w a. with statement auto closes file.
try except handles exceptions. ValueError ZeroDivisionError FileNotFoundError common exceptions.
            """,

            "C Programming": """
C programming is a general purpose procedural language used for system programming.
Chapter 1: C Introduction. C is general purpose procedural language by Dennis Ritchie.
Fast low-level memory access. Foundation of modern languages. Used in system programming.
Basic structure: include stdio.h then int main with printf and return 0.
Data types: int 4 bytes, float 4 bytes, double 8 bytes, char 1 byte.
printf for output. scanf for input. Format specifiers %d integer %f float %c char %s string.

Chapter 2: Control Structures.
if else if else conditions. switch case for multiple values.
for loop: for int i equals 0 i less than n i plus plus.
while loop: while condition execute.
do while loop: executes at least once.

Chapter 3: Functions in C.
Function declaration gives prototype. Function definition gives implementation.
int add int a int b returns a plus b.
Recursion: function calls itself. Factorial n returns n times factorial n minus 1.
Base case needed to stop recursion.

Chapter 4: Arrays and Pointers.
Array: int arr 5 equals 10 20 30 40 50. Access arr bracket i. Zero indexed.
2D array: int matrix 2 bracket 3.
Pointer: variable storing memory address of another variable.
int x equals 10. int pointer ptr equals address of x.
Dereferencing: star ptr gives value at address. Pointer arithmetic: ptr plus plus moves to next element.
Arrays and pointers: array name is pointer to first element. arr bracket i equals star arr plus i.

Chapter 5: Structures and Files.
struct Student with char name int age float marks fields.
File handling: fopen fclose fread fwrite fprintf fscanf.
FILE pointer fp equals fopen filename mode. Modes: r read w write a append.
            """,

            "Data Structures": """
Data structures are ways of organising and storing data for efficient access and modification.
Chapter 1: Arrays. Collection of elements same type contiguous memory.
Access O1 constant time. Search unsorted On linear. Search sorted O log n binary search.
Insertion at end O1. Insertion at beginning On. Deletion On.

Chapter 2: Linked Lists. Nodes with data and pointer to next node.
Singly linked list: each node points to next only.
Doubly linked list: each node points to next and previous.
Circular linked list: last node points back to first.
Insertion at head O1. Search On linear. Advantage: dynamic size efficient insertion deletion.
Disadvantage: no random access.

Chapter 3: Stacks. LIFO last in first out data structure.
Operations: push add element, pop remove top element, peek view top without removing.
Applications: function call stack, expression evaluation infix to postfix, undo redo, browser back button.
Implementation using array or linked list.

Chapter 4: Queues. FIFO first in first out data structure.
Enqueue adds to rear. Dequeue removes from front.
Types: simple queue circular queue priority queue deque double ended queue.
Priority queue: element with highest priority served first.

Chapter 5: Trees and Binary Search Tree.
Binary tree: each node has at most two children left and right. Root is topmost node. Leaf nodes have no children.
Binary Search Tree BST: left subtree values less than node value, right subtree values greater than node value.
Search O log n average On worst. Insertion O log n average. Deletion O log n average.
Tree traversals: Inorder left root right gives sorted order for BST.
Preorder root left right used for copying tree.
Postorder left right root used for deleting tree.

Chapter 6: Sorting Algorithms. Bubble sort On squared. Quick sort On log n. Merge sort On log n.
Sorting: compare adjacent elements swap if out of order bubble sort.
Quick sort On log n average. Choose pivot partition array recursively sort left right halves.
Merge sort On log n always divide array merge sorted halves requires On extra space.
Insertion sort On squared build sorted array one element at a time.
Selection sort On squared find minimum element place in correct position.

Chapter 7: Hashing. Hash table stores key value pairs. Hash function maps key to index.
Ideal time O1 for insert delete search. Collision: two keys map to same index.
Chaining: linked list at each index. Open addressing: linear probing quadratic probing.

Chapter 8: Graphs. G equals V E vertices and edges. Directed vs undirected graphs.
BFS breadth first search uses queue visits level by level. Shortest path unweighted graph. Time OV plus E.
DFS depth first search uses stack explores deep before backtracking. Time OV plus E.
            """,
        }

        def chunk_text_seed(text, chunk_size=150, overlap=30):
            words = text.split()
            chunks, start = [], 0
            while start < len(words):
                end = min(start + chunk_size, len(words))
                chunk = " ".join(words[start:end]).strip()
                if chunk:
                    chunks.append(chunk)
                if end == len(words):
                    break
                start += chunk_size - overlap
            return chunks

        total_chunks = 0
        for subject, content in STUDY_CONTENT.items():
            doc_id = _uuid.uuid4().hex
            chunks = chunk_text_seed(content.strip())
            doc_row = models.RAGDocument(
                id=doc_id,
                subject=subject,
                document_name=f"TutorNow {subject} Study Guide",
                uploaded_by="System",
                chunk_count=len(chunks),
            )
            db.add(doc_row)
            for i, text in enumerate(chunks):
                db.add(models.RAGChunk(
                    id=f"{doc_id}_{i}",
                    doc_id=doc_id,
                    subject=subject,
                    document_name=f"TutorNow {subject} Study Guide",
                    text=text,
                    chunk_index=i,
                ))
            total_chunks += len(chunks)
            print(f"[RAG] Seeded {subject}: {len(chunks)} chunks")

        db.commit()
        print(f"[RAG] Knowledge base seeded with {total_chunks} total chunks across {len(STUDY_CONTENT)} subjects.")
    except Exception as e:
        print(f"[WARN] RAG seed error: {e}")
    finally:
        db.close()



@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    try:
        from supabase_sync import register_supabase_listeners, pull_initial_data_from_supabase
        register_supabase_listeners()
        pull_initial_data_from_supabase()
    except Exception as e:
        print(f"[WARN] Supabase sync setup error: {e}")
    ensure_admin_exists()
    try:
        from seed import seed_if_empty
        seed_if_empty()
    except Exception as e:
        print(f"[WARN] Auto-seed status: {e}")
    ensure_rag_seeded()
    yield
    # Shutdown (nothing to clean up)



app = FastAPI(
    title="TutorNow API",
    description="Real-Time On-Demand Tutor Booking Platform Backend",
    version="1.0.0",
    lifespan=lifespan,
)

# Create database tables automatically (also called in lifespan)
Base.metadata.create_all(bind=engine)

# CORS configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    print("[ERROR] GLOBAL EXCEPTION OCCURRED:")
    traceback.print_exc()

    err_str = str(exc)
    if "OperationalError" in type(exc).__name__ or "could not translate host name" in err_str or "psycopg2" in err_str or "sqlalchemy" in err_str.lower():
        return JSONResponse(
            status_code=500,
            content={"detail": "Database connection temporarily interrupted. Please try logging in again."}
        )

    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal Server Error: {str(exc)}"}
    )


# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to TutorNow API. Access documentation at /docs"}

@app.get("/api/server-time")
def get_server_time():
    """Returns exact UTC server timestamp for client synchronization."""
    import datetime
    now = datetime.datetime.utcnow()
    return {
        "utc_timestamp": now.isoformat() + "Z",
        "epoch_ms": int(now.timestamp() * 1000)
    }

# Include Routers
app.include_router(auth.router)
app.include_router(tutors.router)
app.include_router(availability.router)
app.include_router(bookings.router)
app.include_router(payments.router)
app.include_router(reviews.router)
app.include_router(admin.router)
app.include_router(notifications.router)
app.include_router(tracking.router)
app.include_router(video.router)
app.include_router(uploads.router)
app.include_router(rag.router)

# WebSocket Endpoint for Notifications
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"type": "ping", "data": "alive"})
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
    except Exception:
        manager.disconnect(user_id, websocket)

# WebSocket Endpoint for Live Tracking
@app.websocket("/ws/tracking/{booking_id}")
async def websocket_tracking_endpoint(websocket: WebSocket, booking_id: int):
    await manager.connect_tracking(booking_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"type": "ping", "data": "alive"})
    except WebSocketDisconnect:
        manager.disconnect_tracking(booking_id, websocket)
    except Exception:
        manager.disconnect_tracking(booking_id, websocket)

# WebSocket Endpoint for Real-time Native WebRTC Video Classroom & Whiteboard
@app.websocket("/ws/video/{booking_id}")
async def websocket_video_endpoint(websocket: WebSocket, booking_id: int):
    await manager.connect_video(booking_id, websocket)
    count = len(manager.video_connections.get(booking_id, []))
    try:
        # Send current room count to newly joined peer
        await websocket.send_json({"type": "room_state", "peer_count": count})
        # Notify other peers in room that a participant joined
        await manager.broadcast_video(booking_id, {"type": "peer_joined", "peer_count": count}, sender_socket=websocket)
        while True:
            data = await websocket.receive_json()
            # Broadcast WebRTC offer/answer/candidate/chat/whiteboard to the other party
            await manager.broadcast_video(booking_id, data, sender_socket=websocket)
    except WebSocketDisconnect:
        manager.disconnect_video(booking_id, websocket)
        remaining = len(manager.video_connections.get(booking_id, []))
        await manager.broadcast_video(booking_id, {"type": "peer_left", "peer_count": remaining}, sender_socket=websocket)
    except Exception:
        manager.disconnect_video(booking_id, websocket)
        remaining = len(manager.video_connections.get(booking_id, []))
        await manager.broadcast_video(booking_id, {"type": "peer_left", "peer_count": remaining}, sender_socket=websocket)

