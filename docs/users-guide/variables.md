---
title: "Variables and expressions"
description: "This section describes how to declare variables, retrieve and change their values, as well as expressions and the use of variables in expressions."
---

> This section describes how to declare variables, retrieve and change their values, as well as expressions and the use of variables in expressions.

## Variables {#vars}

As in any other programming language, the dbPager language makes it possible to define variables with a name and a corresponding value and later refer to the variable by name, obtaining its value, as well as changing the variable's value.

### Defining variables

To define a variable, the `<dbp:var>` tag is used, with a required parameter — the variable name — and two optional parameters: the variable's initial value and the variable type, which determines its scope:

```
<dbp:var name="имя[,имя...]" [value="значение"] [type="тип"]>
```

Any string of Latin letters and digits can serve as the variable name (the `name` parameter), but the variable name cannot start with a digit. The variable name is case-insensitive, i.e. "Variable" and "VaRiaBle" denote the same variable. If it is necessary to define several variables with one statement (and, if necessary, initialize them with the same value), you can specify several variable names, separated by a comma.

The variable's initial value (the `value` parameter) is an optional parameter; by default the variable is initialized with an empty string, but if necessary you can set any other initial value.

The variable type (the `type` parameter) is an optional parameter that determines the variable's scope. By default the variable is [local](./#var_types).

When the variable is successfully defined and initialized with the given value, the nested tags execute in sequence. If an error occurs while defining or initializing the variable, a [program exception](../exceptions/) is raised.

### Variable types {#var_types}

The variable type determines its scope, i.e. the place in the script where the given variable is defined, as well as the variable's lifetime. The variable type is set when it is defined, as the `type` parameter of the `<dbp:var>` tag. The variable type can take one of the following values:

| Type | Description |
|---|---|
| local | A local variable (the default); the variable's scope is limited to the child nodes of the `<dbp:var>` tag. |
| user | A user variable; the variable is defined in all the child nodes as well as all the following nodes of the `<dbp:var>` tag. Moreover, the variable's value is also available when the script is called again, and in other dbPager scripts called by the same user, which provides a user working session until the user terminates their session*. |
| global | A global variable; the variable's scope is identical to global variables. Unlike global variables, they are defined permanently, even if the user has terminated their working session**. |

\* User variables are not transferred to the user's computer but are stored on the server for a limited period of time, so it is quite safe to store confidential information in them, such as the user's password and even the successful-authorization flag.

\*\* Global variables are stored on the user's computer using the cookies mechanism, so their lifetime is not limited. From a security standpoint it is inadvisable to store confidential information in such variables.

!!! note "Note"
    The operation of global variables and user variables is based on the user's software supporting `cookies`. If cookies are not supported (for example, the user's web browser has this feature disabled), global variables cannot be initialized when the script is called again.

### Redefining variables {#var_redecl}

When a variable whose name is already defined at the current nesting level is defined again using the `<dbp:var>` tag, the variable is redefined. In this case, the redefined variable becomes available in all the tags nested in `<dbp:var>`, and when exiting the `<dbp:var>` tag the previously defined variable becomes available again:

```
<!-- объявляем переменную "a" -->
<dbp:var name="a" value="test">
   <!-- значение переменной "а" равно "test" -->
   <p>a={$a}</p>
   <!-- переопределяем переменную "a" -->
   <dbp:var name="a" value="new">
      <!-- значение переменной "а" равно "new" -->
      <p>a={$a}</p>
   </dbp:var>
   <!-- значение переменной "а" вновь равно "test" -->
   <p>a={$a}</p>
</dbp:var>
```

### Operations on variables

To assign a value to a previously defined variable, the `<dbp:set>` tag is used, with a required parameter — the variable name (`name`):

```
<dbp:set name="имя">значение</set>
```

When changing a variable's value, the given variable is first searched for at the current nesting level; if a variable with such a name is defined, its value is changed; if it is not defined, a variable with such a name is searched for at the previous nesting level, and so on, until the variable is found. If the variable to be changed is not defined at any level of the script hierarchy, a program exception is raised.

You can obtain a variable's value using the simple expression `{$имя переменной}`; in addition, you can use variable values in [more complex expressions](./#expressions).

When the dbp:set tag executes, all the tags nested in it execute; the content of the output stream of these tags is used as the value assigned to the variable. Thus, the result of executing a subroutine can be assigned to a given variable instead of being written to the program's output stream.

!!! example "Variables"
    This example demonstrates defining a variable, redefining it, and changing its value.
    Input:
    ```
    <dbp:var name="a,b" value="test">
       <p>a={$a}; b={$b}</p>
       <dbp:set name="b">changed</dbp:set>
       <p>a={$a}; b={$b}</p>
       <dbp:var name="a" value="redeclared">
          <p>a={$a}; b={$b}</p>
       </dbp:var>
       <p>a={$a}; b={$b}</p>
    </dbp:var>

    ```
    Output:
    ```
    <p>a=test; b=test</p>
    <p>a=test; b=changed</p>
    <p>a=redeclared; b=changed</p>
    <p>a=test; b=changed</p>

    ```

## Predefined variables {#consts}

Before the script executes, dbPager Server initializes a number of variables that are available anywhere in the script code. First of all, these are the [application script arguments](../overview/) obtained from the user's request; each argument is converted into a variable whose name matches the argument name and whose value corresponds to it.

For example, if a user called a dbPager script through a web server via a web browser using the following URL: `http://www.server.com/script.dbpx?action=search&what=search+string`, then before the script.dbpx script executes dbPager Server will automatically create the `action` and `what` variables, containing the values `search` and `search string` respectively.

In addition to the variables representing application arguments, variables automatically initialized by the server are available — these are the values of the client's HTTP request headers. The names of these variables consist of the `HTTP_` prefix and the name of the HTTP header, with the "hyphen" character replaced by an underscore character, for example: HTTP_CONTENT_TYPE, HTTP_CONTENT_LANGUAGE, and so on.

## Automatically created variables {#auto}

In addition to defining a variable with `<dbp:var>`, some other dbPager tags can automatically define and set a specific set of local variables. The documentation for such tags then lists the variables that can be created automatically.

!!! example "Automatically created variables"
    The `<dbp:sql>` tag automatically creates variables whose names equal the names of the selected database fields, initializing them with the field values in each iteration of the data selection.
    Suppose the database contains a `users` table with the fields `user_name` and `user_surname`, and the table contains 2 records: ('Ivan', 'Pupkin') and ('Sasha', 'Shulgin').
    Input:
    ```
    <table>
       <tr>
          <td>Name</td>
          <td>Surname</td>
       </tr>
       <dbp:sql query="select user_name, user_surname from users">
          <tr>
             <td>{$user_name}</td>
             <td>{$user_surname}</td>
          </tr>
       </dbp:sql>
    </table>

    ```
    Output:
    ```
    <table>
       <tr>
          <td>Name</td>
          <td>Surname</td>
       </tr>
       <tr>
          <td>Ivan</td>
          <td>Pupkin</td>
       </tr>
       <tr>
          <td>Sasha</td>
          <td>Shulgin</td>
       </tr>
    </table>

    ```

!!! caution "Caution"
    If an automatically created variable matches by name a variable defined at a previous level of the script hierarchy, then, naturally, its value will be redefined at this nesting level, which can lead to somewhat unexpected results, because in the tag that created the variables with the same name automatically, and in its sublevels, the values of these automatic variables will be used, rather than those declared above.

## Expressions {#expressions}

An expression is a sequence of [operations](./#expressions_operations) and [operands](./#expressions_operands) (the arguments of operations) that specifies a computation. The computation can produce a value as its result or raise side effects — a [program exception](../exceptions/).

A dbPager script can contain expressions, enclosed in curly braces in the script code:

```
Переменная a равна {$a}, а переменная b: {$b}.
Сумма переменных a и b равна: {$a+$b}.
```

If it is necessary to use curly braces in the text that are not part of an expression, they must be preceded by a forward slash (slash) character:

```
\{Текст, окруженный фигурными скобками\}
```

When dbPager script code executes, the expression's value is computed and this value is substituted in place of the expression code, regardless of where the expression is located: an expression can be used with equal success both in text and in the values of dbPager tag parameters.

!!! example "Variables and expressions"
    This example shows using the `<dbp:var>` tag to define a variable and initialize it, using expressions to initialize a variable, and using expressions in the script text.
    Input:
    ```
    <dbp:var name="a1" value="2">
       <dbp:var name="a2" value="{$a1 * 10}">
          <p>2+2*10={$a1 + $a2}</p>
       </dbp:var>
    </dbp:var>

    ```
    Output:
    ```
    <p>2+2*10=22</p>

    ```

Expressions in dbPager scripts can be nested. In that case, the expression of maximum depth is computed first, then its result is substituted into the expression of the previous nesting level and the computation of the expression value is repeated.

This property of expressions can be effectively used to compute the values of expressions that are not known at the time the script executes (set by the user), and when referring to variables and functions whose names must be computed before the expression is evaluated.

!!! example "Calculator"
    This example shows using nested expressions to compute formulas set by the user — an implementation of the simplest but fully functional calculator.
    On the first execution of the script, an HTML page is generated containing a form for the user to fill in. The `expr` variable is not yet defined, so an attempt to obtain its value for display in the input field and in the result line will produce an empty string.
    After the user enters the expression to be computed (in this example it is assumed that the user entered the expression `(2 + 3)*2`) and submits the request, the script executes again. On the second execution the `expr` variable will already be defined and initialized with the string `(2 + 3)*2`, because dbPager Server will create this variable automatically, since it will be passed by the user's web browser. The value of this variable (`(2 + 3)*2`) will end up in the input field, but in the result field this expression is nested inside another, so the content of the variable will be computed, i.e. the result of computing the expression set by the user.
    Input:
    ```
    <?xml version="1.0" encoding="UTF-8" ?>

    <!DOCTYPE dbp:module SYSTEM "http://dbpager.org.ru/shemas/dbp/3.0/module.dtd">

    <dbp:module xmlns:dbp="http://dbpager.org.ru/shemas/dbp/3.0"
     xmlns="http://www.w3.org/1999/xhtml">

       <html>
          <head><title>Калькулятор</title></head>
          <body>
             <form method="post">
                <p>Выражение:</p>
                <input type="text" name="expr" value="{$expr}"/>
                <input type="submit"/>
             </form>
             <p>Результат: {{$expr}}</p>
          </body>
       </html>

    </dbp:module>
    ```
    Output:
    ```
    <html>
       <head><title>Калькулятор</title></head>
       <body>
          <form method="post">
             <p>Выражение:</p>
             <input type="text" name="expr" value="(2 + 3)*2"/>
             <input type="submit"/>
          </form>
          <p>Результат: 10</p>
       </body>
    </html>

    ```

### Operations {#expressions_operations}

Arithmetic operations are used in computations with numbers. If an attempt is made to use arithmetic operations on strings (variables that are not numbers), a program exception is raised. Below is the list of all arithmetic operations supported by dbPager Server:

| Operation | Description |
|---|---|
| + | addition |
| - | subtraction, when the operation is performed on two operands, or sign change of a number, when the operation is performed on one operand (unary operation). |
| * | multiplication |
| / | division |
| ^ | exponentiation |

Logical operations are used to compare operands:

| Operation | Description |
|---|---|
| < | Less than. The result of the operation is one if the left operand is less than the right operand, and zero otherwise. |
| <= | Less than or equal. The result of the operation is one if the left operand is less than or equal to the right operand, and zero otherwise. |
| > | Greater than. The result of the operation is one if the left operand is greater than the right operand, and zero otherwise. |
| >= | Greater than or equal. The result of the operation is one if the left operand is greater than or equal to the right operand, and zero otherwise. |
| = | Equal. The result of the operation is one if the left operand equals the right operand, and zero otherwise. |
| != or <> | Not equal. The result of the operation is one if the left operand does not equal the right operand, and zero otherwise. |
| & | "AND". The result of the operation is one if both the left and right operands equal one, and zero otherwise. |
| \| | "OR". The result of the operation is one if either the left or the right operand equals one, and zero otherwise. |
| ! | "NOT" (unary operation). The result of the operation is one if the right operand equals zero, and zero otherwise. |

!!! note "Note"
    Due to the peculiarities of the XML format, the "<" and "&" characters have a special meaning, so their equivalents — "&lt;" and "&amp;" respectively — must be used in the script code. Otherwise the script file will not be able to be loaded, because it will not be a conforming XML document.

When using logical operations, the operands are first converted to numbers and the comparison is performed, and if one of the operands cannot be converted to a number, the comparison is performed on the strings.

The operator execution priorities are the arithmetic ones. First the exponentiation, multiplication, and division operations are performed, after which the addition and subtraction operations are performed. Finally, the logical operations are executed last. If it is necessary to change the operator execution priority, use parentheses.

### Operands {#expressions_operands}

The operands in an expression can be variables, numeric and string constants, built-in and external functions. The table below lists the operands supported by dbPager Server:

| Operand | Name | Description |
|---|---|---|
| `$имя` | Variable | The value of the operand is the value of the defined variable with the given name. If the variable is not defined, the operand value is an empty string. |
| `имя`(`[аргумент1[,аргумент2...]]`) | Built-in function |  |
| `@имя`(`[аргумент1[,аргумент2...]]`) | External function |  |
| `"текст"` | String constant | A string constant, zero or more characters enclosed in single or double quotes. |
| число | Numeric constant | A decimal number; a dot is used as the separator between the fractional and integer parts. |

### Functions

A number of functions are available for use in expressions. Functions take arguments, listed in parentheses after the function name, and return a value. The following functions are defined in the dbPager language:

| Function | Description |
|---|---|
| `byte`(`число`) | Returns the character with the specified character code. |
| `concat`(`строка1[,строка2...]`) | Combines several strings into one and returns its value. |
| `len`(`строка`) | Returns the length of the string in characters. |
| `pos`(`подстрока,строка`) | Searches for a substring in a string of characters. Returns the position number of the first occurrence of the substring if the substring was found, or 0 if the substring was not found. |
| `encode_base64`(`строка`) | Returns the string encoded with the base64 algorithm. |
| `decode_base64`(`строка`) | Returns the string decoded from a base64-encoded string. |
| `md5`(`строка`) | Returns the hash of the string obtained with the MD5 algorithm. |
| `uuid`() | Returns a string containing a unique value. |
| `encode_url`(`строка`) | Returns the string encoded with the URL encoding algorithm defined in RFC 1738 (a space is encoded with the "+" character). |
| `decode_url`(`строка`) | Returns the string decoded with the URL encoding algorithm defined in RFC 1738 (a space is encoded with the "+" character). |
