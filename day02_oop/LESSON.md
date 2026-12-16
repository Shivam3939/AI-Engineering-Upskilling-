    # Day 2 lesson: Object-oriented Python

    Read this before `exercises.py`. Each section matches an exercise and ends with a
    **Check yourself** question. Type the examples into a Python shell (`python` from the
    activated venv) rather than just reading them. Allow 60–90 minutes.

    | Section | Concept | Exercise |
    |---|---|---|
    | 1 | Classes, `__init__`, `self`, attributes | 1 |
    | 2 | The mutable default trap | 1 |
    | 3 | `@property` | 1 |
    | 4 | Dunder methods: `__repr__`, `__eq__`, `__len__` | 1 |
    | 5 | `@classmethod` and `@staticmethod` | 1, 2 |
    | 6 | Inheritance and `super()` | 3 |
    | 7 | Abstract base classes | 3 |
    | 8 | Dataclasses | 4 |
    | 9 | Composition ("has-a") | 4 |
    | 10 | Making objects iterable: `__iter__`, `__getitem__` | 4, 5 |
    | 11 | Operator overloading | 5 |
    | 12 | Custom exceptions | 6 |

    ---

    ## 1. Classes, `__init__`, and `self`

    A **class** is a blueprint; an **instance** (object) is one thing built from it.

    ```python
    class BankAccount:
        bank_name = "PyBank"              # class attribute: shared by ALL accounts

        def __init__(self, owner, balance=0):
            self.owner = owner            # instance attributes: one copy per object
            self.balance = balance

        def deposit(self, amount):        # a method: a function that receives the instance
            self.balance += amount
            return self.balance

    a = BankAccount("Asha", 100)
    b = BankAccount("Ravi")
    a.deposit(50)
    print(a.balance, b.balance)           # 150 0
    print(a.bank_name, b.bank_name)       # PyBank PyBank
    ```

    - `__init__` runs automatically when you write `BankAccount(...)`. It **sets up** the object; it doesn't return anything.
    - `self` is the object the method was called on. `a.deposit(50)` is really `BankAccount.deposit(a, 50)`.
    - Anything you want the object to remember must be stored on `self` (`self.owner = owner`). A plain local variable disappears when `__init__` ends.

    **Check yourself:** what goes wrong if you write `owner = owner` instead of `self.owner = owner`?

    ---

    ## 2. The mutable default trap

    Default argument values are created **once**, when the function is defined, not on every call.

    ```python
    class Playlist:
        def __init__(self, name, songs=[]):     # BUG: one list shared by every playlist
            self.name = name
            self.songs = songs

    p1 = Playlist("gym")
    p2 = Playlist("sleep")
    p1.songs.append("Eye of the Tiger")
    print(p2.songs)                              # ['Eye of the Tiger']  ← surprise!
    ```

    The fix: default to `None`, then create a fresh object inside the function.

    ```python
    class Playlist:
        def __init__(self, name, songs=None):
            self.name = name
            self.songs = songs if songs is not None else []
    ```

    Use `is not None` rather than `songs or []`: with `or`, a caller who passes their own empty list would silently get a different list.

    This applies to `[]`, `{}`, `set()`, and any other mutable default.

    **Check yourself:** is `def f(x=0)` safe? What about `def f(x=())`? (Hint: can you change an int or a tuple in place?)

    ---

    ## 3. `@property`: computed, read-only attributes

    A property looks like an attribute but runs a method each time it's read.

    ```python
    class Rectangle:
        def __init__(self, width, height):
            self.width = width
            self.height = height

        @property
        def area(self):
            return self.width * self.height

    r = Rectangle(3, 4)
    print(r.area)          # 12, with no parentheses
    r.width = 10
    print(r.area)          # 40, always up to date because it's recomputed
    r.area = 5             # AttributeError: a property with no setter is read-only
    ```

    Use a property when a value can be **derived** from other attributes. Storing it separately
    means it can go stale when the other attributes change.

    Strings have a handy method for counting words: `"  a  b\nc ".split()` with **no argument**
    splits on any whitespace and drops empty pieces, giving `['a', 'b', 'c']`.

    **Check yourself:** why is `r.area` better than storing `self.area = width * height` in `__init__`?

    ---

    ## 4. Dunder ("double underscore") methods

    Python calls special methods when you use built-in syntax on your object:

    | You write | Python calls |
    |---|---|
    | `repr(x)` or seeing `x` in the shell | `x.__repr__()` |
    | `x == y` | `x.__eq__(y)` |
    | `len(x)` | `x.__len__()` |
    | `x + y` | `x.__add__(y)` |
    | `x(...)` | `x.__call__(...)` |

    ```python
    class Money:
        def __init__(self, amount, currency):
            self.amount = amount
            self.currency = currency

        def __repr__(self):
            return f"Money({self.amount!r}, {self.currency!r})"

        def __eq__(self, other):
            if not isinstance(other, Money):
                return NotImplemented
            return (self.amount, self.currency) == (other.amount, other.currency)

    print(Money(5, "USD"))                   # Money(5, 'USD')
    print(Money(5, "USD") == Money(5, "USD"))  # True  (without __eq__ this is False!)
    print(Money(5, "USD") == 5)              # False
    ```

    Key details:
    - `!r` in an f-string uses `repr()` of the value, which adds quotes around strings: `f"{'hi'!r}"` gives `'hi'`.
    - Without `__eq__`, `==` checks whether two names point to the **same object**, not whether they hold equal data.
    - `return NotImplemented` (a special value, not an error) tells Python "I don't know how to compare with that type".
    Python then tries the other object's `__eq__`, and falls back to `False`.
    Don't confuse it with `raise NotImplementedError`, which is an exception meaning "this method isn't written yet".
    - Comparing tuples `(a, b) == (c, d)` is a neat way to compare several fields at once.

    **Check yourself:** what does `Money(5, "USD") == "hello"` return, and which line decides it?

    ---

    ## 5. `@classmethod` and `@staticmethod`

    ```python
    class Temperature:
        def __init__(self, celsius):
            self.celsius = celsius

        @classmethod
        def from_fahrenheit(cls, f):          # receives the CLASS, not an instance
            return cls((f - 32) * 5 / 9)      # cls(...) builds a new instance

        @staticmethod
        def is_freezing(celsius):             # receives neither; just a function in the class
            return celsius <= 0

    t = Temperature.from_fahrenheit(212)
    print(t.celsius)                          # 100.0
    print(Temperature.is_freezing(-3))        # True; no instance needed
    ```

    - **classmethod** = an alternative constructor. Use `cls(...)`, not `Temperature(...)`, so subclasses get instances of the subclass.
    - **staticmethod** = a helper that logically belongs to the class but needs no `self` or `cls`.
    - Getting optional keys from a dict: `data.get("key")` returns `None` if the key is missing (while `data["key"]` raises `KeyError`).

    ### Looping with a step (useful for exercise 2)

    ```python
    text = "abcdefghij"
    for start in range(0, len(text), 4):     # start = 0, 4, 8
        print(start, text[start:start + 4])  # 'abcd', 'efgh', 'ij'
    ```

    Slicing past the end of a string is safe: `"abc"[1:100]` is `"bc"`. Think about what step
    size gives you overlapping windows, and when the loop should stop.

    **Check yourself:** with `range(0, 10, 3)`, what values does `start` take?

    ---

    ## 6. Inheritance and `super()`

    A subclass ("child") gets every method of its parent and can **override** some of them.

    ```python
    class Animal:
        def __init__(self, name, sound="..."):
            self.name = name
            self.sound = sound

        def speak(self):
            return f"{self.name} says {self.sound}"

    class Dog(Animal):
        def __init__(self, name):
            super().__init__(name, sound="woof")   # run the parent's setup

    class LoudDog(Dog):
        def speak(self):
            normal = super().speak()               # reuse the parent's version...
            return normal.upper() + "!"            # ...then add to it

    d = LoudDog("Rex")
    print(d.speak())                    # REX SAYS WOOF!
    print(isinstance(d, Animal))        # True: a LoudDog IS-A Dog IS-A Animal
    print(LoudDog.__mro__)              # the order Python searches for methods
    ```

    - `super()` means "the next class up in the chain". `super().speak()` calls the parent's `speak`, even though `LoudDog` overrides it.
    - **Reuse, don't copy.** If the parent's logic changes, children that call `super()` pick up the change automatically.
    - If a child must skip the parent's `__init__` (for example, the parent hard-codes a value you need to change),
    you can call a specific ancestor directly: `Animal.__init__(self, name, "grr")`.

    **Check yourself:** if `Dog` defined `speak()` too, which version would `super().speak()` inside `LoudDog` call?

    ---

    ## 7. Abstract base classes (ABCs): defining an interface

    An ABC says "every subclass **must** implement these methods". You can't instantiate the ABC itself.

    ```python
    from abc import ABC, abstractmethod

    class Shape(ABC):
        @abstractmethod
        def area(self): ...

        def describe(self):                         # concrete method that uses the abstract one
            return f"{type(self).__name__} with area {self.area():.1f}"

    class Circle(Shape):
        def __init__(self, r):
            self.r = r

        def area(self):
            return 3.14159 * self.r ** 2

    print(Circle(2).describe())   # Circle with area 12.6
    Shape()                       # TypeError: Can't instantiate abstract class Shape
    ```

    This is the **template method pattern**: the parent's `describe()` holds the shared logic and calls
    `area()`, which each child fills in. Real LLM libraries work this way. A base client handles
    validation, retries and logging, and each provider subclass implements only the API call.

    `__call__` makes an instance callable like a function:

    ```python
    class Greeter:
        def __call__(self, name):
            return f"Hi {name}"

    g = Greeter()
    print(g("Asha"))     # Hi Asha
    ```

    **Check yourself:** what error do you get if a subclass of `Shape` forgets to define `area`, and *when* does it happen?

    ---

    ## 8. Dataclasses

    For classes that mainly hold data, `@dataclass` writes `__init__`, `__repr__` and `__eq__` for you.

    ```python
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class Point:
        x: float
        y: float

    p = Point(1, 2)
    print(p)                  # Point(x=1, y=2)
    print(p == Point(1, 2))   # True
    p.x = 5                   # FrozenInstanceError: frozen=True makes it immutable
    ```

    | | `@dataclass` | Pydantic `BaseModel` (Day 1) |
    |---|---|---|
    | Validates or converts types | No (hints are just documentation) | Yes (`"7"` becomes `7`, bad data raises an error) |
    | Speed and dependencies | Built-in, fast | External library |
    | Best for | Internal value objects | Data from outside: APIs, JSON, user input, LLM output |

    **Check yourself:** `Point("a", "b")` — does it raise an error? Would a Pydantic model?

    ---

    ## 9. Composition: "has-a" instead of "is-a"

    Inheritance says a `LoudDog` **is a** `Dog`. Composition says an object **has** other objects and
    delegates work to them.

    ```python
    class Engine:
        def start(self):
            return "vroom"

    class Car:
        def __init__(self, engine=None):
            self.engine = engine if engine is not None else Engine()   # Car HAS-AN Engine

        def drive(self):
            return f"{self.engine.start()}, driving!"

    class ElectricEngine(Engine):
        def start(self):
            return "hum"

    print(Car().drive())                     # vroom, driving!
    print(Car(ElectricEngine()).drive())     # hum, driving!  (swap the part, keep the car)
    ```

    Prefer composition when you want to **swap parts** (a different LLM, a different memory store) without
    writing a new subclass for every combination. Also note the `None` default from section 2: each `Car` gets its own `Engine`.

    ### `collections.deque`: a list with a size limit

    ```python
    from collections import deque

    recent = deque(maxlen=3)
    for n in range(5):
        recent.append(n)
    print(list(recent))      # [2, 3, 4]: the oldest items fall off automatically
    ```

    **Check yourself:** why is `Chatbot(llm, memory)` more flexible than `class Chatbot(EchoLLM)`?

    ---

    ## 10. Making objects iterable and indexable

    ```python
    class Team:
        def __init__(self, *members):     # *members collects all positional args into a tuple
            self.members = list(members)

        def __len__(self):
            return len(self.members)

        def __iter__(self):               # makes `for m in team` and list(team) work
            return iter(self.members)

        def __getitem__(self, i):         # makes team[0] work
            return self.members[i]

    t = Team("Asha", "Ravi", "Meera")
    print(len(t), t[0], list(t))          # 3 Asha ['Asha', 'Ravi', 'Meera']
    for name in t:
        print(name)
    ```

    The easy approach is to **delegate** to a container you already hold: `iter(self.members)`.

    Joining strings: `"\n".join(["a", "b"])` gives `"a\nb"`. You can pass a generator expression straight in:
    `", ".join(f"{k}={v}" for k, v in pairs)`.

    **Check yourself:** what does `Team("a", "b")` store in `members` — a tuple or a list?

    ---

    ## 11. Operator overloading

    ```python
    class Money:
        def __init__(self, amount):
            self.amount = amount

        def __add__(self, other):            # m1 + m2
            return Money(self.amount + other.amount)

        def __mul__(self, factor):           # m * 3
            return Money(self.amount * factor)

        def __rmul__(self, factor):          # 3 * m  ("reflected" multiply)
            return self.__mul__(factor)

        def __repr__(self):
            return f"Money({self.amount})"

    print(Money(5) + Money(7))   # Money(12)
    print(Money(5) * 3)          # Money(15)
    print(3 * Money(5))          # Money(15)
    ```

    Why `__rmul__`? For `3 * m`, Python first asks `int.__mul__(3, m)`. The int doesn't know about `Money`,
    so it returns `NotImplemented`, and Python then tries `m.__rmul__(3)`.

    Other operators you'll need: `__matmul__` is the `@` operator (normally used for matrix and dot products),
    and `__abs__` is called by `abs(x)`.

    `zip` pairs up two sequences, which is handy for element-wise math:

    ```python
    a, b = [1, 2, 3], [4, 5, 6]
    print([x + y for x, y in zip(a, b)])    # [5, 7, 9]
    print(sum(x * y for x, y in zip(a, b))) # 32  (this is the "dot product")
    ```

    ### Why vectors matter for AI

    An **embedding** turns text into a list of numbers (a vector) so that texts with similar meaning get similar vectors.
    **Cosine similarity** measures how closely two vectors point in the same direction:

    ```
    cosine(a, b) = (a · b) / (|a| × |b|)
    ```

    - `a · b` is the dot product (above); `|a|` is the vector's length, `sqrt(a · a)`.
    - The result is 1 for the same direction, 0 for unrelated (perpendicular), and −1 for opposite.

    A vector database like Qdrant (Days 10–15) uses this comparison to find the chunks most similar to a question.

    **Check yourself:** what is the cosine similarity of `[1, 0]` and `[0, 1]`? Why can't you compute it for `[0, 0]`?

    ---

    ## 12. Custom exceptions

    Build a hierarchy so callers can catch errors **broadly** (any API error) or **precisely** (just rate limits).

    ```python
    class PaymentError(Exception):
        """Base class for every payment problem."""

    class CardDeclined(PaymentError):
        def __init__(self, reason):
            self.reason = reason                         # store data for code that catches it
            super().__init__(f"card declined: {reason}") # this becomes str(error)

    try:
        raise CardDeclined("insufficient funds")
    except PaymentError as e:          # also catches CardDeclined, because it's a subclass
        print(e)                       # card declined: insufficient funds
        print(e.reason)                # insufficient funds
    ```

    Rules of thumb:
    - **Catch only what you can handle.** `except PaymentError:` is good; a bare `except:` or `except Exception:`
    hides real bugs, such as a typo raising `NameError`.
    - Pass the message to `super().__init__(...)` so `str(e)` and tracebacks show it.
    - An exception you don't catch keeps travelling up to the caller. That's often what you want.

    **Check yourself:** with `except PaymentError`, what happens if the code inside `try` raises `KeyError`?

    ---

    ## Ready?

    You should now be able to explain:
    - [ ] why `metadata=None` is safer than `metadata={}`
    - [ ] the difference between `NotImplemented` and `NotImplementedError`
    - [ ] when to use a property, a classmethod, or a staticmethod
    - [ ] what `super()` does, and why reusing it beats copying code
    - [ ] why an ABC can't be instantiated
    - [ ] inheritance ("is-a") vs. composition ("has-a")
    - [ ] why `3 * v` needs `__rmul__`
    - [ ] what cosine similarity measures

    Now open `exercises.py` and run `pytest day02_oop -v -k Document`.
