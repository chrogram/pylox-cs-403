# PyLox Interpreter
Chris Phornroekngam - 12136967


## File Structure

All files should be placed in the same directory.

* `pylox.py`: The main entry point. This file contains the `Lox` class that ties all the components together. You run this file from your terminal.

### Core Interpreter Components
* `scanner.py`: The **Scanner (Lexer)**. Reads the raw source code string and converts it into a list of `Token` objects.
* `parser.py`: The **Parser**. Takes the list of tokens and builds an Abstract Syntax Tree (AST) based on the Lox grammar.
* `resolver.py`: The **Static Resolver**. Walks the AST *before* the interpreter to resolve which declaration each variable refers to, optimizing variable lookups.
* `interpreter.py`: The **Interpreter**. Walks the AST to execute the code. This is where the program's logic is evaluated.

### AST Data Classes
* `expr.py`: Contains the data classes for all **Expression** AST nodes (e.g., `Binary`, `Call`, `Variable`).
* `stmt.py`: Contains the data classes for all **Statement** AST nodes (e.g., `Block`, `If`, `Function`, `Class`).

### Token & Environment
* `token.py`: Defines the `Token` data class.
* `tokentype.py`: Defines the `TokenType` enum, which lists all possible token types.
* `environment.py`: Manages variable scopes and their values. This is key for handling global, local, and closure-captured variables.

### Lox Runtime Objects
* `lox_callable.py`: An abstract base class (interface) for anything that can be "called" (like functions and classes).
* `lox_function.py`: Represents a user-defined Lox function.
* `lox_class.py`: Represents a Lox class (not an instance).
* `lox_instance.py`: Represents an instance of a Lox class.

### Utilities
* `errors.py`: Defines custom exception classes for runtime errors (`LoxRuntimeError`) and `return` statements.

## How to Run

### Requirements
* Python 3.7+ (due to the use of data classes and type hints)

### 1. Running the REPL (Interactive Prompt)

To start the interactive prompt, run `pylox.py` with no arguments:

```bash
python pylox.py
```

You will see the `>` prompt. You can then type Lox code one line at a time.
```
PyLox REPL. Press Ctrl+C or Ctrl+D to exit.
> var a = 1;
> var b = 2;
> print a + b;
3
> fun sayHi(name) {
>   print "Hello, " + name + "!";
> }
> sayHi("User");
Hello, User!
nil
```

### 2. Running a Lox File
To execute a Lox script (e.g., `test.lox`), pass the file path as an argument:

```bash
# First, create a test file
echo 'print "Hello from file!";' > test.lox

# Run the file
python pylox.py test.lox
```
Output:
```bash
Hello from file!
```

## Testing

`test_lox/full_test.lox` is a program that tests all major features of the PyLox interpreter, corresponding to Chapters 7 through 13.
Chapters 4, 5, and 6 Scanning, Representing Code, Parsing are implicitly tested by the program simply running.

Additional test cases can be found under the `test_lox/` directory. And their outputs can be found in `test_results/ch<X>_results.txt`.

### Chapter 7: Expressions

| Input | Output | Pass |
| :--- | :--- | :--- |
| `print 1 + 2 * 3` | 7 | :white_check_mark: |
| `print (1+ 2) * 3` | 9 | :white_check_mark: |
| `print "Hello, " + "world!"` | Hello, world! | :white_check_mark: |
| `print true or false;` | true | :white_check_mark: |
| `print true and false;` | false | :white_check_mark: |
| `print !true;` | false | :white_check_mark: |
| `print 1 < 2;` | true | :white_check_mark: |
| `print 1 == 2;` | false | :white_check_mark: |
| `print 1 != 2;` | true | :white_check_mark: |
| `print 2 / 0;` | error, div by 0 | :white_check_mark: |
| `print "a" - 1;` | error, operands must be numbers | :white_check_mark: |

### Chapter 8: Statements and State

| Input | Output | Pass |
| :--- | :--- | :--- |
| `var a = 10; print a;` | 10 | :white_check_mark: |
| `a = 20; print a;` | 20 | :white_check_mark: |
| `var b = "hello"; print b;` | hello | :white_check_mark: |
| `{ var c = "local to block"; print c; print a; }` | `local to block`<br>20 | :white_check_mark: |
| `print c;` | error, Run time error, out of scope | :white_check_mark: |
| `print undefVar;` | error, undefined variable | :white_check_mark: |
| `var a = 1;`<br>`var a = 2`  | error, variable already exists | :white_check_mark: |

### Chapter 9: Control Flow



| Input | Output | Pass |
| :--- | :--- | :--- |
| `if  (a > 10) { print "a is greater than 10"; } else { ... }` | `a is greater than 10` | :white_check_mark: |
| `if (a < 10) { ... } else { print "a is not less than 10"; }` | `a is not less than 10` | :white_check_mark: |
| `var t = true; var f = false;`<br>`if (t and t) { print "true and true"; }`<br>`if (t or f) { print "true or false"; }` | `true and true`<br>`true or false` | :white_check_mark: |
| `var i = 0; while (i < 3) { print "while loop: " + i; i = i + 1; }` | `while loop: 0`<br>`while loop: 1`<br>`while loop: 2` | :white_check_mark: |
| `print "for loop:";`<br>`for (var j = 0; j < 3; j = j + 1) { print j; }` | `for loop:`<br>`0`<br>`1`<br>`2` | :white_check_mark: |

### Chapter 10: Functions

```
fun add(x, y) {
  return x + y;
}

fun sayHi(name) {
  print "Hi, " + name + "!";
}

fun count(n) {
  if (n > 1) count(n - 1);
  print n;
}
```

| Input | Output | Pass | Notes |
| :--- | :--- | :--- | :--- | 
| `print add(5, 4);` | 9 | :white_check_mark: |
| `sayHi("Lox User");` | `Hi, Lox User!` | :white_check_mark: |
| `print sayHi("Test");` | `Hi, Test!`<br>`nil` | :white_check_mark: | (implicit return)
| `var start = clock();`<br>`print "Clock time: " + start;` | `Clock time: 1762196954.649322` | :white_check_mark: |
| `print "Counting to 3:";`<br>`count(3);` | `Counting to 3:`<br>`1`<br>`2`<br>`3` | :white_check_mark: |
| `add(1, 2, 3)` | error, too many arguments | :white_check_mark: |

### Chapter 11: Resolving and Binding

```
fun makeCounter() {
  var i = 0;
  fun count() {
    i = i + 1;
    print i;
  }
  return count;
}
```

| Input | Output | Pass |
| :--- | :--- | :--- |
| `var counter = makeCounter();`<br>`counter();` | `1` | :white_check_mark: |
| `counter();` | `2` | :white_check_mark: |


### Chapter 12: Classes

```
class Bacon {
  // Constructor
  init(meat) {
    this.meat = meat;
    print "Initialized with " + meat;
  }

  // Method
  eat() {
    print "Eating " + this.meat + " bacon!";
  }
  
  // Setter
  setMeat(newMeat) {
    this.meat = newMeat;
  }
}

 // "Initialized with pork"
```

| Input | Output | Pass |
| :--- | :--- | :--- |
| `var myBacon = Bacon("pork");`<br>`myBacon.eat();` | `Eating pork bacon!` | :white_check_mark: |
| `print myBacon.meat;` | `pork` | :white_check_mark: |
| `myBacon.newField = "extra";`<br>`print myBacon.newField;` | `extra` | :white_check_mark: |
| `myBacon.setMeat("turkey");`<br>`myBacon.eat();` | `Eating turkey bacon!` | :white_check_mark: |
| `print this;` | resolver error: "Can't use 'this' outside of a class." | :white_check_mark: |
| `print notInstance.field;` | error: only instances have properties | :white_check_mark: |

### Chapter 13: Inheritance
```
class Animal {
  init(name) {
    this.name = name;
  }
  
  speak() {
    print this.name + " makes a sound.";
  }
}

class Dog < Animal {
  // Override method
  speak() {
    print this.name + " barks!";
  }
  
  // Use super
  speakLikeParent() {
    super.speak();
  }
  
  wagTail() {
    print this.name + " wags tail.";
  }
}

```

| Input | Output | Pass |
| :--- | :--- | :--- |
| `var dog = Dog("Spot");`<br>`dog.speak();` | `Spot barks!` | :white_check_mark: |
| `dog.wagTail();` | `Spot wags tail.` | :white_check_mark: |
| `dog.speakLikeParent();` | `Spot makes a sound.` | :white_check_mark: |

## Re-Running and Viewing Test Results

Some tests have run time errors that would break the rest program. To test them you will have to uncomment them to see their behavior. To run these and save their outputs run this command to run the program and log its output:

```bash
python test_lox/ch<X>.lox > test_results/ch<X>_results.txt
```



