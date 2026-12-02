
from langchain_core.tools import tool
import random
import re
import json

from study_buddy.performance import (
    save_quiz_session,
    get_quiz_session,
    save_quiz_result,
    get_connection,
)


QUESTIONS = {
    "python": [
        # EASY
        {
            "question": "Which keyword defines a function in Python?",
            "options": ["A. function", "B. def", "C. fun", "D. define"],
            "answer": "B",
            "explanation": "The def keyword defines a function.",
            "topic": "Functions",
            "difficulty": "easy",
        },
        {
            "question": "What is the output of len([10, 20, 30])?",
            "options": ["A. 2", "B. 3", "C. 4", "D. Error"],
            "answer": "B",
            "explanation": "The list contains three elements.",
            "topic": "Lists",
            "difficulty": "easy",
        },
        {
            "question": "Which collection stores key-value pairs?",
            "options": ["A. List", "B. Tuple", "C. Dictionary", "D. Set"],
            "answer": "C",
            "explanation": "A dictionary stores data as key-value pairs.",
            "topic": "Dictionaries",
            "difficulty": "easy",
        },

        # MEDIUM
        {
            "question": "Which data type is immutable?",
            "options": ["A. List", "B. Dictionary", "C. Set", "D. Tuple"],
            "answer": "D",
            "explanation": "A tuple cannot be modified after creation.",
            "topic": "Data Types",
            "difficulty": "medium",
        },
        {
            "question": "What does the range(1, 5) function generate?",
            "options": [
                "A. 1, 2, 3, 4",
                "B. 1, 2, 3, 4, 5",
                "C. 0, 1, 2, 3, 4",
                "D. 2, 3, 4, 5",
            ],
            "answer": "A",
            "explanation": "The stop value 5 is excluded from range().",
            "topic": "Loops",
            "difficulty": "medium",
        },
        {
            "question": "Which operator performs floor division in Python?",
            "options": ["A. /", "B. //", "C. %", "D. **"],
            "answer": "B",
            "explanation": "The // operator performs floor division.",
            "topic": "Operators",
            "difficulty": "medium",
        },
        {
            "question": "What is the purpose of the __init__ method?",
            "options": [
                "A. Destroy an object",
                "B. Initialize an object",
                "C. Import a module",
                "D. Define a loop",
            ],
            "answer": "B",
            "explanation": "__init__ initializes a newly created instance.",
            "topic": "Object-Oriented Programming",
            "difficulty": "medium",
        },

        # HARD
        {
            "question": "Which approach creates a shallow copy of a list?",
            "options": [
                "A. list.copy()",
                "B. list.clear()",
                "C. list.sort()",
                "D. list.reverse()",
            ],
            "answer": "A",
            "explanation": "The copy() method creates a shallow copy.",
            "topic": "List Operations",
            "difficulty": "hard",
        },
        {
            "question": "What does a Python generator primarily produce?",
            "options": [
                "A. All values stored immediately",
                "B. Values lazily using yield",
                "C. Only dictionary keys",
                "D. Compiled machine code",
            ],
            "answer": "B",
            "explanation": "Generators yield values lazily when iterated.",
            "topic": "Generators",
            "difficulty": "hard",
        },
        {
            "question": "What is the main purpose of a decorator in Python?",
            "options": [
                "A. Modify or extend function behavior",
                "B. Delete a function",
                "C. Convert a function into a class",
                "D. Stop exception handling",
            ],
            "answer": "A",
            "explanation": "Decorators wrap functions to extend or modify their behavior.",
            "topic": "Decorators",
            "difficulty": "hard",
        },

        # PYTHON QUESTIONS 11–50

        # EASY (11–19)
        {
            "question": "Which symbol is used for comments in Python?",
            "options": ["A. //", "B. #", "C. /*", "D. --"],
            "answer": "B",
            "explanation": "The hash symbol begins a single-line comment in Python.",
            "topic": "Python Fundamentals",
            "difficulty": "easy"
        },
        {
            "question": "Which function displays output in Python?",
            "options": ["A. echo()", "B. display()", "C. print()", "D. output()"],
            "answer": "C",
            "explanation": "The print() function displays output.",
            "topic": "Python Fundamentals",
            "difficulty": "easy"
        },
        {
            "question": "Which data type stores True or False values?",
            "options": ["A. int", "B. str", "C. bool", "D. float"],
            "answer": "C",
            "explanation": "The bool type represents Boolean values True and False.",
            "topic": "Data Types",
            "difficulty": "easy"
        },
        {
            "question": "Which operator is used for exponentiation in Python?",
            "options": ["A. ^", "B. **", "C. //", "D. %%"],
            "answer": "B",
            "explanation": "The ** operator performs exponentiation.",
            "topic": "Operators",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword is used to define a class in Python?",
            "options": ["A. object", "B. define", "C. class", "D. struct"],
            "answer": "C",
            "explanation": "The class keyword defines a class.",
            "topic": "Object-Oriented Programming",
            "difficulty": "easy"
        },
        {
            "question": "Which method adds an element to the end of a list?",
            "options": ["A. add()", "B. append()", "C. insertEnd()", "D. push()"],
            "answer": "B",
            "explanation": "The append() method adds an element to the end of a list.",
            "topic": "Lists",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword is used to exit a loop immediately?",
            "options": ["A. continue", "B. pass", "C. break", "D. stop"],
            "answer": "C",
            "explanation": "The break statement terminates the nearest enclosing loop.",
            "topic": "Control Flow",
            "difficulty": "easy"
        },
        {
            "question": "Which function returns the data type of an object?",
            "options": ["A. typeof()", "B. type()", "C. datatype()", "D. objectType()"],
            "answer": "B",
            "explanation": "The type() function returns the type of an object.",
            "topic": "Built-in Functions",
            "difficulty": "easy"
        },
        {
            "question": "Which collection stores unique elements?",
            "options": ["A. List", "B. Tuple", "C. Set", "D. String"],
            "answer": "C",
            "explanation": "A set is an unordered collection of distinct elements.",
            "topic": "Sets",
            "difficulty": "easy"
        },

        # MEDIUM (20–35)
        {
            "question": "What is the output of len('Python')?",
            "options": ["A. 5", "B. 6", "C. 7", "D. 8"],
            "answer": "B",
            "explanation": "The string Python contains six characters.",
            "topic": "Strings",
            "difficulty": "medium"
        },
        {
            "question": "What does the enumerate() function return when used in a loop?",
            "options": [
                "A. Only list values",
                "B. Index-value pairs",
                "C. Only dictionary keys",
                "D. Sorted elements"
            ],
            "answer": "B",
            "explanation": "enumerate() produces pairs containing an index and its corresponding value.",
            "topic": "Iterators",
            "difficulty": "medium"
        },
        {
            "question": "Which statement correctly creates a list comprehension containing squares of numbers from 0 to 4?",
            "options": [
                "A. [x**2 for x in range(5)]",
                "B. [x**2 range(5)]",
                "C. (x**2 for x in range(5))",
                "D. {x**2: range(5)}"
            ],
            "answer": "A",
            "explanation": "A list comprehension uses an expression followed by a for clause inside square brackets.",
            "topic": "List Comprehensions",
            "difficulty": "medium"
        },
        {
            "question": "What is the output of 'hello'.upper()?",
            "options": ["A. Hello", "B. HELLO", "C. hello", "D. Error"],
            "answer": "B",
            "explanation": "The upper() string method returns a new uppercase string.",
            "topic": "Strings",
            "difficulty": "medium"
        },
        {
            "question": "Which keyword is used to handle exceptions in Python?",
            "options": ["A. catch", "B. except", "C. handle", "D. error"],
            "answer": "B",
            "explanation": "The except block handles exceptions raised in the corresponding try block.",
            "topic": "Exception Handling",
            "difficulty": "medium"
        },
        {
            "question": "What is the purpose of the __str__() method?",
            "options": [
                "A. Convert an object to a readable string representation",
                "B. Delete an object",
                "C. Compare two objects",
                "D. Create a new class"
            ],
            "answer": "A",
            "explanation": "__str__() provides the informal string representation of an object.",
            "topic": "Object-Oriented Programming",
            "difficulty": "medium"
        },
        {
            "question": "Which mode opens a file for appending data?",
            "options": ["A. r", "B. w", "C. a", "D. x"],
            "answer": "C",
            "explanation": "The a mode opens a file for appending and preserves existing content.",
            "topic": "File Handling",
            "difficulty": "medium"
        },
        {
            "question": "What does the zip() function do?",
            "options": [
                "A. Sorts multiple lists",
                "B. Combines corresponding elements from iterables into tuples",
                "C. Removes duplicate elements",
                "D. Compresses Python source code"
            ],
            "answer": "B",
            "explanation": "zip() pairs corresponding elements from multiple iterables.",
            "topic": "Built-in Functions",
            "difficulty": "medium"
        },
        {
            "question": "Which keyword allows a function to modify a variable defined in the enclosing function scope?",
            "options": ["A. global", "B. static", "C. nonlocal", "D. local"],
            "answer": "C",
            "explanation": "The nonlocal keyword refers to a variable in the nearest enclosing function scope.",
            "topic": "Variable Scope",
            "difficulty": "medium"
        },
        {
            "question": "What is the output of bool([])?",
            "options": ["A. True", "B. False", "C. None", "D. Error"],
            "answer": "B",
            "explanation": "An empty list is falsy in Python.",
            "topic": "Boolean Logic",
            "difficulty": "medium"
        },
        {
            "question": "Which module provides regular expression operations in Python?",
            "options": ["A. regex", "B. re", "C. pattern", "D. string"],
            "answer": "B",
            "explanation": "The re module provides regular expression matching and substitution functions.",
            "topic": "Regular Expressions",
            "difficulty": "medium"
        },
        {
            "question": "Which method returns the keys of a dictionary?",
            "options": ["A. values()", "B. items()", "C. keys()", "D. get()"],
            "answer": "C",
            "explanation": "The keys() method returns a view of the dictionary's keys.",
            "topic": "Dictionaries",
            "difficulty": "medium"
        },
        {
            "question": "What is the main purpose of the super() function in Python?",
            "options": [
                "A. Create a new object",
                "B. Access methods from a parent class through the method resolution order",
                "C. Stop inheritance",
                "D. Convert a class into a module"
            ],
            "answer": "B",
            "explanation": "super() provides a proxy for accessing methods in the next class in the method resolution order.",
            "topic": "Inheritance",
            "difficulty": "medium"
        },
        {
            "question": "Which statement about Python tuples is correct?",
            "options": [
                "A. Tuples are mutable",
                "B. Tuples cannot contain duplicate values",
                "C. Tuples are immutable sequences",
                "D. Tuples support only integer elements"
            ],
            "answer": "C",
            "explanation": "Tuples are immutable sequences, although they can contain references to mutable objects.",
            "topic": "Tuples",
            "difficulty": "medium"
        },
        {
            "question": "Which method removes and returns an arbitrary element from a set?",
            "options": ["A. remove()", "B. discard()", "C. pop()", "D. delete()"],
            "answer": "C",
            "explanation": "set.pop() removes and returns an arbitrary element, raising KeyError if the set is empty.",
            "topic": "Sets",
            "difficulty": "medium"
        },
        {
            "question": "What does the if __name__ == '__main__': condition check?",
            "options": [
                "A. Whether a module is installed",
                "B. Whether a module is being run as the main program",
                "C. Whether a function is private",
                "D. Whether a class has a constructor"
            ],
            "answer": "B",
            "explanation": "The condition is true when the module is executed as the main program rather than imported.",
            "topic": "Modules",
            "difficulty": "medium"
        },

        # HARD (36–50)
        {
            "question": "What is the output of list(map(lambda x: x * 2, [1, 2, 3]))?",
            "options": [
                "A. [1, 2, 3]",
                "B. [2, 4, 6]",
                "C. [1, 4, 9]",
                "D. [3, 6, 9]"
            ],
            "answer": "B",
            "explanation": "map() applies the lambda function to each element, doubling each value.",
            "topic": "Lambda and Functional Programming",
            "difficulty": "hard"
        },
        {
            "question": "What is the main difference between deepcopy() and a shallow copy?",
            "options": [
                "A. Both always share all nested objects",
                "B. deepcopy() recursively copies nested objects",
                "C. Shallow copy always duplicates every nested object",
                "D. deepcopy() works only with strings"
            ],
            "answer": "B",
            "explanation": "deepcopy() recursively copies nested objects, while a shallow copy retains references to nested objects.",
            "topic": "Copying Objects",
            "difficulty": "hard"
        },
        {
            "question": "What does a generator function return when called?",
            "options": [
                "A. A list containing all values",
                "B. A generator iterator",
                "C. A dictionary",
                "D. A compiled function"
            ],
            "answer": "B",
            "explanation": "Calling a function containing yield creates a generator iterator; its body executes as values are requested.",
            "topic": "Generators",
            "difficulty": "hard"
        },
        {
            "question": "What is the purpose of the functools.wraps decorator?",
            "options": [
                "A. Execute a function repeatedly",
                "B. Preserve metadata of the wrapped function",
                "C. Convert a function into a generator",
                "D. Prevent exceptions"
            ],
            "answer": "B",
            "explanation": "functools.wraps copies important metadata such as the wrapped function's name and docstring.",
            "topic": "Decorators",
            "difficulty": "hard"
        },
        {
            "question": "What is the output of [x for x in range(5) if x % 2 == 0]?",
            "options": [
                "A. [1, 3]",
                "B. [0, 2, 4]",
                "C. [0, 1, 2, 3, 4]",
                "D. [2, 4]"
            ],
            "answer": "B",
            "explanation": "The condition selects numbers divisible by 2, including zero.",
            "topic": "List Comprehensions",
            "difficulty": "hard"
        },
        {
            "question": "What is the primary purpose of Python's Global Interpreter Lock in standard CPython builds that use the GIL?",
            "options": [
                "A. Allow multiple threads to execute Python bytecode simultaneously",
                "B. Ensure only one thread executes Python bytecode at a time within an interpreter",
                "C. Prevent multiprocessing",
                "D. Automatically distribute work across CPU cores"
            ],
            "answer": "B",
            "explanation": "In GIL-enabled CPython builds, the GIL protects interpreter state by allowing only one thread at a time to execute Python bytecode within an interpreter.",
            "topic": "Concurrency",
            "difficulty": "hard"
        },
        {
            "question": "What does the @property decorator allow a method to be accessed as?",
            "options": [
                "A. A class variable only",
                "B. An attribute",
                "C. A module",
                "D. A generator"
            ],
            "answer": "B",
            "explanation": "The property decorator exposes a method through attribute-style access.",
            "topic": "Properties",
            "difficulty": "hard"
        },
        {
            "question": "What is the method resolution order used for in Python?",
            "options": [
                "A. Determine the order in which base classes are searched for methods",
                "B. Sort object attributes alphabetically",
                "C. Determine variable memory addresses",
                "D. Execute constructors in random order"
            ],
            "answer": "A",
            "explanation": "MRO defines the order in which Python searches classes for attributes and methods, particularly with multiple inheritance.",
            "topic": "Multiple Inheritance",
            "difficulty": "hard"
        },
        {
            "question": "What happens when a context manager's __enter__() method is called?",
            "options": [
                "A. The context manager enters the managed context and returns a value",
                "B. The program terminates",
                "C. All open files are deleted",
                "D. The context manager is converted into a generator"
            ],
            "answer": "A",
            "explanation": "__enter__() performs setup and returns the value optionally assigned by the as clause.",
            "topic": "Context Managers",
            "difficulty": "hard"
        },
        {
            "question": "Which built-in function retrieves the next item from an iterator?",
            "options": ["A. iter()", "B. next()", "C. yield()", "D. fetch()"],
            "answer": "B",
            "explanation": "next() retrieves the next value from an iterator and raises StopIteration when exhausted unless a default is supplied.",
            "topic": "Iterators",
            "difficulty": "hard"
        },
        {
            "question": "What does asyncio.gather() primarily do?",
            "options": [
                "A. Run several awaitable objects concurrently and collect their results",
                "B. Convert synchronous code into machine code",
                "C. Create operating system processes",
                "D. Sort asynchronous functions"
            ],
            "answer": "A",
            "explanation": "asyncio.gather() schedules and awaits multiple awaitable objects, collecting their results.",
            "topic": "Asynchronous Programming",
            "difficulty": "hard"
        },
        {
            "question": "What is the output of isinstance(True, int) in Python?",
            "options": ["A. True", "B. False", "C. None", "D. TypeError"],
            "answer": "A",
            "explanation": "bool is a subclass of int in Python, so True is an instance of int.",
            "topic": "Type System",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about Python's __slots__ is correct?",
            "options": [
                "A. It can restrict instances to a declared set of attributes",
                "B. It automatically creates database tables",
                "C. It makes all attributes global",
                "D. It prevents class inheritance in every case"
            ],
            "answer": "A",
            "explanation": "__slots__ can restrict instance attributes and may reduce per-instance memory usage by avoiding an instance dictionary in applicable classes.",
            "topic": "Memory Management",
            "difficulty": "hard"
        },
        {
            "question": "What is the purpose of the finally block in Python exception handling?",
            "options": [
                "A. It runs only when an exception occurs",
                "B. It normally executes during cleanup whether an exception occurs or not",
                "C. It suppresses every exception",
                "D. It replaces the except block"
            ],
            "answer": "B",
            "explanation": "The finally block is intended for cleanup and normally executes whether an exception occurs or not.",
            "topic": "Exception Handling",
            "difficulty": "hard"
        },
        {
            "question": "What does the functools.lru_cache decorator do?",
            "options": [
                "A. Sorts function arguments",
                "B. Caches results of function calls based on their arguments",
                "C. Runs a function in a separate process",
                "D. Converts a function into a class"
            ],
            "answer": "B",
            "explanation": "lru_cache memoizes function results and uses a least-recently-used eviction policy when its cache is bounded.",
            "topic": "Memoization",
            "difficulty": "hard"
        },

    ],

    "java": [
        # EASY
        {
            "question": "Which keyword is used to inherit a class in Java?",
            "options": ["A. implements", "B. extends", "C. inherits", "D. super"],
            "answer": "B",
            "explanation": "The extends keyword enables class inheritance.",
            "topic": "Inheritance",
            "difficulty": "easy",
        },
        {
            "question": "Which method is the entry point of a Java application?",
            "options": ["A. start()", "B. run()", "C. main()", "D. init()"],
            "answer": "C",
            "explanation": "Execution normally starts from the main method.",
            "topic": "Java Fundamentals",
            "difficulty": "easy",
        },
        {
            "question": "Which keyword creates an object in Java?",
            "options": ["A. class", "B. this", "C. new", "D. object"],
            "answer": "C",
            "explanation": "The new keyword creates an object.",
            "topic": "Objects and Classes",
            "difficulty": "easy",
        },

        # MEDIUM
        {
            "question": "Which collection does not allow duplicate elements?",
            "options": ["A. List", "B. Set", "C. ArrayList", "D. LinkedList"],
            "answer": "B",
            "explanation": "A Set stores unique elements.",
            "topic": "Collections",
            "difficulty": "medium",
        },
        {
            "question": "Which keyword prevents a method from being overridden?",
            "options": ["A. static", "B. final", "C. abstract", "D. volatile"],
            "answer": "B",
            "explanation": "A final method cannot be overridden by a subclass.",
            "topic": "Inheritance",
            "difficulty": "medium",
        },
        {
            "question": "Which block is commonly used to handle an exception?",
            "options": ["A. try-catch", "B. if-else", "C. for-while", "D. switch-case"],
            "answer": "A",
            "explanation": "A try-catch block handles exceptions.",
            "topic": "Exception Handling",
            "difficulty": "medium",
        },
        {
            "question": "Which interface is the parent interface of List and Set?",
            "options": ["A. Map", "B. Collection", "C. Iterator", "D. Comparator"],
            "answer": "B",
            "explanation": "List and Set extend the Collection interface.",
            "topic": "Collections",
            "difficulty": "medium",
        },

        # HARD
        {
            "question": "Which statement about Java method overriding is correct?",
            "options": [
                "A. The overriding method must have a different name",
                "B. A subclass provides a new implementation of an inherited method",
                "C. Private methods are always overridden",
                "D. Static methods are dynamically overridden",
            ],
            "answer": "B",
            "explanation": "Overriding provides a subclass implementation of an inherited instance method.",
            "topic": "Polymorphism",
            "difficulty": "hard",
        },
        {
            "question": "What happens when two threads access a synchronized instance method on the same object?",
            "options": [
                "A. Both execute it simultaneously",
                "B. Only one thread can hold that object's monitor at a time",
                "C. The method becomes static",
                "D. The JVM terminates both threads",
            ],
            "answer": "B",
            "explanation": "An instance synchronized method locks the object's monitor.",
            "topic": "Multithreading",
            "difficulty": "hard",
        },
        
{
    "question": "What contract must a Java class follow when overriding equals() and hashCode()?",
    "options": [
        "A. Equal objects must have equal hash codes",
        "B. Different objects must always have different hash codes",
        "C. hashCode() must always return zero",
        "D. equals() must compare only memory addresses"
    ],
    "answer": "A",
    "explanation": "If two objects are equal according to equals(), they must return the same hash code. Unequal objects may still have the same hash code.",
    "topic": "Object Class",
    "difficulty": "hard"
},


        # Additional Java questions: 11–20
        {
            "question": "Which method compares the contents of two Java strings?",
            "options": [
                "A. compare()",
                "B. equals()",
                "C. same()",
                "D. match()"
            ],
            "answer": "B",
            "explanation": "The equals() method compares the contents of two strings.",
            "topic": "Strings",
            "difficulty": "easy"
        },
        {
            "question": "Which property gives the number of elements in a Java array?",
            "options": [
                "A. size()",
                "B. count()",
                "C. length",
                "D. capacity()"
            ],
            "answer": "C",
            "explanation": "Java arrays use the length property to return their number of elements.",
            "topic": "Arrays",
            "difficulty": "easy"
        },
        {
            "question": "Which access modifier makes a member accessible only within its own class?",
            "options": [
                "A. public",
                "B. protected",
                "C. private",
                "D. default"
            ],
            "answer": "C",
            "explanation": "The private modifier restricts access to the declaring class.",
            "topic": "Access Modifiers",
            "difficulty": "easy"
        },
        {
            "question": "Which feature allows multiple methods to have the same name with different parameter lists?",
            "options": [
                "A. Method overriding",
                "B. Method overloading",
                "C. Encapsulation",
                "D. Inheritance"
            ],
            "answer": "B",
            "explanation": "Method overloading allows methods to share a name but have different parameter lists.",
            "topic": "Polymorphism",
            "difficulty": "medium"
        },
        {
            "question": "Which interface provides the standard contract for objects that can be compared for ordering?",
            "options": [
                "A. Serializable",
                "B. Runnable",
                "C. Comparable",
                "D. Cloneable"
            ],
            "answer": "C",
            "explanation": "Comparable defines compareTo() to establish a natural ordering.",
            "topic": "Interfaces",
            "difficulty": "medium"
        },
        {
            "question": "Which collection is generally suitable for indexed access and allows duplicate elements?",
            "options": [
                "A. HashSet",
                "B. ArrayList",
                "C. TreeSet",
                "D. HashMap"
            ],
            "answer": "B",
            "explanation": "ArrayList implements List, supports indexed access, and allows duplicates.",
            "topic": "Collections",
            "difficulty": "medium"
        },
        {
            "question": "Which keyword is used to explicitly throw an exception in Java?",
            "options": [
                "A. throws",
                "B. catch",
                "C. throw",
                "D. finally"
            ],
            "answer": "C",
            "explanation": "The throw keyword explicitly throws an exception object.",
            "topic": "Exception Handling",
            "difficulty": "medium"
        },
        {
            "question": "What is a functional interface in Java?",
            "options": [
                "A. An interface with no methods",
                "B. An interface with exactly one abstract method",
                "C. An interface that cannot have default methods",
                "D. An interface that must contain only static methods"
            ],
            "answer": "B",
            "explanation": "A functional interface has exactly one abstract method and can be implemented using a lambda expression.",
            "topic": "Lambda Expressions",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about Java garbage collection is correct?",
            "options": [
                "A. It guarantees immediate deletion of unused objects",
                "B. It automatically reclaims memory from eligible unreachable objects",
                "C. It deletes all static variables",
                "D. It must be manually executed after every object creation"
            ],
            "answer": "B",
            "explanation": "The JVM manages memory reclamation for eligible unreachable objects, but collection timing is not guaranteed.",
            "topic": "Garbage Collection",
            "difficulty": "hard"
        },
        {
            "question": "What does the intermediate map() operation do in a Java Stream pipeline?",
            "options": [
                "A. Sorts all elements automatically",
                "B. Transforms each element into another value",
                "C. Terminates the stream immediately",
                "D. Removes duplicate elements"
            ],
            "answer": "B",
            "explanation": "Stream map() applies a transformation function to each element and returns another stream.",
            "topic": "Stream API",
            "difficulty": "hard"
        },

        # JAVA QUESTIONS 21–50

        # EASY (21–29)
        {
            "question": "Which of the following is not a primitive data type in Java?",
            "options": ["A. int", "B. boolean", "C. String", "D. char"],
            "answer": "C",
            "explanation": "String is a class in Java, not a primitive data type.",
            "topic": "Data Types",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword is used to create a subclass?",
            "options": ["A. extends", "B. implements", "C. import", "D. package"],
            "answer": "A",
            "explanation": "The extends keyword establishes class inheritance.",
            "topic": "Inheritance",
            "difficulty": "easy"
        },
        {
            "question": "Which method returns the number of characters in a Java String?",
            "options": ["A. size()", "B. length()", "C. count()", "D. capacity()"],
            "answer": "B",
            "explanation": "String.length() returns the number of characters in a string.",
            "topic": "Strings",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword is used to define a class in Java?",
            "options": ["A. object", "B. define", "C. class", "D. struct"],
            "answer": "C",
            "explanation": "The class keyword declares a class in Java.",
            "topic": "Java Fundamentals",
            "difficulty": "easy"
        },
        {
            "question": "Which operator checks equality between two primitive values?",
            "options": ["A. =", "B. !=", "C. ==", "D. equals"],
            "answer": "C",
            "explanation": "The == operator compares primitive values for equality.",
            "topic": "Operators",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword is used to inherit an interface?",
            "options": ["A. extends", "B. implements", "C. inherits", "D. interface"],
            "answer": "A",
            "explanation": "An interface can extend another interface using extends.",
            "topic": "Interfaces",
            "difficulty": "easy"
        },
        {
            "question": "Which package contains the Scanner class?",
            "options": ["A. java.io", "B. java.util", "C. java.lang", "D. java.net"],
            "answer": "B",
            "explanation": "Scanner is available in the java.util package.",
            "topic": "Java Packages",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword prevents a variable from being reassigned?",
            "options": ["A. static", "B. volatile", "C. final", "D. transient"],
            "answer": "C",
            "explanation": "A final variable can be assigned only once.",
            "topic": "Final Keyword",
            "difficulty": "easy"
        },
        {
            "question": "Which statement immediately exits a loop?",
            "options": ["A. continue", "B. break", "C. return only", "D. skip"],
            "answer": "B",
            "explanation": "The break statement terminates the nearest enclosing loop.",
            "topic": "Control Flow",
            "difficulty": "easy"
        },

        # MEDIUM (30–41)
        {
            "question": "What is the output of System.out.println(10 / 3) in Java?",
            "options": ["A. 3.33", "B. 3", "C. 4", "D. 3.0"],
            "answer": "B",
            "explanation": "Integer division discards the fractional part and produces 3.",
            "topic": "Operators",
            "difficulty": "medium"
        },
        {
            "question": "Which concept hides internal object details and exposes controlled access through methods?",
            "options": ["A. Inheritance", "B. Encapsulation", "C. Polymorphism", "D. Compilation"],
            "answer": "B",
            "explanation": "Encapsulation bundles data and methods while controlling access to internal state.",
            "topic": "Encapsulation",
            "difficulty": "medium"
        },
        {
            "question": "Which method converts a string into an integer?",
            "options": ["A. Integer.parseInt()", "B. Integer.toString()", "C. String.valueOfInt()", "D. Integer.convert()"],
            "answer": "A",
            "explanation": "Integer.parseInt() parses a numeric string into a primitive int.",
            "topic": "Wrapper Classes",
            "difficulty": "medium"
        },
        {
            "question": "Which exception is unchecked in Java?",
            "options": ["A. IOException", "B. SQLException", "C. NullPointerException", "D. ClassNotFoundException"],
            "answer": "C",
            "explanation": "NullPointerException is a RuntimeException and therefore unchecked.",
            "topic": "Exception Handling",
            "difficulty": "medium"
        },
        {
            "question": "Which collection stores key-value pairs?",
            "options": ["A. ArrayList", "B. HashSet", "C. HashMap", "D. LinkedList"],
            "answer": "C",
            "explanation": "HashMap stores entries as key-value pairs.",
            "topic": "Collections",
            "difficulty": "medium"
        },
        {
            "question": "What is method overriding?",
            "options": [
                "A. Defining multiple methods with different parameters",
                "B. Redefining an inherited instance method in a subclass",
                "C. Creating multiple constructors",
                "D. Hiding all superclass fields"
            ],
            "answer": "B",
            "explanation": "Overriding lets a subclass provide its own implementation of an inherited method.",
            "topic": "Polymorphism",
            "difficulty": "medium"
        },
        {
            "question": "Which block executes after try-catch whether an exception occurs or not, under normal control flow?",
            "options": ["A. throw", "B. throws", "C. finally", "D. final"],
            "answer": "C",
            "explanation": "The finally block normally executes whether an exception occurs or not, except in certain termination scenarios.",
            "topic": "Exception Handling",
            "difficulty": "medium"
        },
        {
            "question": "Which interface is commonly implemented to define a task that can run on a thread?",
            "options": ["A. Comparable", "B. Runnable", "C. Serializable", "D. Cloneable"],
            "answer": "B",
            "explanation": "Runnable defines the run() method for a task executed by a thread.",
            "topic": "Multithreading",
            "difficulty": "medium"
        },
        {
            "question": "What does the @Override annotation indicate?",
            "options": [
                "A. A method is private",
                "B. A method is intended to override an inherited method",
                "C. A method is static",
                "D. A method cannot throw exceptions"
            ],
            "answer": "B",
            "explanation": "The compiler checks that the annotated method correctly overrides an inherited method.",
            "topic": "Annotations",
            "difficulty": "medium"
        },
        {
            "question": "Which method is used to compare two objects for logical equality?",
            "options": ["A. ==", "B. equals()", "C. hashCode() only", "D. compare()"],
            "answer": "B",
            "explanation": "The equals() method can be overridden to define logical equality between objects.",
            "topic": "Object Class",
            "difficulty": "medium"
        },
        {
            "question": "Which keyword is used to call a superclass constructor?",
            "options": ["A. this", "B. parent", "C. super", "D. base"],
            "answer": "C",
            "explanation": "super() invokes a superclass constructor and must be the first statement in a constructor when used explicitly.",
            "topic": "Constructors",
            "difficulty": "medium"
        },
        {
            "question": "Which Stream operation is used to collect elements into a List?",
            "options": ["A. filter()", "B. map()", "C. collect()", "D. peek()"],
            "answer": "C",
            "explanation": "The collect() terminal operation gathers stream elements into a result container.",
            "topic": "Stream API",
            "difficulty": "medium"
        },

        # HARD (42–50)
        {
            "question": "What is the output of the following code? Integer a = 127; Integer b = 127; System.out.println(a == b);",
            "options": ["A. true", "B. false", "C. Compilation error", "D. Runtime exception"],
            "answer": "A",
            "explanation": "Java commonly caches Integer objects for values from -128 through 127, so these references point to the same cached object.",
            "topic": "Wrapper Classes",
            "difficulty": "hard"
        },
        {
            "question": "What is the main purpose of the volatile keyword in Java?",
            "options": [
                "A. Make a variable constant",
                "B. Ensure visibility of updates to a variable across threads",
                "C. Prevent all thread switching",
                "D. Make compound operations atomic"
            ],
            "answer": "B",
            "explanation": "Volatile provides visibility and ordering guarantees, but does not make compound operations such as count++ atomic.",
            "topic": "Multithreading",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about Java HashMap is correct?",
            "options": [
                "A. It guarantees insertion order",
                "B. It permits duplicate keys",
                "C. It uses hash codes to organize keys",
                "D. It sorts keys automatically"
            ],
            "answer": "C",
            "explanation": "HashMap uses hash codes and equality checks to locate keys; it does not guarantee iteration order.",
            "topic": "Collections",
            "difficulty": "hard"
        },
        {
            "question": "What happens when a subclass constructor does not explicitly call super()?",
            "options": [
                "A. The superclass constructor is never executed",
                "B. The compiler inserts an implicit no-argument super() call when applicable",
                "C. The subclass cannot be instantiated",
                "D. The JVM skips initialization"
            ],
            "answer": "B",
            "explanation": "Java inserts an implicit no-argument superclass constructor invocation when one is available and accessible.",
            "topic": "Constructors",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about Java generics and type erasure is correct?",
            "options": [
                "A. Generic type parameters are always preserved as distinct runtime types",
                "B. Most generic type information is erased during compilation",
                "C. Generics work only with primitive types",
                "D. Type erasure removes all methods from generic classes"
            ],
            "answer": "B",
            "explanation": "Java implements generics primarily through type erasure, translating generic types to appropriate bounds or Object.",
            "topic": "Generics",
            "difficulty": "hard"
        },
        {
            "question": "What does ExecutorService.shutdown() do?",
            "options": [
                "A. Immediately interrupts every running task",
                "B. Rejects new tasks while allowing previously submitted tasks to finish",
                "C. Deletes all queued tasks",
                "D. Restarts the executor"
            ],
            "answer": "B",
            "explanation": "shutdown() initiates an orderly shutdown and allows previously submitted tasks to complete.",
            "topic": "Concurrency",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about try-with-resources is correct?",
            "options": [
                "A. It closes eligible AutoCloseable resources automatically",
                "B. It works only with primitive variables",
                "C. It prevents all exceptions",
                "D. It requires a finally block to close resources"
            ],
            "answer": "A",
            "explanation": "Try-with-resources automatically closes resources implementing AutoCloseable when leaving the statement.",
            "topic": "Resource Management",
            "difficulty": "hard"
        },
        {
            "question": "What is the result of calling a method on a null object reference?",
            "options": [
                "A. IllegalArgumentException",
                "B. NullPointerException",
                "C. ArithmeticException",
                "D. ClassCastException"
            ],
            "answer": "B",
            "explanation": "Dereferencing a null reference to invoke an instance method causes NullPointerException.",
            "topic": "Exception Handling",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about Java records is correct?",
            "options": [
                "A. Records are designed as concise data-carrier classes",
                "B. Records can extend any ordinary class",
                "C. Records are always mutable",
                "D. Records cannot implement interfaces"
            ],
            "answer": "A",
            "explanation": "Records provide a concise way to model data carriers with generated component accessors and other members. They cannot extend arbitrary classes but can implement interfaces.",
            "topic": "Modern Java",
            "difficulty": "hard"
        },


    ],

    "sql": [
        # EASY
        {
            "question": "Which command retrieves records from a table?",
            "options": ["A. GET", "B. SELECT", "C. FETCH ALL", "D. OPEN"],
            "answer": "B",
            "explanation": "SELECT retrieves data from tables.",
            "topic": "SQL Fundamentals",
            "difficulty": "easy",
        },
        {
            "question": "Which function counts rows?",
            "options": ["A. SUM()", "B. AVG()", "C. COUNT()", "D. TOTAL()"],
            "answer": "C",
            "explanation": "COUNT() returns the number of rows or non-NULL values, depending on its argument.",
            "topic": "Aggregate Functions",
            "difficulty": "easy",
        },
        {
            "question": "Which clause sorts query results?",
            "options": ["A. GROUP BY", "B. ORDER BY", "C. HAVING", "D. WHERE"],
            "answer": "B",
            "explanation": "ORDER BY sorts the result set.",
            "topic": "Sorting",
            "difficulty": "easy",
        },

        # MEDIUM
        {
            "question": "Which SQL clause filters grouped records?",
            "options": ["A. WHERE", "B. ORDER BY", "C. HAVING", "D. DISTINCT"],
            "answer": "C",
            "explanation": "HAVING filters groups after GROUP BY.",
            "topic": "Grouping and Aggregation",
            "difficulty": "medium",
        },
        {
            "question": "Which JOIN returns only rows with matching values in both tables?",
            "options": [
                "A. LEFT JOIN",
                "B. RIGHT JOIN",
                "C. INNER JOIN",
                "D. CROSS JOIN",
            ],
            "answer": "C",
            "explanation": "INNER JOIN returns rows satisfying the join condition in both tables.",
            "topic": "Joins",
            "difficulty": "medium",
        },
        {
            "question": "Which SQL operator checks whether a value falls within a range?",
            "options": ["A. LIKE", "B. BETWEEN", "C. EXISTS", "D. IS NULL"],
            "answer": "B",
            "explanation": "BETWEEN tests whether a value is within an inclusive range.",
            "topic": "SQL Operators",
            "difficulty": "medium",
        },
        {
            "question": "Which constraint uniquely identifies each row in a table?",
            "options": [
                "A. CHECK",
                "B. DEFAULT",
                "C. PRIMARY KEY",
                "D. NOT NULL",
            ],
            "answer": "C",
            "explanation": "A primary key uniquely identifies each row and cannot contain NULL values.",
            "topic": "Constraints",
            "difficulty": "medium",
        },

        # HARD
        {
            "question": "Which SQL clause filters rows before GROUP BY is applied?",
            "options": [
                "A. HAVING",
                "B. ORDER BY",
                "C. WHERE",
                "D. DISTINCT",
            ],
            "answer": "C",
            "explanation": "WHERE filters individual rows before grouping.",
            "topic": "Grouping and Aggregation",
            "difficulty": "hard",
        },
        {
            "question": "Which window function assigns a unique sequential number to each row within a partition?",
            "options": [
                "A. RANK()",
                "B. DENSE_RANK()",
                "C. ROW_NUMBER()",
                "D. COUNT()",
            ],
            "answer": "C",
            "explanation": "ROW_NUMBER() assigns a distinct sequential number to each row within its window partition.",
            "topic": "Window Functions",
            "difficulty": "hard",
        },
        {
            "question": "What is the main purpose of a correlated subquery?",
            "options": [
                "A. It references columns from the outer query",
                "B. It always executes only once",
                "C. It permanently creates a table",
                "D. It replaces every JOIN",
            ],
            "answer": "A",
            "explanation": "A correlated subquery references values from the outer query.",
            "topic": "Subqueries",
            "difficulty": "hard",
        },

        # SQL QUESTIONS 11–50

        # EASY (11–19)
        {
            "question": "Which SQL command is used to insert a new row into a table?",
            "options": ["A. UPDATE", "B. INSERT INTO", "C. ALTER", "D. CREATE"],
            "answer": "B",
            "explanation": "INSERT INTO adds new records to a table.",
            "topic": "Data Manipulation",
            "difficulty": "easy"
        },
        {
            "question": "Which clause filters rows based on a specified condition?",
            "options": ["A. ORDER BY", "B. GROUP BY", "C. WHERE", "D. HAVING"],
            "answer": "C",
            "explanation": "WHERE filters individual rows according to a condition.",
            "topic": "Filtering",
            "difficulty": "easy"
        },
        {
            "question": "Which SQL command removes all rows from a table while retaining its table structure?",
            "options": ["A. DROP", "B. DELETE", "C. TRUNCATE", "D. REMOVE"],
            "answer": "C",
            "explanation": "TRUNCATE removes all rows while preserving the table definition. Transactional and identity behavior can vary by database.",
            "topic": "Data Definition",
            "difficulty": "easy"
        },
        {
            "question": "Which operator checks whether a value matches any value in a specified list?",
            "options": ["A. BETWEEN", "B. IN", "C. LIKE", "D. EXISTS"],
            "answer": "B",
            "explanation": "IN tests whether an expression matches a value in a specified list or subquery result.",
            "topic": "SQL Operators",
            "difficulty": "easy"
        },
        {
            "question": "Which function returns the largest value in a column?",
            "options": ["A. MIN()", "B. SUM()", "C. MAX()", "D. AVG()"],
            "answer": "C",
            "explanation": "MAX() returns the maximum value in a set of values.",
            "topic": "Aggregate Functions",
            "difficulty": "easy"
        },
        {
            "question": "Which constraint prevents NULL values in a column?",
            "options": ["A. UNIQUE", "B. CHECK", "C. NOT NULL", "D. DEFAULT"],
            "answer": "C",
            "explanation": "NOT NULL requires a column to contain a non-NULL value.",
            "topic": "Constraints",
            "difficulty": "easy"
        },
        {
            "question": "Which wildcard represents any sequence of characters in a SQL LIKE pattern?",
            "options": ["A. _", "B. %", "C. *", "D. ?"],
            "answer": "B",
            "explanation": "The percent wildcard matches zero or more characters in a LIKE pattern.",
            "topic": "Pattern Matching",
            "difficulty": "easy"
        },
        {
            "question": "Which command modifies existing records in a table?",
            "options": ["A. INSERT", "B. UPDATE", "C. CREATE", "D. SELECT"],
            "answer": "B",
            "explanation": "UPDATE changes values in existing rows.",
            "topic": "Data Manipulation",
            "difficulty": "easy"
        },
        {
            "question": "Which keyword removes duplicate rows from a SELECT result?",
            "options": ["A. UNIQUE", "B. DISTINCT", "C. DIFFERENT", "D. FILTER"],
            "answer": "B",
            "explanation": "DISTINCT eliminates duplicate result rows.",
            "topic": "SELECT Queries",
            "difficulty": "easy"
        },

        # MEDIUM (20–35)
        {
            "question": "Which JOIN returns every row from the left table and matching rows from the right table?",
            "options": ["A. INNER JOIN", "B. LEFT JOIN", "C. CROSS JOIN", "D. SELF JOIN"],
            "answer": "B",
            "explanation": "LEFT JOIN preserves all rows from the left table and fills unmatched right-side columns with NULL.",
            "topic": "Joins",
            "difficulty": "medium"
        },
        {
            "question": "What is the purpose of GROUP BY?",
            "options": [
                "A. Sort rows alphabetically",
                "B. Group rows with matching values for aggregation",
                "C. Remove all NULL values",
                "D. Join two tables"
            ],
            "answer": "B",
            "explanation": "GROUP BY forms groups of rows so aggregate functions can calculate values per group.",
            "topic": "Grouping and Aggregation",
            "difficulty": "medium"
        },
        {
            "question": "Which function replaces a NULL expression with a specified alternative in standard SQL?",
            "options": ["A. NULLIF()", "B. COALESCE()", "C. COUNT()", "D. CONCAT()"],
            "answer": "B",
            "explanation": "COALESCE() returns the first non-NULL expression from its arguments.",
            "topic": "NULL Handling",
            "difficulty": "medium"
        },
        {
            "question": "What does COUNT(column_name) count?",
            "options": [
                "A. All rows including NULL values",
                "B. Only non-NULL values in that column",
                "C. Only duplicate values",
                "D. Only numeric values"
            ],
            "answer": "B",
            "explanation": "COUNT(column_name) counts non-NULL values, whereas COUNT(*) counts rows.",
            "topic": "Aggregate Functions",
            "difficulty": "medium"
        },
        {
            "question": "Which clause specifies the order of rows returned by a query?",
            "options": ["A. GROUP BY", "B. HAVING", "C. ORDER BY", "D. WHERE"],
            "answer": "C",
            "explanation": "ORDER BY sorts the result set using one or more expressions.",
            "topic": "Sorting",
            "difficulty": "medium"
        },
        {
            "question": "What is a foreign key used for?",
            "options": [
                "A. Encrypt a column",
                "B. Establish a relationship and enforce referential integrity",
                "C. Sort records",
                "D. Create duplicate primary keys"
            ],
            "answer": "B",
            "explanation": "A foreign key references a candidate or primary key in another or the same table and enforces referential integrity.",
            "topic": "Constraints",
            "difficulty": "medium"
        },
        {
            "question": "Which operator combines the results of two SELECT statements and removes duplicates?",
            "options": ["A. UNION", "B. UNION ALL", "C. JOIN", "D. INTERSECT ALL"],
            "answer": "A",
            "explanation": "UNION combines compatible result sets and removes duplicate rows.",
            "topic": "Set Operations",
            "difficulty": "medium"
        },
        {
            "question": "Which SQL expression checks whether a column contains NULL?",
            "options": ["A. column = NULL", "B. column == NULL", "C. column IS NULL", "D. column EQUALS NULL"],
            "answer": "C",
            "explanation": "IS NULL tests for NULL values; ordinary equality comparisons with NULL evaluate to UNKNOWN.",
            "topic": "NULL Handling",
            "difficulty": "medium"
        },
        {
            "question": "Which subquery returns a single value when used as a scalar subquery?",
            "options": [
                "A. A subquery returning exactly one column and at most one row",
                "B. A subquery returning any number of columns",
                "C. A subquery returning only duplicate rows",
                "D. A subquery without SELECT"
            ],
            "answer": "A",
            "explanation": "A scalar subquery returns one column and no more than one row; zero rows produce NULL in scalar contexts.",
            "topic": "Subqueries",
            "difficulty": "medium"
        },
        {
            "question": "Which statement about INNER JOIN is correct?",
            "options": [
                "A. It returns every row from the left table",
                "B. It returns rows satisfying the join condition",
                "C. It always returns a Cartesian product",
                "D. It removes all duplicate values from both tables"
            ],
            "answer": "B",
            "explanation": "INNER JOIN returns combinations of rows that satisfy the specified join condition.",
            "topic": "Joins",
            "difficulty": "medium"
        },
        {
            "question": "What is the purpose of a DEFAULT constraint?",
            "options": [
                "A. Automatically supply a value when an insert omits the column",
                "B. Prevent every update",
                "C. Force all values to be unique",
                "D. Create a foreign key"
            ],
            "answer": "A",
            "explanation": "A DEFAULT supplies a predefined value when an INSERT does not specify that column.",
            "topic": "Constraints",
            "difficulty": "medium"
        },
        {
            "question": "Which command permanently saves the changes made in a transaction?",
            "options": ["A. ROLLBACK", "B. SAVEPOINT", "C. COMMIT", "D. GRANT"],
            "answer": "C",
            "explanation": "COMMIT makes the transaction's changes permanent according to the database transaction model.",
            "topic": "Transactions",
            "difficulty": "medium"
        },
        {
            "question": "Which SQL clause is used to filter groups after aggregation?",
            "options": ["A. WHERE", "B. HAVING", "C. ORDER BY", "D. DISTINCT"],
            "answer": "B",
            "explanation": "HAVING filters groups produced by GROUP BY, commonly using aggregate conditions.",
            "topic": "Grouping and Aggregation",
            "difficulty": "medium"
        },
        {
            "question": "Which database object is primarily used to improve lookup performance?",
            "options": ["A. View", "B. Index", "C. Trigger", "D. Cursor"],
            "answer": "B",
            "explanation": "An index can speed up data retrieval, although it adds storage and write-maintenance costs.",
            "topic": "Indexes",
            "difficulty": "medium"
        },
        {
            "question": "What does a self join do?",
            "options": [
                "A. Joins a table with itself",
                "B. Joins only two databases",
                "C. Deletes duplicate rows",
                "D. Joins tables without a condition"
            ],
            "answer": "A",
            "explanation": "A self join uses aliases to treat the same table as two logical inputs.",
            "topic": "Joins",
            "difficulty": "medium"
        },
        {
            "question": "Which SQL expression returns the first non-NULL value among its arguments?",
            "options": ["A. NULLIF()", "B. COALESCE()", "C. AVG()", "D. COUNT()"],
            "answer": "B",
            "explanation": "COALESCE() evaluates its arguments and returns the first non-NULL value.",
            "topic": "NULL Handling",
            "difficulty": "medium"
        },

        # HARD (36–50)
        {
            "question": "Which window function assigns a unique sequential number to rows within a partition?",
            "options": ["A. RANK()", "B. DENSE_RANK()", "C. ROW_NUMBER()", "D. NTILE()"],
            "answer": "C",
            "explanation": "ROW_NUMBER() assigns a distinct sequential number to each row in a window partition according to its ordering.",
            "topic": "Window Functions",
            "difficulty": "hard"
        },
        {
            "question": "What is the difference between RANK() and DENSE_RANK()?",
            "options": [
                "A. RANK() never assigns ties",
                "B. DENSE_RANK() leaves gaps after tied ranks",
                "C. RANK() leaves gaps after ties, while DENSE_RANK() does not",
                "D. Both always produce identical results"
            ],
            "answer": "C",
            "explanation": "RANK() leaves gaps after tied positions; DENSE_RANK() assigns consecutive rank values.",
            "topic": "Window Functions",
            "difficulty": "hard"
        },
        {
            "question": "What is the purpose of a Common Table Expression (CTE)?",
            "options": [
                "A. Define a named temporary result set within a statement",
                "B. Permanently create a database",
                "C. Encrypt query results",
                "D. Replace all indexes"
            ],
            "answer": "A",
            "explanation": "A CTE defines a named result set that can be referenced within the statement containing the WITH clause.",
            "topic": "CTEs",
            "difficulty": "hard"
        },
        {
            "question": "What does the EXISTS operator test in SQL?",
            "options": [
                "A. Whether a subquery returns at least one row",
                "B. Whether a column contains only numbers",
                "C. Whether two tables have identical schemas",
                "D. Whether a table has an index"
            ],
            "answer": "A",
            "explanation": "EXISTS evaluates to true when its subquery returns at least one row.",
            "topic": "Subqueries",
            "difficulty": "hard"
        },
        {
            "question": "Which ACID property ensures that a transaction is completed entirely or not at all?",
            "options": ["A. Consistency", "B. Isolation", "C. Durability", "D. Atomicity"],
            "answer": "D",
            "explanation": "Atomicity ensures that all operations in a transaction succeed together or the transaction is rolled back.",
            "topic": "Transactions",
            "difficulty": "hard"
        },
        {
            "question": "What is a correlated subquery?",
            "options": [
                "A. A subquery that references columns from the outer query",
                "B. A query that always returns a constant",
                "C. A query that cannot use WHERE",
                "D. A query that creates an index"
            ],
            "answer": "A",
            "explanation": "A correlated subquery references values from the outer query and is logically evaluated in relation to outer rows.",
            "topic": "Subqueries",
            "difficulty": "hard"
        },
        {
            "question": "What is the main purpose of the SQL CASE expression?",
            "options": [
                "A. Create a new database",
                "B. Implement conditional logic in a SQL expression",
                "C. Lock a table permanently",
                "D. Remove all NULL values"
            ],
            "answer": "B",
            "explanation": "CASE evaluates conditions and returns a value from the matching branch.",
            "topic": "Conditional Expressions",
            "difficulty": "hard"
        },
        {
            "question": "Which isolation problem occurs when a transaction reads a value written by another transaction that has not committed?",
            "options": ["A. Phantom read", "B. Dirty read", "C. Lost update", "D. Non-repeatable read"],
            "answer": "B",
            "explanation": "A dirty read occurs when uncommitted changes from another transaction are read.",
            "topic": "Transaction Isolation",
            "difficulty": "hard"
        },
        {
            "question": "What is the purpose of a composite index?",
            "options": [
                "A. Index multiple columns together",
                "B. Encrypt multiple tables",
                "C. Merge multiple databases",
                "D. Remove duplicate columns"
            ],
            "answer": "A",
            "explanation": "A composite index is built on multiple columns and can support queries using its leading column combinations.",
            "topic": "Indexes",
            "difficulty": "hard"
        },
        {
            "question": "Which window frame clause can be used to calculate a running total from the first row to the current row?",
            "options": [
                "A. ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW",
                "B. ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING",
                "C. GROUP BY CURRENT ROW",
                "D. HAVING UNBOUNDED PRECEDING"
            ],
            "answer": "A",
            "explanation": "This frame includes all rows from the partition's beginning through the current row, according to the window ordering.",
            "topic": "Window Functions",
            "difficulty": "hard"
        },
        {
            "question": "What is a recursive CTE commonly used for?",
            "options": [
                "A. Query hierarchical or recursively related data",
                "B. Automatically create indexes",
                "C. Encrypt table columns",
                "D. Replace transaction logs"
            ],
            "answer": "A",
            "explanation": "Recursive CTEs can traverse hierarchies such as organizational charts and category trees.",
            "topic": "CTEs",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about database normalization is correct?",
            "options": [
                "A. It intentionally increases unnecessary duplication",
                "B. It organizes relations to reduce redundancy and update anomalies",
                "C. It removes all foreign keys",
                "D. It guarantees every query runs faster"
            ],
            "answer": "B",
            "explanation": "Normalization organizes relational data to reduce redundancy and prevent insertion, update, and deletion anomalies.",
            "topic": "Normalization",
            "difficulty": "hard"
        },
        {
            "question": "What is the purpose of EXPLAIN in SQL databases that support it?",
            "options": [
                "A. Display or describe the query execution plan",
                "B. Execute a query without reading tables",
                "C. Automatically normalize a database",
                "D. Delete unused indexes"
            ],
            "answer": "A",
            "explanation": "EXPLAIN provides information about how the database plans to execute a query; exact behavior varies by database.",
            "topic": "Query Optimization",
            "difficulty": "hard"
        },
        {
            "question": "Which statement about UNION ALL is correct?",
            "options": [
                "A. It always removes duplicate rows",
                "B. It combines compatible result sets without removing duplicates",
                "C. It joins columns based on a key",
                "D. It sorts every result automatically"
            ],
            "answer": "B",
            "explanation": "UNION ALL combines result sets and retains duplicate rows, often avoiding the duplicate-elimination work performed by UNION.",
            "topic": "Set Operations",
            "difficulty": "hard"
        },
        {
            "question": "What is a database deadlock?",
            "options": [
                "A. A situation where transactions wait indefinitely for resources held by each other",
                "B. A query that returns no rows",
                "C. A table without a primary key",
                "D. A database with no indexes"
            ],
            "answer": "A",
            "explanation": "A deadlock occurs when transactions form a cycle of resource dependencies, preventing progress until the database detects and resolves it.",
            "topic": "Transactions",
            "difficulty": "hard"
        },

    ],
}


def _generate_quiz_for_user(
    topic: str,
    number_of_questions: int = 3,
    difficulty: str = "mixed",
    user_id: int | None = None,
) -> str:
    """Generate a topic-tagged placement quiz.

    Args:
        topic: Subject name: Python, Java, or SQL.
        number_of_questions: Number of questions, from 1 to 10.
        difficulty: easy, medium, hard, or mixed.
    """

    key = topic.strip().lower()
    difficulty = difficulty.strip().lower()

    if key not in QUESTIONS:
        return "Supported subjects: Python, Java, SQL."

    if not 1 <= number_of_questions <= 10:
        return "Choose between 1 and 10 questions."

    if difficulty not in ["easy", "medium", "hard", "mixed"]:
        return "Difficulty must be easy, medium, hard, or mixed."

    available = QUESTIONS[key]
        # Track how often each question has previously appeared.
    
    # Track historical question usage.
    question_usage = {}
    question_last_seen = {}

    with get_connection() as connection:
        history = connection.execute(
            """
            SELECT questions_json
            FROM quiz_sessions
            WHERE topic = ? AND user_id IS ?
            ORDER BY created_at ASC
            """,
            (key,user_id),
        ).fetchall()

    for session_index, row in enumerate(history):
        previous_questions = json.loads(row[0])

        for question in previous_questions:
            question_text = question["question"]

            question_usage[question_text] = (
                question_usage.get(question_text, 0) + 1
            )

            question_last_seen[question_text] = session_index


    if difficulty != "mixed":
        available = [
            question for question in available
            if question["difficulty"] == difficulty
        ]

    if len(available) < number_of_questions:
        return (
            f"Only {len(available)} {difficulty} questions "
            f"are available for {key.title()}. "
            "Choose fewer questions or use mixed difficulty."
        )

    # Randomize ties, then prioritize least-used questions.
    random.shuffle(available)

    available.sort(
        key=lambda question: (
            question_usage.get(question["question"], 0),
            question_last_seen.get(question["question"], -1)
        )
    )

    selected = available[:number_of_questions]

    try:
        quiz_id = save_quiz_session(key, selected,user_id=user_id)
    except Exception as error:
        return f"Could not create quiz session: {error}"

    output = [
        f"PLACEMENT QUIZ: {key.upper()}",
        f"Quiz ID: {quiz_id}",
        f"Difficulty: {difficulty.upper()}",
        "",
    ]

    for index, question in enumerate(selected, 1):
        output.append(f"Q{index}. {question['question']}")
        output.append(f"Topic: {question['topic']}")
        output.append(f"Difficulty: {question['difficulty'].upper()}")
        output.extend(question["options"])
        output.append("")

    output.append(f"Submit answers using this Quiz ID: {quiz_id}")
    output.append("Answer format: 1-B, 2-C, 3-A")

    return "\n".join(output)

@tool
def quiz_generator(
    topic: str,
    number_of_questions: int = 3,
    difficulty: str = "mixed",
    user_id: int | None = None,
) -> str:
    """Generate a topic-tagged placement quiz."""

    return _generate_quiz_for_user(
        topic=topic,
        number_of_questions=number_of_questions,
        difficulty=difficulty,
        user_id=user_id,
    )


@tool
def adaptive_quiz_generator(
    topic: str,
    number_of_questions: int = 5,
    user_id: int | None = None,
) -> str:
    """Generate a topic- and difficulty-aware adaptive quiz."""

    key = topic.strip().lower()

    if key not in QUESTIONS:
        return "Supported subjects: Python, Java, SQL."

    if not 1 <= number_of_questions <= 10:
        return "Choose between 1 and 10 questions."

    available = QUESTIONS[key]

        # Track historical question usage.
    question_usage = {}
    question_last_seen = {}

    with get_connection() as connection:
        history = connection.execute(
            """
            SELECT questions_json
            FROM quiz_sessions
            WHERE topic = ? AND user_id IS ?
            ORDER BY created_at ASC
            """,
            (key,user_id),
        ).fetchall()

    for session_index, row in enumerate(history):
        previous_questions = json.loads(row[0])


        for question in previous_questions:
            question_text = question["question"]

            question_usage[question_text] = (
                question_usage.get(question_text, 0) + 1
            )

            question_last_seen[question_text] = session_index

    if len(available) < number_of_questions:
        return f"Only {len(available)} questions are available."

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                question_topic,
                COUNT(*) AS attempts,
                AVG(is_correct) * 100 AS accuracy
            FROM question_performance
            WHERE topic = ? AND user_id IS ?
            GROUP BY question_topic
            """,
            (key,user_id),
        ).fetchall()

    performance = {
        row[0]: {
            "attempts": row[1],
            "accuracy": row[2],
        }
        for row in rows
    }

    weak_topics = set()
    developing_topics = set()
    strong_topics = set()

    for question_topic, data in performance.items():
        if data["attempts"] < 3:
            continue

        if data["accuracy"] < 60:
            weak_topics.add(question_topic)
        elif data["accuracy"] < 80:
            developing_topics.add(question_topic)
        else:
            strong_topics.add(question_topic)

    priority_groups = {
        "weak": [],
        "developing": [],
        "insufficient": [],
        "strong": [],
    }

    for question in available:
        question_topic = question["topic"]

        if question_topic in weak_topics:
            priority_groups["weak"].append(question)

        elif question_topic in developing_topics:
            priority_groups["developing"].append(question)

        elif question_topic in strong_topics:
            priority_groups["strong"].append(question)

        else:
            priority_groups["insufficient"].append(question)


    
    selected = []
    selected_topics = {}

    difficulty_priority = {
        "weak": ["easy", "medium", "hard"],
        "developing": ["medium", "easy", "hard"],
        "insufficient": ["medium", "easy", "hard"],
        "strong": ["hard", "medium", "easy"],
    }

    for group in ("weak", "developing", "strong","insufficient"):
        candidates = priority_groups[group]
        difficulty_order = difficulty_priority[group]

        while len(selected) < number_of_questions:
            added_in_round = False

            for difficulty in difficulty_order:
                matching = [
                    question for question in candidates
                    if question["difficulty"] == difficulty
                    and question not in selected
                ]

                matching.sort(
                    key=lambda question: (
                        selected_topics.get(question["topic"], 0),
                        question_usage.get(question["question"], 0),
                        question_last_seen.get(question["question"], -1),
                    )
                )

                if matching:
                    chosen = matching[0]
                    selected.append(chosen)

                    selected_topics[chosen["topic"]] = (
                        selected_topics.get(chosen["topic"], 0) + 1
                    )

                    added_in_round = True

                if len(selected) == number_of_questions:
                    break

            if len(selected) == number_of_questions:
                break

            if not added_in_round:
                break

        if len(selected) == number_of_questions:
            break



    if len(selected) < number_of_questions:
        return "Not enough eligible questions to generate this quiz."

    try:
        quiz_id = save_quiz_session(key, selected,user_id=user_id)
    except Exception as error:
        return f"Could not create adaptive quiz: {error}"

    output = [
        f"ADAPTIVE PLACEMENT QUIZ: {key.upper()}",
        f"Quiz ID: {quiz_id}",
        f"Questions: {number_of_questions}",
        "",
        "ADAPTIVE SELECTION SUMMARY",
        f"Weak topics: {len(weak_topics)}",
        f"Developing topics: {len(developing_topics)}",
        f"Strong topics: {len(strong_topics)}",
        f"Insufficient-evidence topics: "
        f"{len(set(q['topic'] for q in priority_groups['insufficient']))}",
        "",
    ]

    for index, question in enumerate(selected, 1):
        output.append(f"Q{index}. {question['question']}")
        output.append(f"Topic: {question['topic']}")
        output.append(f"Difficulty: {question['difficulty'].upper()}")
        output.extend(question["options"])
        output.append("")

    output.append(f"Submit answers using this Quiz ID: {quiz_id}")
    output.append("Answer format: 1-B, 2-C, 3-A")

    return "\n".join(output)


def _evaluate_quiz_for_user(
    quiz_id: str,
    answers: str,
    user_id: int | None = None,
) -> str:
    """Evaluate answers and save individual question performance.

    Args:
        quiz_id: Unique Quiz ID returned by quiz_generator.
        answers: Comma-separated answers such as 1-B, 2-C, 3-A.
    """

    quiz_id = quiz_id.strip()

    if not quiz_id:
        return "Please provide a valid Quiz ID."

    session = get_quiz_session(quiz_id, user_id=user_id)

    if session is None:
        return "Quiz session not found. Generate a new quiz first."

    submitted = {}

    for item in answers.split(","):
        match = re.fullmatch(
            r"\s*(\d+)\s*-\s*([A-Da-d])\s*",
            item,
        )

        if not match:
            return "Use the format: 1-B, 2-C, 3-A."

        number = int(match.group(1))
        answer = match.group(2).upper()

        if number in submitted:
            return f"Duplicate answer for question {number}."

        if not 1 <= number <= len(session["questions"]):
            return f"Invalid question number: {number}."

        submitted[number] = answer

    questions = session["questions"]
    score = 0
    question_records = []

    output = [
        "QUIZ EVALUATION",
        f"Quiz ID: {quiz_id}",
        f"Subject: {session['topic'].upper()}",
        "",
    ]

    for number, question in enumerate(questions, 1):
        user_answer = submitted.get(number)
        correct_answer = question["answer"]
        is_correct = user_answer == correct_answer

        if is_correct:
            score += 1
            output.append(f"Q{number}: Correct")
        elif user_answer is None:
            output.append(f"Q{number}: Not answered")
        else:
            output.append(f"Q{number}: Incorrect")

        question_topic = question.get("topic", "Uncategorized")
        difficulty = question.get("difficulty", "unknown")

        question_records.append({
            "question_number": number,
            "question_topic": question_topic,
            "difficulty": difficulty,
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
        })

        output.append(f"Topic: {question_topic}")
        output.append(f"Difficulty: {difficulty.upper()}")
        output.append(f"Your answer: {user_answer or 'Not answered'}")
        output.append(f"Correct answer: {correct_answer}")
        output.append(f"Explanation: {question['explanation']}")
        output.append("")

    total_questions = len(questions)

    try:
        accuracy = save_quiz_result(
            quiz_id=quiz_id,
            topic=session["topic"],
            total_questions=total_questions,
            correct_answers=score,
            submitted_answers=submitted,
            question_records=question_records,
            user_id=user_id,
        )
    except Exception as error:
        return f"Could not save quiz performance: {error}"

    output.extend([
        f"Final score: {score}/{total_questions}",
        f"Accuracy: {accuracy}%",
        "Quiz summary saved to SQLite.",
        "Individual question performance saved to SQLite.",
    ])

    return "\n".join(output)

@tool
def evaluate_quiz(
    quiz_id: str,
    answers: str,
    user_id: int | None = None,
) -> str:
    """Evaluate a quiz generated by the study agent."""

    return _evaluate_quiz_for_user(
        quiz_id=quiz_id,
        answers=answers,
        user_id=user_id,
    )